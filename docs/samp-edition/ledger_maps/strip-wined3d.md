# MAP: remove wined3d from the ARM64 set

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `acd51ec0`. PORT-ONLY.

Source: `build/wine-i386/build.sh` header: wined3d has no backend in this port. GTA SA uses the i386
`d3d9.dll` from DXMT, which is not touched.

| removed from the app | named by (text search of the ARM64 set) |
|---|---|
| `aarch64-windows/wined3d.dll` | `d3d9.dll`, `d3d12.dll` (both removed) |
| `aarch64-windows/opengl32.dll` | `wined3d.dll` |
| `aarch64-windows/d3d9.dll` | nothing |

Kept: `d3d11.dll`, `dxgi.dll` (`cube.exe`, the app's default program, names d3d11).
Risk: ARM64 Direct3D 9 or OpenGL programs will not load; run-time loads are not traced.
Verification: actionlint and patch apply only. Not built on macOS.
