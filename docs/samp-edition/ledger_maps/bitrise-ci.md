# MAP: IPA build on Bitrise Build Hub

Status: PORT-ONLY (awaiting test). Source `.github/workflows/build-ipa.yml` -> `build-ipa-bitrise.yml`, a copy.
Later edits to the source do not reach the copy by themselves. No other workflow is changed.

Differences: `runs-on: bitrise-runner-lomRunner`; host check and missing zstd, cmake, rustup; newest Xcode 26 only;
FEX WOW64 CMake cache reset; own Cargo cache key; Metal compiler probe tests its exit status; slow checks skipped on
push; `contents: read`; `-bitrise` artifact names.

Verification (Linux): actionlint clean, `bash -n` on every run block. Not run on Bitrise. The pool image is unknown.
