# MAP: real suspend by default for 32-bit callers

Status: PORT-ONLY (awaiting test). Branch `samp-edition`. No upstream source; native design basis.

| target | change |
|---|---|
| `build/wineserver/mach_ios.c` `ios_real_suspend_enabled` | unset: on if the requesting process is WoW64; set: only "1" is on, as before |
| `tests/host/check-real-suspend-session.py` | stubs for `current`; 32-bit caller case |

Evidence: user's run with `real-suspend = 1` (row 17.9), on an older build, sampcheck only, not GTA SA.
Risk: a held thread may own a host lock the suspender needs (`ContentView.swift` comment): possible freeze.
Off switch: `bcd.cfg` `real-suspend = 0`. No `wine` submodule change.

Tests (Linux): check-real-suspend-session, suspend-windows, apc-switches-per-session, session-switches, self-write pass.
The samp.exe write functions (row 17.6) were also cut into a temporary harness with `-Wall -Werror`: name match and
both address forms pass. Not compiled for iOS.
