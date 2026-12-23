# MAP: package check failed on a tracked DLL

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `dcc212a5`. PORT-ONLY.

| stage | root cause | repair |
|---|---|---|
| "SAMP - verify no OpenGL or Vulkan libraries in the app" | `dcc212a5` removed the step that deleted the tracked `arm64ec-windows/dxcompiler-optin.dll`. The check fails on any `dxcompiler*.dll` and runs before the ARM64EC removal step. | delete the file from the archived app in the earlier removal step |

Verification: found by reading the workflow and `git ls-files`. Not run on macOS.
