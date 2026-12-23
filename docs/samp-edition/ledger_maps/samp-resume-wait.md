# MAP: hold the resume until LoadLibrary ends

Status: PORT-ONLY (awaiting test). Branch `samp-edition`. Design basis: native, no upstream source.

| target | change |
|---|---|
| `build/ntdll-unix/thread_ios.c`, `NtResumeThread` | samp.exe resuming another thread of the injected process waits for the remote thread, 60 s at most |
| `build/ntdll-unix/virtual_ios.c`, `ios_caller_is_samp_exe` | no longer static |
| `build/ntdll-unix/virtual_ios.c`, OldProtect check | refuses only when the whole host page is read-only, so stores that worked keep working |

Evidence: in the 2026-12-23 log the resume came about 2 s after the remote thread was made, with LoadLibrary
still running. That samp.exe uses a timed wait is inferred. Not compiled for iOS, not run.
