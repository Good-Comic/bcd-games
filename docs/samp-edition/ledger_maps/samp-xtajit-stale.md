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
