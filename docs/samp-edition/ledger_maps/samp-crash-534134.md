# MAP: gta_sa.exe crash at 0x534134

Status: TODO, cause not established. Branch `samp-edition`. Server `94.23.145.137:7776`, device logs 2026-12-23.

- Guest NULL read at `gta_sa.exe` `0x534134`: `EAX=0`, `ECX` = `samp.dll+0x1d5118`, `EBP` = `gta_sa.exe+0x4e2cb0`.
- Same registers (`EBX=0xa2`, `ESP=0x1d7fc84`) with `FEX_MULTIBLOCK=0`, with and without `FEX_SMCCHECKS=full`.
- The guest stack holds the bytes `LAn_stream`.
- SA-MP shows "An exception occured"; the report text is not in the log.

Unverified: a map object without collision data (server objects, game or SA-MP files), or an emulation error.
