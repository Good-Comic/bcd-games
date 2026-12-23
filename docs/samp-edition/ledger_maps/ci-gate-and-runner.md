# MAP: IPA workflow gate and runner

Target: `.github/workflows/build-ipa.yml`, job `build`, base `7a93306d`.

| broken stage | root cause | change | verification |
|---|---|---|---|
| job start | line 29 `if: github.repository == 'cj959/bcd'` is false in lompom/bcd, so the job is skipped | `'lompom/bcd'` (PORT-ONLY) | actionlint 1.7.7 clean; not yet run on GitHub |
| toolchain install | line 30 `runs-on: macos-15-intel` (commit `90441f9a`); Homebrew has no bottles there | `macos-15`, copied from `1fcac67d:30` | as above |

## Evidence (public run pages, lompom/bcd)

- Run 50855560559, commit `90441f9a`: Failure after 4h46m36s. Annotations: "The `brew link` step did not
  complete successfully", "You are using macOS on Intel x86_64 ... Homebrew no longer builds bottles",
  fex-build.log MISSING, llvm-ios-build.log MISSING, "llvm-ios-build has 0 static libs".
- Run 47734254490, commit `1fcac67d`, `macos-15`: Success, 34m1s, 2 artifacts.
- The missing FEX/LLVM logs are read as a consequence of the brew failure. The full job log needs a
  signed-in account and was not read.

## Other differences from the last green commit

`git diff 1fcac67d 7a93306d` (without submodules): these two workflow lines, `.gitmodules` URLs, and new
keepalive / rebuild-subs files. Submodules: see submodule-equivalence.

## Remaining risks

- Actions caches may be cold on `samp-edition`; duration unknown (job limit 360 minutes).
- The runner image and Homebrew may have changed since the last green run.
- A green run does not prove 32-bit support (ledger 4.4).
