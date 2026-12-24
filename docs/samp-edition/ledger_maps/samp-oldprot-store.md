# MAP: write OldProtect into a read-only page

Status: PORT-ONLY (awaiting test). Branch `samp-edition`. Source and target base: `213fb82f`.
Design basis: native, no upstream source. Supersedes the refusal in `samp-readonly-oldprot` (17.3) and `samp-resume-wait`.

| target (`build/ntdll-unix/virtual_ios.c`) | purpose |
|---|---|
| `ios_store_old_prot` | grant RW on the host page, store, restore the previous protection |
| `NtProtectVirtualMemory` | redirect a non-writable `old_prot` to a local; write it out at both later returns |

Evidence: SA-MP injection works, then loading `BASS.dll` hangs. Its `OldProtect` pointer is in a page FEX write-protected.

Differences and risks:
- Windows would reject a page the program itself made read-only; this stores into it. The two cases are not told apart.
- FEX does not see the store. The page stays protected.
- Another thread can write to the page during the RW window without faulting.
- A page without read access is not written: the call returns `STATUS_ACCESS_VIOLATION` after the protection change.
- Log line: `[ntprotect-ro-oldprot]`.

Tests (Linux host, 2026-12-23): `tests/host/check-oldprot-store.py` passes (Mach calls modelled with `mprotect`).
Not compiled for iOS, not run. Remaining: CI IPA build; SA-MP start with `BASS.dll` loading.

Device check: `sampcheck.txt` must show `protect_oldptr_readonly returns TRUE` and `old value stored=4 want=4`
(`tools/sampcheck/sampcheck.c` logs the stored value).
