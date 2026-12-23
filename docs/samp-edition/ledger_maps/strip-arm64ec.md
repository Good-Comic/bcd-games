# MAP: remove the x64 (ARM64EC) Wine set

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `15793365`. PORT-ONLY. HIGH RISK.

Source: `app/Madeira/WineProcessBridge.m` (target selection): an i386 target forces `use_arm64ec = NO`;
its 64-bit half runs on `aarch64-windows`. The x64 set is then only cross-linked for x64 child programs.

| change | purpose |
|---|---|
| added: delete `arm64ec-windows/` contents except `wineios.drv` before packaging | 175,066,624 bytes tracked, plus build output |
| added: require aarch64 `xtajit.dll` and i386 `ntdll.dll` | refuse a package that cannot run 32-bit programs |

`wineios.drv` is kept because it has no aarch64 copy and its use in a 32-bit session is not traced.
Also only in that set (not in aarch64), so gone: xinput, d3dx9_43, d3dcompiler, dcomp and others for x64.
Effect: x64 programs will not run.
Risks, not verified: a system process or launch path that still picks the x64 core; the fallback for names
found only in that set.
Rollback: revert this commit.
Verification: actionlint and patch apply only. Not built on macOS, not run.
