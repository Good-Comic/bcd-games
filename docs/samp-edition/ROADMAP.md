# SA-MP launch roadmap (audit 2026-12-23, base `16bc130f`)

Audit scope: injection path, 32-bit module set, SA-MP runtime hooks. By reading code and earlier device logs.
No build and no device run was made in the audit.

"Needs device" rows cannot be closed by code work alone.

| # | stage | risk or blocker | state | closes with |
|---|---|---|---|---|
| R1 | build | changes since the last device build are not compiled for iOS (`FEX_MULTIBLOCK` default, `[gta-fault]`, audio set) | open | needs macOS build |
| R2 | build | a missing 32-bit DLL that SA-MP needs shows only on the device | fixed: build now fails on missing `d3dx9_25`, `wininet`, `wsock32`, `winmm`, `msacm32`, `version`, XAudio | build |
| R3 | launch | remote write and LoadLibrary thread | seen working on device (17.1, 17.2) | done |
| R4 | launch | `BASS.dll` crash while loading | works on device with `FEX_MULTIBLOCK=0`; the built-in default is untried (17.14) | needs device, without the `bcd.cfg` line |
| R5 | launch | `samp.exe` resumes before `samp.dll` finishes; the hold never showed in a log (17.4) | open, unproven | needs device: `[samp-inject]` lines |
| R6 | launch | real suspend on by default for 32-bit (17.10), untried with GTA SA; possible freeze | open | needs device; off switch `real-suspend = 0` |
| R7 | in game | NULL read at `0x534134` (17.15) | open, main known blocker | model 3991 `GSFreeway7_LAn` has no collision; needs device: `col slot` lines (17.21) |
| R8 | mods | XAudio2, X3DAudio, XACT, XAPOFX were removed from the 32-bit set | restored; 35 modules compile on Linux | macOS build |
| R9 | mods | D3DX10/11, Direct2D, MSHTML, .NET loader and other 32-bit libraries were removed | restored; 29 modules compile on Linux, no missing imports (17.19) | device |
| R10 | mods | ASI loaders as `dinput8.dll` or `d3d9.dll` in the game folder | by source: the iOS `load_builtin` (`loader_ios.c`) keeps the PE file found, so the game-folder copy loads; no change needed; not run | needs device |
| R11 | mods | `SetThreadContext` on a thread running 32-bit code is dropped; no hardware breakpoints (FEX) | open; no evidence SA-MP needs them | a mod that shows the need |
| R12 | speed | multiblock off makes emulation slower | open, not measured | needs device |

## Order
1. One build (R1, R2).
2. Device: single player first, then SA-MP without `env.FEX_MULTIBLOCK` in `bcd.cfg` (R4-R7). Keep `bcd-log.txt`.
3. R7 from the `[gta-fault]` model ID.
4. R10, then other mods one at a time.

## R7 notes
SA-MP developer Kalcor attributes `0x534134` to a building object that failed to load: modded `gta3.img` or a bad
SA-MP install (forum.sa-mp.com/showthread.php?t=573028). Other reports blame duplicate model IDs from map mods.
Not established for this port.

## Fallback for R3-R5
`tools/samp-proxy` (a `vorbisFile.dll` that loads `samp.dll` from inside the game) skips injection. Untested.
