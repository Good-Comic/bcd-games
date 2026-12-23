# MAP: remove the 64-bit test programs

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `1e220f5f`. PORT-ONLY.

Source: a search of the app and engine sources found these names only in `app/Madeira/BCDStartMenu.c`.

| removed from the app (`arm64ec-windows/*-x64.exe`) |
|---|
| controller-test, d3d9-cube, d3d10-cube, d3d11-cube, frametime-test, gl-test, input-test, midi-test, resolution-test, sound-test, video-test, vulkan-test |

About 2.3 MB uncompressed for the tracked copies.
Kept: `cube-x64.exe`, `cube.exe`, `proc-test-x64.exe` (referenced by the app), all 32-bit tests (useful for
diagnosing GTA SA).
Start menu: `program_farm` (`BCDStartMenu.c:393-408`) returns -1 for a missing program.
Verification: actionlint and patch apply only. Not built on macOS.
