# MAP: BASS.dll crash while loading

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `e1ad34ba`.
Input: user's device log and `sampcheck.txt`, 2026-12-23 16:38 (device not recorded). `bcd.cfg` has no `real-suspend` key.

## Evidence
- `samp.dll`, then `BASS.dll` (base `0x11000000`), load in `gta_sa.exe`.
- The unpacker in section `0x11054000` writes its own code; FEX handles the writes.
- `[ntprotect-ro-oldprot]` stores `0x2`, then `0x8`, at `0x11054274`.
- After a call from `0x1102331c` to `0x11054030` (ECX `0x342`), execution reaches `0x3482a074`: NoExec.
- `[samp-inject] remote thread exit: LoadLibrary returned 0`.

Inference (not verified): a stale translation of the self-modified code, or an unpacker input that differs from
Windows. FEX reports the NoExec as an execute fault at the target (`Source/Windows/Common/Exception.h`).

## Proven by the same log and `sampcheck.txt`
- 17.1, 17.2: the remote write and thread work; `[samp-inject]` lines are present.
- 17.13: `protect_oldptr_readonly returns TRUE`, `old value stored=4 want=4`; BASS passes the earlier hang.
- 17.4: **not** proven. No `resume held` line: the hold did not engage.

## Next tests
1. `bcd.cfg`: `env.FEX_SMCCHECKS = full`, `env.FEX_MULTIBLOCK = 0`.
2. Disassemble the user's `BASS.dll` at RVA `0x54000`.

## Run 2026-12-23 17:07 and fix
With only `env.FEX_MULTIBLOCK = 0`, `BASS.dll` loads (`LoadLibrary returned 0x36c0000`). `SMCCHECKS` is not needed.

| design basis | target | purpose |
|---|---|---|
| FEX option `Multiblock` (`FEXCore/Source/Interface/Config/Config.json.in`, default true) | `app/Madeira/WineProcessBridge.m`, before the `env.` exports | default `FEX_MULTIBLOCK=0` |

Risk: all emulated code is translated one block at a time, which is slower. Performance is not measured.
`env.FEX_MULTIBLOCK = 1` restores it. Not compiled for iOS, not run. Remaining: run without the `bcd.cfg` line.
