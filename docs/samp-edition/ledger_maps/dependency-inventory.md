# MAP: dependency inventory (first pass)

| component | class | basis |
|---|---|---|
| 32-bit Wine farm, WoW64 FEX (`xtajit.dll`), DXMT Direct3D 9 | REQUIRED | 32-bit Direct3D 9 game |
| 64-bit Wine set, wineserver, ARM64EC FEX | UNKNOWN (keep) | host side of a 32-bit session not traced |
| FFmpeg, winegstreamer | UNKNOWN (keep) | a GTA SA log in tests/fixtures concerns its MPEG-1 intro |
| OpenGL and Vulkan libraries | UNUSED | see strip-gl-vulkan |
| Direct3D 12 layer, shader converter, d3d12core, dxcompiler | UNKNOWN | not needed by the game; packaging checks require some |
| Test programs, 7-Zip, LuaJIT (LOVE), ICU, Japanese font, MIDI sound bank | UNKNOWN | runtime references not traced |
| Stores and accounts (Steam, Dock, GOG, Epic, itch, EA, Amazon) | UNKNOWN | compiled into the app; needs source changes |
