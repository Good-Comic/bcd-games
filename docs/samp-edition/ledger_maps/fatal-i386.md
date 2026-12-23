# MAP: make the 32-bit Wine build fatal

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `4ba9e106`. PORT-ONLY.

| stage | root cause | repair |
|---|---|---|
| "Build i386 farm (WoW64)" | `continue-on-error` let a failed build run on to the later verify step. `shell: bash` uses `-e -o pipefail`, so a failure also ended the step before it printed the build log. | removed `continue-on-error`; added `set +e` so the script reads the exit code and prints the log |

Verification: actionlint and patch apply; the `set +e` behaviour run with bash on Linux. Not built on macOS.
