# MAP: the IPA shipped an old 32-bit CPU module

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `db40397f`. FEX `a0ee5272`, llvm-mingw 20260421.

## Evidence
- The committed `xtajit.dll` holds neither `[smc-hot] wow64` (FEX pin) nor `[smc-guestprot]` (overlay).
- Device log 2026-12-23 23:01: no `[smc-hot] wow64: hot SMC pages on` line, although the app sets
  `MADEIRA_SMC_HOT_PAGE=64` (inference: from source, the value is not printed).
- Its tail of the 21:01 run shows consecutive `Handled self-modifying code` lines; `patch-fex-ios-wow-smc-log.py`,
  required by the build script, samples them 1 in 4096 after 256.
- The workflow step had `continue-on-error: true` and `if: env.MINGW_OK == '1'`, so the old module was packaged.
  Which builder made the user's IPA, and why its step did not ship a module, is not known.

So earlier FEX changes of this branch (17.x: smc-hot, smc-guestprot) did not run on the device. The ntdll side of
smc-guestprot did ship, without its FEX side.

## Change (PORT-ONLY, no upstream source)
| target | change |
|---|---|
| `app/Madeira/aarch64-windows/xtajit.dll` | rebuilt by `tools/build-xtajit-wow64.sh`; same imports and exports |
| `tools/check-xtajit-shipped.py` | fails when the two markers are absent |
| `.github/workflows/build-ipa*.yml` | build step required, then the check |

## Tests (Linux x86_64)
Build passed with every overlay. Check passes on the new module, fails on the old one. Host tests: same results as base.
Not run on a device. No macOS or CI build.

## Remaining
Device log must show `[smc-hot] wow64: hot SMC pages on`. Crash 17.15/17.22 is not shown to be fixed.
On Windows, SA-MP itself adds `CUSTOM.IMG`, `SAMP.IMG`, `GTA3.IMG`, `GTA_INT.IMG`, `SAMPCOL.IMG` before the script and
cutscene archives (Knogle/libsamp `docs/re/samp_custom_asset_pipeline.md`, original R5, 2026-06-11). In our log that
step did not happen, while `samp.dll`'s second patch stage did write game pages. Next if the crash stays: trace why
that registration is not reached (original `samp.dll` RVA `0x4a210` calls `AddImageToList`, from the libsamp probe
example).

## 17.24 CI run 4 (commit `d6e68bdb`): the required step failed
Log tail: `CMake Generate step failed`. The lines naming the CMake error are cut off: cause not established.
Not reproduced on Linux (fresh build, and a build directory with foreign paths, both pass).

| target | change |
|---|---|
| `tools/build-xtajit-wow64.sh` | configures from an empty directory; prints `CMake Error` lines on failure; writes the stamp |
| `tools/check-xtajit-shipped.py`, `tools/xtajit-shipped.sha256` | ties the module to FEX revision, build script, overlays and its own bytes |
| `.github/workflows/build-ipa*.yml` | a failed rebuild warns; the IPA is built only if the committed module matches the tree |

Tests (Linux): with no compiler the check passes on the committed module; with an edited overlay it fails.
Not run on CI. If the warning appears, read the `CMake Error` lines it now prints.

## 17.24 cause of the failed configure (full log of run `d6e68bdb`)
`CMake Error ... IMPORTED_IMPLIB not set for imported target "fmt::fmt"`: the Windows cross build used the macOS
runner's `fmt` package. `FEX/Data/CMake/toolchain_mingw.cmake` sets `CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY` without a
root path. `tools/build-xtajit-wow64.sh` now gives it an empty one and an empty `PKG_CONFIG_LIBDIR`; FEX uses
`External/`. This replaces "cause not established" above.

Test (Linux): with a fake host `fmtConfig.cmake` on `CMAKE_PREFIX_PATH` the old script fails on `fmt::fmt` (at the
ninja stage, not at generate); the new one builds and `fmt_DIR` stays NOTFOUND. Not run on a macOS runner.
