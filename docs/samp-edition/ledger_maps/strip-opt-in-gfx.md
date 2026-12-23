# MAP: stop building opt-in wrappers and smoke tests

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `8fd8cefa`. PORT-ONLY.

| removed step | why |
|---|---|
| Build d3d8to9.dll | Direct3D 8 wrapper, opt-in; GTA SA is Direct3D 9 |
| Build cnc-ddraw.dll | DirectDraw replacement, opt-in |
| Build the fork-only smoke tests | test programs |

Effect: `MADEIRA_D3D8` / `MADEIRA_DDRAW` choices fall back to Wine's DLLs or are unavailable (not run).
Verification: actionlint only. Not built on macOS.
