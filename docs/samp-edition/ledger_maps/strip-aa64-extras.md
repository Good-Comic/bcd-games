# MAP: remove ARM64 extras from the app

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `8fd8cefa`. PORT-ONLY.

Removed from the archived app (`aarch64-windows/`): `child-test.exe`, `proc-test.exe`, `texquad.exe`, `triangle.exe`, `winhttp-test.exe`, `winemine.exe`, `clock.exe`, `mshtml.dll`, `jscript.dll`, `iexplore.exe`. 6108160 bytes uncompressed.

Basis: text search of `app/Madeira` sources finds no launch of them outside Start menu entries
(`BCDStartMenu.c`: Minesweeper, Internet Explorer). `mshtml.dll` and `jscript.dll` are loaded through COM,
which a text search does not show.
Kept: `cube.exe` (default program), `taskmgr.exe`, `notepad.exe`, `winecfg.exe`.
Effect: those two Start menu entries do not start; HTML pages inside 64-bit programs do not render.
Verification: actionlint only. Not built on macOS.
