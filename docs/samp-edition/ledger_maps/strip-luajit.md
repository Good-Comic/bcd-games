# MAP: strip the LuaJIT replacements

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `e0237522`. PORT-ONLY.

Source: `build/wineserver/luajit_compat.c` returns -1 unless the image is x64 (machine `0x8664`), and
returns -1 when the bundled file is missing. GTA SA and any Lua DLL loaded into it are 32-bit.

| change | purpose |
|---|---|
| removed: restore, build, save of `compat/love` and `compat/lua-c-comments` | not built or cached |
| removed: "Check LOVE's GC64 LuaJIT substitution" | it requires CI to build the DLLs |
| added: `mkdir -p app/Madeira/compat` | Xcode folder reference `A2000704` must exist |
| changed: package check also covers `compat/` | nothing left over ships |

Kept: `luajit_compat.c` in the wineserver (inert for 32-bit), `build/luajit-x64/`.
Risk: `tools/check-opengl-shipped.py` would warn that the DLL is missing.
Verification: actionlint and patch apply only. Not built on macOS. Size saved: not measured.
