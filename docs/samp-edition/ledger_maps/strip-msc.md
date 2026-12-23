# MAP: remove the Metal shader converter from the app

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `1d2f958c`. PORT-ONLY.

Source: `madeira-d3d12/src/unix/madeira_ir_unix.mm:158-168` loads `d3d12/libmetalirconverter.dylib` with
`dlopen` and returns with a log line if it cannot. `app/Madeira/ContentView.swift:2312-2323` runs a
canary with it only when `bcd.cfg d3d12 = 1`.

| change | purpose |
|---|---|
| added: delete the dylib from the archived app before packaging | 30,136,880 bytes uncompressed, Direct3D 12 only |

Kept: the tracked file (`build/madeira-d3d12/build-pe.sh:47` requires it), licence texts, Direct3D 12 DLLs.
Direct3D 12 programs will not work in this edition.
Verification: actionlint and patch apply only. Not built on macOS. IPA size change: not measured.
