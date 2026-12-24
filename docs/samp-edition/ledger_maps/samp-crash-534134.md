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

## 17.20 [gta-fault] on the BSD path: PORT-ONLY (awaiting test), base `3f525c29`
Device log, build 0.1.1000: SA-MP and BASS.dll load, the game runs about 43 s, then `eip 534134`, the "SA:MP An exception
occured" dialog and exit `0xc0000005`. No `[gta-fault]` line: the fault came through `bus_handler`, which called only
`ios_wow_null_diag_bus`. The commit of that IPA is not in the log.
`signal_arm64_ios.c` now calls `ios_gta_fault_diag` there too. Also fixed: a first fault with unresolved EIP (0) at
address 0 was taken for a repeat. Test (Linux): `check-gta-fault-diag.py`. Not compiled for iOS. Crash still open.

## 17.21 cause narrowed, col slot report: PORT-ONLY (awaiting test), base `b1867ced`
Device log 2026-12-23 20:24 (iPhone17,1, iOS 27.2, build 0.1.1000):
`ECX=0x03895118 is model 3991: key=0xba9dbcd7 txd=803 flags=0x00c0 col=0x00000000 (NO COLLISION)`.
- Model 3991 = `GSFreeway7_LAn` (mtasa-resources `objects.xml`); the uppercase name CRC equals the key. Stock model ID.
- `0x534134` is inside `CEntity::GetBoundRect` `0x534120` (gta-reversed `7beed6d` `source/game_sa/Entity/Entity.cpp`),
  which reads `colModel` bounding box at offset 0. NULL `colModel` explains the NULL read at address 0.
- Not established: why the collision is missing (col file not streamed in, stale `MODELS\CINFO.BIN`, modified game
  files, or a fault of the port in file reading or emulation).

| source | target | purpose |
|---|---|---|
| plugin-sdk `15f15b6` `CColStore.cpp:13`, `CColStore.h`, `CPool.h` | `build/ntdll-unix/ios_gta_fault_diag.h` | list col slots covering a model without collision |

Test (Linux): `check-gta-fault-diag.py`. Not compiled for iOS, not run on device. Crash still open.

Reading the next log: `active=0` means the col file was not loaded when the entity was added; `active=1` means it was
loaded and gave this model nothing (file content or parsing); no covering slot means the startup pass never saw it.

## 17.21 device result: diagnostic TESTED, crash open (base `4dfacad7`)
Log 2026-12-23 20:42 (iPhone17,1, iOS 27.2). The crash is during the stock loading bar, before the game world.
`model 3991: 0 col slots cover it (1 used, 0 loaded)`: the only col slot is the built-in one, so no `.col` entry of any
IMG directory had been registered when the map was loaded.
By gta-reversed `7beed6d` (`FileLoader.cpp` `LoadLevel`, `Streaming.cpp` `LoadCdDirectory`), the first IPL line runs
`CStreaming::Init2`, then the collision pass, then `LoadScene`; `LoadCdDirectory` returns silently when the IMG does
not open. Not established: whether `MODELS\\GTA3.IMG` failed to open, was read wrong, is missing or changed, or SA-MP
changed this step.

Next, no build needed: `env.MADEIRA_FILE_TRACE = 1` and `env.MADEIRA_FILE_TRACE_LIMIT = 100000` in `bcd.cfg`
(`tools/patch-wine-file-trace.py`), then the `[file-trace]` lines for `.img`.

## 17.21 file trace: GTA3.IMG and GTA_INT.IMG never enter the image list (crash open)
Log 2026-12-23 20:49, `MADEIRA_FILE_TRACE=1`, user reports `gta3.img` 937.7 MB.
- `MODELS\GTA3.IMG` is opened once, status 0, before the `gta_sa.exe+0x6560` thread starts (`CdStreamInit`).
- `GTA_INT.IMG` is never opened. The directory pass opens only `CARREC.IMG`, `SCRIPT.IMG`, `CUTSCENE.IMG`.
- So `CStreaming::InitImageList` (`0x4083C0`, gta-reversed `7beed6d`) did not add its two archives.
- No file under `SAMP\` is opened.
- `samp.dll`'s thread (tid `00b4`) modifies code in page `0x408000` before this point.

Not established: that `samp.dll` removes or replaces the step, or why a replacement does not run.
Next: static analysis of the user's `samp.dll` for its writes to `0x4083C0` and its image-list hook.

## 17.22 samp.dll disables CStreaming::InitImageList (static analysis; test awaiting result)
`samp.dll` 0.3.7-R5, SHA-256 `b72b5dbe725f81864ca3f78bc7063bda56cc05fc7188af822fa7a754432553a2`.
- `0x100aa95b` writes `0xC3` (`ret`) to `0x4083C0`, after waiting for the original byte `0xB8` (`0x100aa470`).
- The function (`0x100aa710`) runs from `0x100a0890`, on the thread `samp.dll` starts at load.
- No literal reference to `AddImageToList` `0x407610`, `CdStreamOpen` `0x4067B0` or the image list `0x8E48D8` found.
- Not established: how the archives are registered on Windows with this byte in place.

Test: file offset of the immediate changed `C3` to `B8` (the game's own byte), one byte, user's copy. Not a port fix.

## 17.23 static analysis of the original samp.dll (SHA-256 b72b5dbe...) and image probe
- Launch thread `0x100c3a80`: patches (`0x100aa710`, sets game state `0xC8D4C0`=5), then polls with `Sleep(5)` until state 7,
  then installs the main hooks (`0x100a08e0`). `ret` at `0x4083C0` is written in the first stage.
- Not established: how Windows registers GTA3.IMG with that byte in place (thread order, or a path not found statically).
- Probe: `ios_gtaf_images`. Host test `check-gta-fault-diag.py`. Not compiled for iOS.

## 17.25 [gta-fault] lists the hooks samp.dll wrote: PORT-ONLY (awaiting test)
Device log 2026-12-24: `InitImageList` byte `0xc3`, images are only CARREC, SCRIPT, CUTSCENE, game state 8. The thread
that called `RtlExitUserThread` from `samp.dll+0xc3ac6` (tid `00b4`, inside the launch thread at `0x100c3a80`) ended
with status 0 before the crash. So it left its state wait; a missed state 7 is unlikely.
Not established: whether the image hook was written, or written and not executed (stale translation).

| design | destination | purpose |
|---|---|---|
| scan `0x401000`-`0x857000` for E8/E9 into `samp.dll` | `build/ntdll-unix/ios_gta_fault_diag.h` | name every hooked site without the DLL |

Test (Linux): `check-gta-fault-diag.py`. Not compiled for iOS, not run.

## 17.26 InitImageList byte restored: PORT-ONLY (not run on device)
| design | destination | purpose |
|---|---|---|
| put `0xB8` back at `0x4083C0` at a protection change covering it, `gta_sa.exe -c` only | `build/ntdll-unix/ios_samp_imagelist.h`, `virtual_ios.c` | the game registers GTA3.IMG and GTA_INT.IMG itself |

Risks: no protection change between the `ret` write and the call means no effect. If `samp.dll`'s own image hook runs
too, archives are added twice (8 slots). `SAMP\` archives are still not loaded unless that hook runs.
Test (Linux): `check-samp-imagelist.py`. Not compiled for iOS.

## 17.27 cause chain from source; range filter of 17.26 removed
- SA-MP source (`Dryxio/samp-source`, `patches.cpp`): `ret` at `0x4083C0` is written on Windows too, then
  `VirtualProtect` on `0x590099`; the page of `0x4083C0` is not restored. 17.26 filtered on that page and would miss.
- `main.cpp`: `DllMain` detours `kernel32` file functions and serves files of `samp.saa` by name.
- `gta-reversed` `Game.cpp`: `InitImageList` runs in `CGame::Init1`, after `samp.dll` loads, so it returns at once.
- The device image list (CARREC, SCRIPT, CUTSCENE) has neither GTA archive. Inference, not verified: the archives
  normally come from `IMG` lines of the `gta.dat` served from `samp.saa`, and the disk file was read instead.
- Not established: why the detours do not take effect on the port.

Fix: the check runs on every protection change. Test (Linux): `check-samp-imagelist.py`. Not compiled for iOS.
