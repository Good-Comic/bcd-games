# MAP: write trap kept apart from guest protection; 4 KB guest pages in 16 KB host pages

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `65e1c057`. FEX `a0ee5272`, Wine `72ce7c97` (pins unchanged).

## Root cause (by source, base `65e1c057`; old-trap loss also reproduced in the host model)
1. FEX armed code pages with `NtProtectVirtualMemory(PAGE_EXECUTE_READ)` on one 4 KB page
   (`Source/Windows/Common/InvalidationTracker.cpp`, `ProtectRWXIntervalsInternal`). `mprotect_range` ORs the four
   guest pages of a host page (`get_host_page_vprot`, `virtual_ios.c`), so one writable neighbour left the host page
   writable: no fault, stale translation, nothing logged.
2. The same request replaced the guest's protection: VirtualQuery and OldProtect showed read-execute.
3. An executable, non-writable protect never left `RWXIntervals`, so a later write got RWX back instead of an AV.
   This hid 2: a program restoring the wrong OldProtect still got its write through. Fix both or neither.

## Source -> destination (PORT-ONLY; no upstream equivalent searched for or found in the FEX/Wine pins)
| source | destination | purpose |
|---|---|---|
| `virtual_ios.c` `get_unix_prot`, `VPROT_WRITEWATCH` | `VPROT_SMCTRAP` (0x80), `ios_smc_trap`, private requests 0x00100000 / 0x00200000 | trap without changing the guest's protection |
| `check_write_access`, `ios_self_write`, `ios_page_expected_prot`, OldProtect redirect | same functions | kernel writes, WriteProcessMemory, `[wr-strip]` heal and OldProtect respect the trap |
| `InvalidationTracker.cpp`, `WOW64/Module.cpp` | `tools/patch-fex-ios-smc-guestprot.py` (applied by `build-xtajit-wow64.sh`, `build/fex-wow64/build.sh`) | arm/untrap by request; invalidate by host page; check guest protection on a fault |

## Behavior
| fault | result |
|---|---|
| guest-writable page, host page trapped | invalidate the 16 KB, untrap, retry the store |
| guest page not writable | not handled by the tracker: access violation |
| code sharing a host page with writable non-code memory | no trap; blocks validate their code per instruction |
| protect/commit/free next to writable code | host pages invalidated and untrapped; decided again at next compile |

## Limits
- A non-writable 4 KB page whose host page is writable and untrapped still accepts a store (16 KB hardware).
- Per-instruction validation on mixed pages costs speed: not measured.
- A direct unix-side store (not through `check_write_access`) into an RWX page of a trapped host page fails the call.
- A cross-process write into a live process's trapped page may now fail: the writer sees RWX and skips VirtualProtectEx.
- Own-process NtWriteVirtualMemory into trapped code relies on FlushInstructionCache (WriteProcessMemory calls it).
- FEX code-cache blocks (`CodeCache.cpp:730`) do not consult the validation decision.
- ARM64EC (64-bit) behavior unchanged.

## Tests (2026-12-23, Linux x86_64 container)
- `tests/host/check-smc-guestprot.py`: PASS. Production C functions, real mprotect faults, modelled `mprotect_range`.
- llvm-mingw 20260421: `wow64fex` with all overlays compiles and links; exports equal the committed `xtajit.dll`.
- Host tests naming `virtual_ios`: no new failure against base. Some fail on base too.
- Harness edits: `check-self-write.py` (8th VPROT bit, `page_size`), `check-fex-section-skip.py` (later overlay).
- Not done: iOS compile of `virtual_ios.c`, any device run, any run of the FEX fault handler, GTA SA, SA-MP.

## Remaining
Device run: SA-MP with mods; check `[smc-guestprot]` (must be absent), `[smc-hot]`, fault lines, frame rate.
No crash in this ledger (17.14, 17.15) is shown to come from this defect.
