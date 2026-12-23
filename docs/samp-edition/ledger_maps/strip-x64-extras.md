# MAP: stop building x64-only and store-only extras

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `dcc212a5`. PORT-ONLY.

| removed step | why |
|---|---|
| Build Madeira Dock host | Steam helper; output is in `arm64ec-windows`, which is deleted |
| Build BCD Host | Epic helper; same |
| Build the system test programs | test programs; the x64 one is deleted, the x86 one is not needed |
| Fetch / report the VC++ runtime DLLs | x64 DLLs only (`x86_64-vcruntime`) |

Kept: the `x86_64-vcruntime` folder itself (Xcode folder reference).
Effect: Steam Dock and signed-in Epic starts are not offered; the test program entry does not start.
Verification: actionlint only. Not built on macOS.
