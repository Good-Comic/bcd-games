# SAMP edition ledger

Authoritative record of progress. Branch `samp-edition`, base `lompom/bcd` `7a93306d`.
Never delete or reorder rows; change status in place.
Statuses: TODO, COPIED (awaiting test), PORT-ONLY (awaiting test), TESTED, SAME, SKIPPED, NOT FOUND, BLOCKED.

| line | feature | status |
|---|---|---|
| 1 | Repository and branch setup (MAP: repo-setup) | TESTED |
| 2 | Build environment audit. CI is GitHub Actions; no macOS/Xcode in the agent container | TODO |
| 2.1 | Runner label is a dispatch input, default rig-rig-ios; token read-only (MAP: rig-runner). Reverted: no job was picked up; owner asked for macos-15 only | SKIPPED |
| 2.2 | One-job test workflow for the Rig runner, push to samp-edition only (MAP: rig-test). rig-rig-ios stayed queued; now tries rig-macos-15-small | PORT-ONLY (awaiting test) |
| 2.3 | IPA build on macos-26-intel / macos-15-intel, generated from build-ipa.yml (MAP: intel-ci) | PORT-ONLY (awaiting test) |
| 2.4 | IPA build on the Bitrise Build Hub pool, separate workflow (MAP: bitrise-ci) | PORT-ONLY (awaiting test) |
| 3 | IPA build pipeline audit. Inputs, submodules, run history done (MAP: ci-gate-and-runner); 944 steps not all audited | TODO |
| 4 | IPA dependency repairs | TODO |
| 4.1 | Workflow repository gate accepts lompom/bcd (MAP: ci-gate-and-runner). Job started: run 51212137909 | TESTED |
| 4.2 | Runner restored to arm64 macos-15 (MAP: ci-gate-and-runner) | COPIED (awaiting test) |
| 4.3 | Submodule contents equal the vendored copy of the old pins (MAP: submodule-equivalence) | SAME |
| 4.4 | i386 farm build is fatal, and prints its log on failure (MAP: fatal-i386) | PORT-ONLY (awaiting test) |
| 4.5 | .gitmodules names branches that do not exist on the FEX, wine, dxmt remotes (only main) | TODO |
| 4.6 | Last green run warned: cnc-ddraw, d3d8to9 differ from SHA256SUMS (need for GTA SA not checked) | TODO |
| 4.7 | Remove tracked dxcompiler-optin.dll before the package check, which failed on it (MAP: fix-dxc-check) | PORT-ONLY (awaiting test) |
| 4.8 | Remove 39 host-test calls from fatal steps; four crashed on a removed step (MAP: fix-fatal-tests) | PORT-ONLY (awaiting test) |
| 4.9 | Codemagic build: codemagic.yaml runs build-ipa.yml through tools/codemagic-run.py (MAP: codemagic) | PORT-ONLY (awaiting test) |
| 5 | IPA compilation and packaging | TODO |
| 6 | General BCD build baseline | TODO |
| 7 | SA-MP dependency inventory (MAP: dependency-inventory), first pass only | TODO |
| 8 | Dedicated runtime configuration | TODO |
| 8.1 | Stop building and bundling the x64 LuaJIT replacements for LOVE games (MAP: strip-luajit) | PORT-ONLY (awaiting test) |
| 8.2 | Stop building and bundling the ICU libraries for 64-bit Qt 6 programs (MAP: strip-icu) | PORT-ONLY (awaiting test) |
| 8.3 | Remove the Japanese locale font from the packaged app (MAP: strip-japanese-font) | PORT-ONLY (awaiting test) |
| 8.4 | Remove the 64-bit Start menu test programs from the packaged app (MAP: strip-x64-tests) | PORT-ONLY (awaiting test) |
| 8.5 | Stop building what the package no longer carries; verify the 32-bit DLL set (MAP: strip-build-steps) | PORT-ONLY (awaiting test) |
| 8.6 | Stop building Dock host, BCD Host, system tests; stop fetching x64 VC++ runtime (MAP: strip-x64-extras) | PORT-ONLY (awaiting test) |
| 8.7 | Remove ARM64 test programs, games and the HTML engine from the packaged app (MAP: strip-aa64-extras) | PORT-ONLY (awaiting test) |
| 8.8 | Remove the Amazon Games store from the app (MAP: strip-amazon) | PORT-ONLY (awaiting test) |
| 8.9 | Remove the itch.io store from the app; archive readers kept for mod import (MAP: strip-itch) | PORT-ONLY (awaiting test) |
| 8.10 | Remove the EA store from the app (MAP: strip-ea) | PORT-ONLY (awaiting test) |
| 8.11 | Remove the Epic Games and GOG stores; remove 7 leftover `ea()` calls from 8.10. Steam kept (MAP: strip-epic-gog) | PORT-ONLY (awaiting test) |
| 9 | Wine configuration | TODO |
| 9.1 | Remove the x64 (ARM64EC) Wine set from the packaged app (MAP: strip-arm64ec) | PORT-ONLY (awaiting test) |
| 9.2 | Stop building unused 32-bit Wine modules and programs (MAP: strip-i386). Wine part built on Linux, DXMT skipped | PORT-ONLY (awaiting test) |
| 9.3 | Remove ieframe.dll and vbscript.dll from the ARM64 set in the packaged app (MAP: strip-ieframe) | PORT-ONLY (awaiting test) |
| 10 | FEX configuration | TODO |
| 10.1 | Hot self-modifying-code pages on by default (`MADEIRA_SMC_HOT_PAGE=64`) for code-patching mods (MAP: samp-smc-hot) | PORT-ONLY (awaiting test) |
| 10.2 | Call-return stack reset limited to one per thread per 50 ms (`MADEIRA_CALLRET_RESET_RATE=50`) (MAP: samp-smc-hot) | PORT-ONLY (awaiting test) |
| 10.3 | WoW64 write trap kept apart from guest protection; write faults checked against it (MAP: samp-smc-guestprot) | PORT-ONLY (awaiting test) |
| 10.4 | 4 KB guest pages in 16 KB host pages: trap no longer lost beside writable memory (MAP: samp-smc-guestprot) | PORT-ONLY (awaiting test) |
| 11 | DXMT and graphics configuration | TODO |
| 11.1 | Stop building and bundling OpenGL and Vulkan libraries (MAP: strip-gl-vulkan) | PORT-ONLY (awaiting test) |
| 11.2 | Stop building and bundling the DirectX Shader Compiler, dxcompiler-optin.dll (MAP: strip-dxcompiler) | PORT-ONLY (awaiting test) |
| 11.3 | Remove Apple's Metal shader converter (Direct3D 12) from the packaged app (MAP: strip-msc) | PORT-ONLY (awaiting test) |
| 11.4 | Remove the Direct3D 12 DLLs and test programs from the packaged app (MAP: strip-dx12-dlls) | PORT-ONLY (awaiting test) |
| 11.5 | Remove wined3d, its d3d9 and opengl32 from the ARM64 set in the packaged app (MAP: strip-wined3d) | PORT-ONLY (awaiting test) |
| 11.6 | Stop building d3d8to9, cnc-ddraw and the smoke tests (MAP: strip-opt-in-gfx) | PORT-ONLY (awaiting test) |
| 11.7 | Stop building the Direct3D 12 unix side; index store off; OTA step removed (MAP: strip-d3d12-unix) | PORT-ONLY (awaiting test) |
| 12 | Audio configuration | TODO |
| 12.1 | Remove the General MIDI sound bank from the packaged app (MAP: strip-midi-bank) | PORT-ONLY (awaiting test) |
| 13 | Input configuration | TODO |
| 14 | Networking configuration | TODO |
| 15 | GTA process discovery | TODO |
| 16 | SA-MP module verification. Prior work: tools/samp-proxy (loads samp.dll), unverified | TODO |
| 17 | Live process targeting. Prior work: samp.exe remote write/thread commits, unverified | TODO |
| 17.1 | samp.exe remote write: accept the target-window address wow64 passes (MAP: samp-remote-write) | TESTED |
| 17.2 | Log remote thread creation, resume and LoadLibrary result (MAP: samp-inject-diag) | TESTED |
| 17.3 | VirtualProtect with a read-only OldProtect pointer returns an error instead of faulting in the syscall (MAP: samp-readonly-oldprot) | TESTED |
| 17.4 | Hold samp.exe's resume until LoadLibrary ends; OldProtect check uses the host page (MAP: samp-resume-wait) | PORT-ONLY (awaiting test) |
| 17.5 | 32-bit programs write their own code with WriteProcessMemory by default (MAP: samp-check-fixes) | TESTED |
| 17.6 | sampcheck.exe takes the samp.exe cross-process write path (MAP: samp-check-fixes) | TESTED |
| 17.7 | SuspendThread does not stop a running thread; GetThreadContext, hardware breakpoint fail (MAP: samp-check-fixes). Remaining: hardware breakpoint (suspend: 17.9, 17.10; context: 17.12) | TODO |
| 17.8 | sampcheck in the tree; reports values and no stale error codes (MAP: sampcheck-diag) | TESTED |
| 17.9 | SuspendThread stops a running thread with `real-suspend = 1`: user run, 2026-12-23 (MAP: samp-check-results) | TESTED |
| 17.10 | A 32-bit caller's SuspendThread holds the thread when MADEIRA_REAL_SUSPEND is unset (MAP: samp-real-suspend) | PORT-ONLY (awaiting test) |
| 17.11 | "sampcheck.exe -c" stays suspended like gta_sa.exe; its forced start deadlocked the remote thread on the loader lock (MAP: samp-check-suspend) | TESTED |
| 17.12 | GetThreadContext reads registers of a thread running 32-bit code (MAP: samp-wow-context) | TESTED |
| 17.13 | VirtualProtect with OldProtect in a read-only page stores the value and succeeds; replaces the 17.3 refusal (MAP: samp-oldprot-store) | TESTED |
| 17.14 | BASS.dll unpacker jumps to 0x3482a074 during load; LoadLibrary returns 0, game runs without SA-MP (MAP: samp-bass-noexec) | PORT-ONLY (awaiting test) |
| 17.15 | gta_sa.exe NULL read at 0x534134 after samp.dll loads (MAP: samp-crash-534134) | TODO |
| 17.16 | [gta-fault]: a NULL access in gta_sa.exe logs the model ID and collision pointer behind each register (MAP: samp-crash-534134) | PORT-ONLY (awaiting test) |
| 17.17 | SA-MP launch audit and roadmap (MAP: ../ROADMAP) | TODO |
| 17.18 | 32-bit XAudio2/XACT set restored; build fails on a missing SA-MP DLL (MAP: strip-i386) | PORT-ONLY (awaiting test) |
| 17.19 | All 32-bit libraries but Direct3D 12 and scanner/camera ones are built again (MAP: strip-i386). Compiled on Linux, not on macOS, not run | PORT-ONLY (awaiting test) |
| 17.20 | [gta-fault] also reports from the BSD fault path, where the 0x534134 crash arrives (MAP: samp-crash-534134) | PORT-ONLY (awaiting test) |
| 17.21 | [gta-fault] lists the col slots of a model without collision; 0x534134 traced to model 3991 in GetBoundRect (MAP: samp-crash-534134) | TESTED |
| 17.22 | samp.dll writes ret over InitImageList (0x4083C0); one-byte test copy given to the user (MAP: samp-crash-534134) | TODO |
| 17.23 | [gta-fault] also reports the IMG list, InitImageList byte and game state (MAP: samp-crash-534134) | PORT-ONLY (awaiting test) |
| 17.24 | The IPA packaged an old xtajit.dll without this branch's FEX changes; rebuilt, and the build now fails on a stale one (MAP: samp-xtajit-stale) | PORT-ONLY (awaiting test) |
| 17.25 | [gta-fault] lists the calls and jumps samp.dll wrote into gta_sa.exe (MAP: samp-crash-534134) | PORT-ONLY (awaiting test) |
| 17.26 | gta_sa.exe InitImageList restored after samp.dll disables it, SA-MP launch only (MAP: samp-crash-534134) | PORT-ONLY (awaiting test) |
| 18 | Process lifetime monitoring | TODO |
| 19 | Runtime optimizations | TODO |
| 20 | Dedicated packaging | TODO |
| 21 | Performance measurements | TODO |
| 22 | Final SA-MP compatibility verification. User report: GTA SA (Steam) and SA-MP run (MAP: runtime-user-report) | TODO |
| 10.5 | 19 upstream FEX x86 patches applied after the iOS overlays; xtajit.dll rebuilt on Linux (samp-edition/RUNTIME_MAP.md) | PORT-ONLY (awaiting test) |
