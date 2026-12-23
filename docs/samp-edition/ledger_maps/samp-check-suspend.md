# MAP: keep sampcheck's child suspended

Status: PORT-ONLY (awaiting test). Branch `samp-edition`. No upstream source; native design basis.

Evidence (user's `bcd-log.txt`, 2026-12-23 14:39, sampcheck run with `real-suspend=1`):
- `[Wine init_done] overriding suspend=1` for the child (`server_ios.c`).
- `loader_section wait timed out in thread 00c4, blocked by 00b8` (00c4 remote thread, 00b8 child's first thread).
- `[srv-stuck] tid=00b8 suspend=1`, waiting; after the parent's resume, 00b8 took a `c0000005`.

Inference: the forced-running first thread holds the loader lock and is not woken while the server counts it suspended.
This explains `remote_thread_finishes`, `remote_dll_loaded`, `module_list_shows_dll`, `child_runs_after_resume`.
`gta_sa.exe -c` was already exempt, so this was a fault of the test path, not shown for GTA SA.

| target | change |
|---|---|
| `build/ntdll-unix/server_ios.c` `ios_keep_suspend_for_samp` | also `sampcheck.exe` with `-c` |

The log has `[samp-inject] remote thread` lines, so that build includes `samp-inject-diag` (not `25e4e618`, as
`samp-check-results` supposed). Test: the function cut into a Linux harness, `-Wall -Werror`, passes. Not compiled for iOS.
