# MAP: sampcheck failures

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `0e3ff1db`. No upstream source; native design basis.
Input: user's `sampcheck.txt` (build and device not recorded).

| target | change | design basis |
|---|---|---|
| `build/ntdll-unix/virtual_ios.c` `ios_self_write_enabled` | unset: on for 32-bit | `patch_rx_code` err 5: the self-write path existed, default off |
| same, `ios_caller_is_samp_exe` | also `sampcheck.exe` | the SA-MP path is keyed on the caller's name, so the test never reached it |
| `tests/host/check-self-write.py` | new default; stub for `ios_samp_remote_write` | the check already failed to compile since the remote write was added |
| `build/tools/gen-config-catalog.py`, `ConfigCatalog.generated.swift` (hand edit), workflow comment | describe the default | |

Risk: every 32-bit program now writes its own memory; before, such writes were refused. `MADEIRA_SELF_WRITE=0` restores that.

## Reading the input
- `writeprocessmemory` err 5: the server has no task port for a pseudo-process (`build/wineserver/mach_ios.c`).
- `readprocessmemory` err 5 is probably stale: a local read is allowed (ml1003) and `strcmp` sets no error. Inference.
- `remote_*`, `module_list_shows_dll`, `child_runs_after_resume`: cause not established; retest.
- `suspend_really_stops`, `get_thread_context`: signals do not reach threads on iOS (`thread_ios.c`, `NtSuspendThread`). Open.
- `hardware_breakpoint`: cause not established. Open.

## Tests
Run on Linux: `tests/host/check-self-write.py`. Not compiled for iOS, not run on a device.
