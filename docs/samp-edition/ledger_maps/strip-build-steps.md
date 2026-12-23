# MAP: stop building what is not shipped

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `588313a5`. PORT-ONLY. HIGH RISK.

| change | purpose |
|---|---|
| removed 41 steps: ARM64EC DLL builds and caches (DXMT, FEX xtajit64, Wine extras, fresh set, D3D12), x64 helpers and tests, 7-Zip, MIDI bank and Japanese font fetches | their output is deleted from the package |
| replaced "Verify committed PE DLLs" | it required ARM64EC modules; the new check requires the ARM64 and 32-bit DLLs a 32-bit game uses |

The new check fails the run when the 32-bit build failed (partly covers ledger 4.4).
Kept: winebrowser build (also builds ARM64 and i386), VC++ runtime fetch, `wineios.drv` (tracked).
Verification: actionlint clean; no dangling step ids; no fatal "Check" step remains. Not built on macOS.
