# MAP: read-only OldProtect pointer

Status: PORT-ONLY (awaiting test). Branch `samp-edition`.

Log of 2026-12-23: `samp.dll` loads in GTA SA 1.0; while `BASS.dll` unpacks, thread `00b4` faults in native code
writing `0x7211054274` (BASS's RX page) and then waits for ever. `LoadLibrary` never returns.

| target | behaviour |
|---|---|
| `build/ntdll-unix/virtual_ios.c`, `NtProtectVirtualMemory` | a non-writable `old_prot` gives `STATUS_ACCESS_VIOLATION`, no change |

Inference: the faulting native store is this call's `*old_prot` (the binary was not symbolized). The existing
round 668 early store did not log, so the pointer was not inside the range being changed.
Design basis: Windows checks the OldProtect pointer before changing protection (from memory, not verified).
Risk: BASS may need the call to succeed. New log line: `[ntprotect-ro-oldprot]`.
Not compiled for iOS, not run.
