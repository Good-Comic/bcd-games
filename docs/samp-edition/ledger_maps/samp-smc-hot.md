# MAP: hot self-modifying-code pages on by default

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `fe8e3122`. FEX `a0ee5272` (unchanged).

| source | target | purpose |
|---|---|---|
| FEX `a0ee5272` `Source/Windows/WOW64/Module.cpp:1343` (reads the key), `Source/Windows/Common/InvalidationTracker.cpp:514,589` | `app/Madeira/WineProcessBridge.m` | default `MADEIRA_SMC_HOT_PAGE=64` after the game's `env.` lines; unset at session end |

Evidence: device log 2026-12-23 21:02 (iPhone17,1, iOS 27.2): 19,942 "Handled self-modifying code" lines, 17,190 for
guest `0x463D50`; about 2,000 per 3 s while the game thread was busy. SA-MP and mods patch `gta_sa.exe` code.

Not established: that this causes the freeze. The `[wr-strip] ... wine_want=5 host_prot=1` lines are consistent with
FEX's own write trap and are not evidence of a protection bug.

Differences: the settings catalog still shows default 0 (its check requires it); the app now sets 64 when unset.
Off switch: `bcd.cfg` `env.MADEIRA_SMC_HOT_PAGE = 0`. Table limit: 64 hot pages.
Not compiled for iOS, not run on device. Success line in the log: `[smc-hot] wow64: hot SMC pages on`.
