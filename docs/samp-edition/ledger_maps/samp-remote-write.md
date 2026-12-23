# MAP: samp.exe remote write

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `839d6787`.
Report: with GTA SA 1.0, starting through SA-MP opens plain single player.

| stage | finding | change |
|---|---|---|
| `wine/dlls/wow64/virtual.c` `wow64_NtWriteVirtualMemory` | retargets `addr` to the target's window | none |
| `build/ntdll-unix/virtual_ios.c` `ios_samp_remote_write` | subtracted only the caller's base, so a target-window address failed the 4 GB range check and the write was skipped | subtract the target's base first |

Inference from source. No runtime log seen. Old log signature: `[samp-inject] write skipped: addr`.
Expected after: `[samp-inject] write into suspended game: ... -> ok`, then `[samp-inject] remote thread:`.
Verification: address arithmetic run on Linux with sample values. Not compiled for iOS, not run.
