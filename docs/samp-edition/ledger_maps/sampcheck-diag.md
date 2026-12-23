# MAP: sampcheck diagnostics

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `64eaf083`.
Source: user's `sampcheck.c` (author: a previous agent) -> `tools/sampcheck/sampcheck.c`, then edited.

Change: last error cleared per step; values logged for remote wait, read, suspend, context, breakpoint.
Build: `i686-w64-mingw32-gcc -O1 -Wall -static -o sampcheck.exe tools/sampcheck/sampcheck.c` (GCC 13). Not run.

Row 17.7: `MADEIRA_REAL_SUSPEND=1` (`bcd.cfg` `real-suspend = 1`, `ContentView.swift`) makes SuspendThread hold the
thread. Default left off: `ContentView.swift` records a deadlock risk. Compare both runs before changing it.
