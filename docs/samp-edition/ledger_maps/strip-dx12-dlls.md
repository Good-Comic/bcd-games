# MAP: remove the Direct3D 12 DLLs from the app

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `cb5a95ef`. PORT-ONLY.

GTA SA is Direct3D 9. The files are deleted from the archived app, so the build steps and the checks that
require them stay as they are.

| removed from the app | from |
|---|---|
| `d3d12.dll` | arm64ec and aarch64 farms |
| `madeira_d3d12.dll`, `d3d12core.dll`, `d3d12-*.exe` | farms that have them |

About 2.5 MB uncompressed for the tracked files (`d3d12core.dll` not counted).
Risks: a shipped DLL that loads d3d12 at run time would not find it; the desktop's Direct3D 12 test entry
will not start. Direct3D 12 programs will not work.
Verification: actionlint and patch apply only. Not built on macOS.
