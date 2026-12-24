
## 2026-12-24: FEX upstream x86 fixes (patches saved, not wired in)

- Branch `samp-edition`, base `811690b4`. FEX submodule pin `a0ee5272` (branch `ios-port-2607`, upstream tag FEX-2607).
- Saved: `tools/fex-upstream/` (19 patches + `series`, cut from FEX-Emu/FEX `main`, paths `FEXCore` and `Source` only).
- Verified: each applies in `series` order to the clean pin. Not applied on top of the `patch-fex-ios-*.py` overlays. Not compiled, not tested, not on iOS.
- The earlier 18-patch set, tests and `libwow64fex.dll` were lost in a workspace reset. This set was re-selected and may differ.
- Did not apply to the clean pin: 21b8f8e20, e4e45bcc5, 7236c2bf0, 93def4206, 68f4c5fbc, c87ff7d02.
- Not identified: the INT3/INT 2C fix from the lost set.
- Uncommitted changes: none.
- Next: apply after the overlays in `tools/build-xtajit-wow64.sh` (fail on any error); add the patches to the stamp in `tools/check-xtajit-shipped.py`; build (`ninja -C <build> wow64fex`, llvm-mingw); rewrite `tests/fex-x86/`; run the FEX 32-bit suite; CI IPA build; device test.
