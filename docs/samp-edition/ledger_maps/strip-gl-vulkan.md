# MAP: strip OpenGL and Vulkan libraries

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `cb03ce69`. PORT-ONLY.
GTA SA renders with Direct3D 9. No built-in setting for classic GTA SA turns OpenGL or Vulkan on
(searched `recommended/recommendations.json` and the Swift lists; only the Definitive Edition has an entry).

Removed 19 steps (944 -> 927 with the 2 added):
- MoltenVK, Mesa OSMesa + Zink: restore, 2 builds, save.
- KosmicKrisp: restore, host-library restore/save, build, save, stale drop, kk-retry shim.
- Lossless Scaling shader translator for Vulkan (`libbcd-dxbc-msl.dylib`).
- Patched MoltenVK: restore, build, save, stale drop.
- `winevulkan.dll` / `vulkan-1.dll` PE build.
- "Verify the OpenGL pieces", "Verify the Windows Vulkan pieces" (they require the removed files).

Added:
- `mkdir -p app/Madeira/gl app/Madeira/vulkan`: both are Xcode folder references (pbxproj `A2000705`, `A2000707`).
- A check after archiving that fails if either folder in the app holds a file.

Missing libraries at runtime: `app/Madeira/WineProcessBridge.m:544-556` logs "no" for Zink;
`WineProcessBridge.m` (vulkan key block) leaves Vulkan off and logs why. The sign phase skips an empty `gl/`.

Kept: the unix-side OpenGL/Vulkan objects linked into the app (exports are still checked), Wine source patches,
the stand-in `vulkan-1.dll`, `opengl32-optin.dll`.

Verification: actionlint 1.7.7 clean; no step refers to a removed step id; the new check returns 0 on empty
folders and 1 with a file (run on Linux). Not built on macOS. Size and time saved: not measured.
