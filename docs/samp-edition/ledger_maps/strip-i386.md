# MAP: trim the 32-bit Wine build

Target: `build/wine-i386/build.sh` skip list, branch `samp-edition`, base `8fd8cefa`. PORT-ONLY. HIGH RISK.

Source for the import check: `IMPORTS` and `DELAYIMPORTS` of every `Makefile.in` in bcd-wine `72ce7c975eab`.
No kept module imports a skipped one statically. Delay imports of skipped modules: `shdocvw.dll` loads
`ieframe.dll`, `appwiz.cpl` loads `msi.dll` (kept).

Added 155 names (69 libraries, 86 programs). Kept on purpose: msi, msiexec, wbem, d3d8, d3d9x, ddraw, wined3d,
opengl32, quartz, dinput, dsound, the VC runtimes.

Effect: Direct3D 10.x helper and 12 libraries, XAudio2/XACT, MSHTML and script engines, .NET loader, database
and scanner libraries, and most command-line programs are absent from the 32-bit set. An ASI mod that needs
one of them will not load.
Not checked: run-time loads (LoadLibrary, COM), prefix setup entries naming a skipped file.
Verification: static import check only. Not built on macOS. Time and size saved: not measured.

## 17.18, base `16bc130f`: PORT-ONLY (awaiting test)
`build/wine-i386/build.sh`: 35 audio names taken off the skip list, for sound mods (roadmap R8).
`.github/workflows/build-ipa.yml`: the DLL check also requires `d3dx9_25`, `wininet`, `wsock32`, `winmm`, `msacm32`,
`version`, `xaudio2_7`, `x3daudio1_7`. The farm cache key hashes `build.sh`, so the farm rebuilds. Not built.
