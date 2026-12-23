# MAP: sampcheck results, 2026-12-23

Status: record only. Input: user's `sampcheckfirst.txt` and `sampcheckcfg.txt` (diagnostic exe). Device not recorded.

| check | default | `real-suspend = 1` |
|---|---|---|
| `suspend_really_stops` | FAIL, counter moved | PASS, counter moved 0 |
| `get_thread_context` | Eip 0 | Eip 0 |
| `hardware_breakpoint` | handler not run | handler not run |
| remote write, `patch_rx_code` | err 5 | err 5 |

Build: not reported. The last successful GitHub run seen was 99, at `25e4e618`, without the SA-MP patches.
Runs 113 and 114 are at `0e3ff1db`, without `samp-check-fixes`. So rows 17.5 and 17.6 are not yet tested. Inference:
a Codemagic build was not checked.

`get_thread_context`: `ios_wow_capture` (`build/wineserver/mach_ios.c`) reports no registers for a thread running
32-bit code; the call still succeeds. Inferred cause of Eip 0 for the spinning thread. Open.
