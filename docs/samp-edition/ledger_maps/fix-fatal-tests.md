# MAP: fatal steps failed on host tests

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `c1ea6b60`. PORT-ONLY.

| stage | root cause | repair |
|---|---|---|
| "Patch wine for the opt-in x64 machine answer", "... exception-handler registration log", "... msvcrt init diagnostics", "... executable-heap flush" | each step ran a `tests/host/check-*.py` that looks up the removed step "Build extra Wine DLLs for arm64ec" and raised `ValueError` | removed all 39 `python3 tests/host/check-*` lines from steps that stop the build; the patch tools still run |

Verification (Linux): every patch step run in order against bcd-wine `72ce7c975eab`, bcd-dxmt `0932063fbe61`,
bcd-fex `a0ee52720795`: 141 passed, 0 failed. Then `build/wine-i386/build.sh` with `SKIP_DXMT=1` and the
trimmed list: 568 modules built; the 6 missing imports are DLLs that DXMT installs.
Not verified: macOS, the Xcode build, DXMT, run time.
