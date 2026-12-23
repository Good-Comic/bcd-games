# MAP: GetThreadContext on a thread running 32-bit code

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `15170d83`.
Input: `sampcheck.txt`, both runs: `GetThreadContext=1 Eip=00000000` (same results as `samp-check-results`).

| design basis | target | purpose |
|---|---|---|
| `FEX` `a0ee527` `Arm64Emitter.cpp` `x32::SRA`; `Source/Windows/WOW64/Module.cpp` `ReconstructThreadState` | `build/wineserver/mach_ios.c` `ios_wow_jit_regs` | guest registers from host registers |
| `FEX` `CPUBackend.h` `JITCodeHeader`, `JITCodeTail` | same | Eip, and proof that the pc is in a translated block |

| `FEX` `a0ee527` `Core.cpp:297` `ios_fex_rip_from_hostpc`; `variable_length_integer.h` `vl64pair` | `ios_wow_jit_rip` | exact Eip (COPIED, decoder rewritten in C) |

Not used: FEX `BTCpuSuspendLocalThread` (this Wine tree never calls it; it spins until the thread takes a fault).

Limits:
- EFlags and floating point are not from the live thread; floating point is not reported.
- A thread in the dispatcher, a FEX helper or host code still reports nothing.
- `SetThreadContext` on such a thread is still dropped. `hardware_breakpoint` is unchanged.

Tests (Linux): `check-wow-context` (new fake-memory case). Not compiled for iOS, not run on a device.
Device test: `get_thread_context` in `sampcheck.txt`.
