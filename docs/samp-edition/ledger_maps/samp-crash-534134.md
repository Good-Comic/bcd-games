# MAP: gta_sa.exe crash at 0x534134

Status: TODO, cause not established. Branch `samp-edition`. Server `94.23.145.137:7776`, device logs 2026-12-23.

- Guest NULL read at `gta_sa.exe` `0x534134`: `EAX=0`, `ECX` = `samp.dll+0x1d5118`, `EBP` = `gta_sa.exe+0x4e2cb0`.
- Same registers (`EBX=0xa2`, `ESP=0x1d7fc84`) with `FEX_MULTIBLOCK=0`, with and without `FEX_SMCCHECKS=full`.
- The guest stack holds the bytes `LAn_stream`.
- SA-MP shows "An exception occured"; the report text is not in the log.

Unverified: a map object without collision data (server objects, game or SA-MP files), or an emulation error.

## 17.16 model report: PORT-ONLY (awaiting test), base `1b198f14`
Crash itself: still open. This only collects the missing evidence.

| source | target | purpose |
|---|---|---|
| plugin-sdk `15f15b6` `plugin_sa/game_sa/CModelInfo.cpp:9-10` | `build/ntdll-unix/ios_gta_fault_diag.h` | model table pointer and count from `0x40CD67`, `0x40CD58` |
| plugin-sdk `15f15b6` `plugin_sa/game_sa/CBaseModelInfo.h` | same | key, TXD index, flags, colModel offsets |
| call path: Mach exception thread, after `ios_wow_null_diag` | `build/ntdll-unix/signal_arm64_ios.c` | runs on each guest NULL access |

Also noted: the `[x86-fault]` call in the `[rsp-trunc]` block stops after 12 events, so it may not report this fault
from the Mach thread. Not changed.

Tests (Linux): `check-gta-fault-diag.py`, `check-x86-fault-diag.py`, `check-int3-x86-diag.py`, `check-wow-null-diag.py`,
`check-xcode-sources.py` pass. `check-config-catalog.py` fails with and without this change.
Not compiled for iOS, not run.

Next: device log with `[gta-fault]`. Model ID names the object (`.ide` files of the game, or `SAMP/SAMP.ide`).
