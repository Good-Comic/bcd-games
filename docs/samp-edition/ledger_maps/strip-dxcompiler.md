# MAP: strip the DirectX Shader Compiler

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `0185becc`. PORT-ONLY.

Source: the workflow comment on the removed step: `dxcompiler-optin.dll` is for 64-bit programs.

| change | purpose |
|---|---|
| removed: restore, build, save of dxcompiler | not built |
| added: delete the committed `arm64ec-windows/dxcompiler-optin.dll` on the runner | tracked file would otherwise ship |
| removed: "Check the DirectX Shader Compiler opt-in DLL" | it tests the removed build |
| added: package check refuses `dxcompiler*.dll` | nothing left over ships |

Kept: the rest of Direct3D 12 and 11. "Verify the opt-in DLLs the lists and rules name" may now report it
missing (that step is continue-on-error).

Still to trace before removal: `madeira_d3d12.dll` (required by "Verify committed PE DLLs"), `d3d12core.dll`,
`d3d11-src.dll` (the same step fails the build if no 64-bit d3d11 carries its patches).

Verification: actionlint and patch apply only. Not built on macOS. Size saved: not measured.
