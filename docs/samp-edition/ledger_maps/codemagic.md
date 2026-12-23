# MAP: Codemagic IPA build (PORT-ONLY)

Base: `samp-edition` `5887986b`. New files: `codemagic.yaml`, `tools/codemagic-run.py`.

| source | implementation | purpose |
|---|---|---|
| `build-ipa.yml` job `build` steps | `codemagic-run.py` `Job.run` | run them unchanged; one source of build steps |
| step "Fetch the submodules in parallel" | `codemagic.yaml` "Submodules" | no GitHub token; the four remotes are public |
| step "Select newest Xcode" | `environment.xcode: 26.4` | pinned image |
| `actions/cache/restore`, `save` | `Job.cache`, `$HOME/bcd-cache` | tar.gz per key, keeps symlinks |
| `actions/upload-artifact` | `artifacts:` | unsigned IPA and logs |
| "Sign for OTA install", "Check the IPA reached" | skipped | need the owner's secrets; output is unsigned |

## Verification (Linux container, no macOS)

- Dry run over the real workflow with `skip_checks` true: every expression resolves, 191 run steps selected,
  cache steps evaluated but not executed.
- Fake workflow with real bash: env/output passing, `continue-on-error`, pipefail, `failure()`, cache
  round trip with a symlink.
- No build has run on Codemagic.

## Remaining risks

- `max_build_duration` 120 is the Codemagic maximum. The only cited green GitHub run took 34m (run
  47734254490); its cache state is not known. A cold build may exceed 120 minutes.
- Whether Codemagic keeps the cache after a failed or timed-out build is not documented.
- The Codemagic image may lack tools that GitHub's `macos-15` image has.
