# MAP: injection outcome logging

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `c38f02ee`. Logging only, no behaviour change.
Design basis: the remote thread result, its LoadLibrary return value and the resume were not logged.

| `build/ntdll-unix/thread_ios.c` | log line |
|---|---|
| `NtCreateThreadEx`, other-process branch | `remote thread create: apc= result= tid=` |
| `NtTerminateThread`, that thread exiting itself | `remote thread exit: LoadLibrary returned` (0 = load failed) |
| `NtResumeThread`, after such a thread was made | `resume: handle= status= previous count=` |

All lines start `[samp-inject]`. The exit line assumes the thread's start routine is LoadLibrary and covers
any cross-process thread. Not compiled for iOS, not run.
