#!/usr/bin/env python3
"""PORT-ONLY CODEMAGIC: run the job in .github/workflows/build-ipa.yml outside GitHub Actions.

Covers only what that workflow uses. Anything unknown stops the build instead of being ignored.
"""
import glob, hashlib, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path

import yaml

ROOT = Path(os.environ.get("CM_BUILD_DIR") or os.getcwd()).resolve()
CACHE = Path(os.environ.get("BCD_CACHE") or Path.home() / "bcd-cache")
# Steps that need GitHub or the owner's signing secrets. codemagic.yaml does the submodules and Xcode.
SKIP = {
    "Fetch the submodules in parallel",
    "Select newest Xcode",
    "Sign for OTA install (private bucket)",
    "Check the IPA reached the private bucket",
}
TOKEN = re.compile(r"\s*(?:(?P<str>'(?:[^']|'')*')|(?P<op>&&|\|\||==|!=|!|\(|\)|,)|(?P<name>[A-Za-z_][\w.\-]*))")


class Job:
    def __init__(self):
        self.env, self.paths, self.steps = {}, [], {}
        self.failed, self.used = False, set()
        self.context = {
            "inputs.skip_checks": os.environ.get("SKIP_CHECKS", "true") == "true",
            "github.workspace": str(ROOT),
            "github.repository": os.environ.get("CM_REPO_SLUG", "lompom/bcd"),
            "github.run_number": os.environ.get("BUILD_NUMBER") or os.environ.get("PROJECT_BUILD_NUMBER", "0"),
            "github.token": "",
        }

    def lookup(self, name):
        if name in ("true", "false"):
            return name == "true"
        if name in self.context:
            return self.context[name]
        head, _, rest = name.partition(".")
        if head == "secrets":
            return ""
        if head == "env":
            return self.env.get(rest, os.environ.get(rest, ""))
        if head == "steps":
            sid, _, field = rest.partition(".")
            step = self.steps.get(sid, {})
            if field.startswith("outputs."):
                return step.get("outputs", {}).get(field[8:], "")
            if field in ("outcome", "conclusion"):
                return step.get(field, "")
        raise SystemExit(f"codemagic-run: unknown expression name {name!r}")

    def evaluate(self, text):
        out, pos, text = [], 0, text.strip()
        while pos < len(text):
            m = TOKEN.match(text, pos)
            if not m:
                raise SystemExit(f"codemagic-run: cannot parse expression {text!r}")
            pos = m.end()
            if m["str"]:
                out.append(repr(m["str"][1:-1].replace("''", "'")))
            elif m["op"]:
                out.append({"&&": "and", "||": "or", "!": "not"}.get(m["op"], m["op"]))
            elif m["name"] in ("always", "failure", "success", "hashFiles"):
                out.append(m["name"])
            else:
                out.append(repr(self.lookup(m["name"])))
        return eval(" ".join(out), {"__builtins__": {}}, {
            "always": lambda: True, "failure": lambda: self.failed,
            "success": lambda: not self.failed, "hashFiles": hash_files})

    def expand(self, value):
        def sub(m):
            result = self.evaluate(m[1])
            return str(result).lower() if isinstance(result, bool) else str(result)
        return re.sub(r"\$\{\{(.*?)\}\}", sub, str(value))

    def should_run(self, cond):
        if cond is None:
            return not self.failed
        if isinstance(cond, bool):
            return cond and not self.failed
        cond = re.sub(r"^\s*\$\{\{(.*)\}\}\s*$", r"\1", cond)
        status = re.search(r"\b(always|failure|success)\(\)", cond)
        return (bool(status) or not self.failed) and bool(self.evaluate(cond))

    def run_script(self, step):
        with tempfile.TemporaryDirectory() as tmp:
            files = {k: Path(tmp) / k for k in ("GITHUB_ENV", "GITHUB_PATH", "GITHUB_OUTPUT")}
            for f in files.values():
                f.touch()
            script = Path(tmp) / "step.sh"
            script.write_text(self.expand(step["run"]) + "\n")
            env = dict(os.environ, **self.env)
            env.update({k: str(v) for k, v in files.items()})
            env.update({k: self.expand(v) for k, v in step.get("env", {}).items()})
            env.update(GITHUB_WORKSPACE=str(ROOT), RUNNER_TEMP=tempfile.gettempdir(),
                       GITHUB_REPOSITORY=self.context["github.repository"],
                       GITHUB_SHA=os.environ.get("CM_COMMIT", ""))
            env["PATH"] = os.pathsep.join(self.paths[::-1] + [env["PATH"]])
            shell = step.get("shell")
            if shell not in (None, "bash"):
                raise SystemExit(f"codemagic-run: unknown shell {shell!r}")
            argv = ["bash", "--noprofile", "--norc", "-eo", "pipefail"] if shell else ["bash", "-e"]
            code = subprocess.run(argv + [str(script)], cwd=ROOT, env=env).returncode
            self.env.update(read_pairs(files["GITHUB_ENV"]))
            self.paths += [l for l in files["GITHUB_PATH"].read_text().splitlines() if l]
            return code, read_pairs(files["GITHUB_OUTPUT"])

    def cache(self, step, save):
        key = re.sub(r"[^\w.\-]", "_", self.expand(step["with"]["key"]))
        archive = CACHE / f"{key}.tar.gz"
        self.used.add(archive)
        if not save:
            if not archive.is_file():
                return {"cache-hit": ""}
            with tarfile.open(archive) as tar:
                tar.extractall("/", filter="fully_trusted") if hasattr(tarfile, "data_filter") else tar.extractall("/")
            return {"cache-hit": "true"}
        CACHE.mkdir(parents=True, exist_ok=True)
        part = archive.with_suffix(".part")
        # tar, because Codemagic does not cache symlinks
        with tarfile.open(part, "w:gz", compresslevel=1) as tar:
            for line in self.expand(step["with"]["path"]).split():
                path = ROOT / os.path.expanduser(line)
                if path.exists():
                    tar.add(path)
        part.replace(archive)
        return {}

    def run(self, steps):
        for number, step in enumerate(steps):
            name = step.get("name") or step.get("uses", "unnamed")
            action = step.get("uses", "").split("@")[0]
            if name in SKIP or action in ("actions/checkout", "actions/upload-artifact"):
                continue
            if not self.should_run(step.get("if")):
                continue
            print(f"\n=== [{number}] {name} (t+{int(time.monotonic() - START) // 60}m)", flush=True)
            outputs = {}
            if action in ("actions/cache/restore", "actions/cache/save"):
                try:
                    outputs, code = self.cache(step, action.endswith("save")), 0
                except (OSError, tarfile.TarError) as error:
                    print(f"cache: {error}")
                    code = 1
            elif action:
                raise SystemExit(f"codemagic-run: unknown action {action!r}")
            else:
                code, outputs = self.run_script(step)
            tolerated = step.get("continue-on-error", False) or action.startswith("actions/cache")
            if "id" in step:
                self.steps[step["id"]] = {
                    "outputs": outputs, "outcome": "failure" if code else "success",
                    "conclusion": "failure" if code and not tolerated else "success"}
            if code:
                print(f"--- step exit {code}{' (tolerated)' if tolerated else ''}: {name}", flush=True)
                self.failed = self.failed or not tolerated
        return not self.failed


def read_pairs(path):
    """NAME=value lines and NAME<<DELIMITER blocks, as GitHub writes them."""
    pairs, lines = {}, iter(path.read_text().splitlines())
    for line in lines:
        block = re.match(r"^([^=<]+)<<(.+)$", line)
        if block:
            body = []
            for inner in lines:
                if inner == block[2]:
                    break
                body.append(inner)
            pairs[block[1]] = "\n".join(body)
        elif "=" in line:
            key, value = line.split("=", 1)
            pairs[key] = value
    return pairs


def hash_files(*patterns):
    found = sorted({p for pattern in patterns
                    for p in glob.glob(str(ROOT / pattern), recursive=True) if os.path.isfile(p)})
    total = hashlib.sha256()
    for p in found:
        total.update(hashlib.sha256(Path(p).read_bytes()).digest())
    return total.hexdigest() if found else ""


START = time.monotonic()


def main():
    workflow = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".github/workflows/build-ipa.yml")
    job = Job()
    ok = job.run(yaml.safe_load(workflow.read_text())["jobs"]["build"]["steps"])
    if ok and len(sys.argv) == 1:
        if not glob.glob(str(ROOT / "build-out/*-unsigned.ipa")):
            raise SystemExit("codemagic-run: no IPA in build-out")
        for old in CACHE.glob("*.tar.gz"):  # stay under the 3 GB cache limit
            if old not in job.used:
                old.unlink()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
