# MAP: stop building the Direct3D 12 unix side; trim two workflow costs

Branch `samp-edition`, base `25e4e618`. PORT-ONLY. Status: awaiting test.

| change | design basis | purpose |
|---|---|---|
| new `build/dxmt-ios/d3d12_stub.c` | `winemetal_unix.c:6960` (dxmt `0932063f`), `Madeira-Bridging-Header.h` (`madeira_d3d12_canary_run_log`) | keeps the two referenced symbols linkable |
| `build/dxmt-ios/build.sh`: `MADEIRA_D3D12_STUB=1` compiles the stub only | replaces msc_canary, madeira_ir_unix, madeira_sm5_ia, madeira_ags, madeira_sc_pack | D3D12 DLLs and converter are already stripped |
| workflow: set the variable, add the stub to the cache key | | |
| workflow: `COMPILER_INDEX_STORE_ENABLE=NO` | index data is for the Xcode editor | shorter archive, not measured |
| workflow: remove the OTA signing step | failed in the last run: `B2_KEY_ID` not set | log noise |

Direct3D 12 does not work in this edition.
Tests still required: iOS build (link), GTA SA launch, SA-MP join.
