# MAP: IPA build on Intel runners

Status: PORT-ONLY (awaiting test). Base `c338a74b`.
Source `.github/workflows/build-ipa.yml` -> `tools/gen-intel-ipa-workflow.py` -> `.github/workflows/build-ipa-intel.yml`.
`build-ipa.yml` is unchanged. After editing it, run the generator; the push starts an Intel build.

| difference | reason |
|---|---|
| no `brew install` | Intel run 50855560559 failed on Homebrew (no x86_64 bottles; MAP: ci-gate-and-runner) |
| ninja 1.13.0, meson 1.9.2 from PyPI | replaces Homebrew |
| clang, lld, llvm tools from llvm-mingw 20260421 (universal) | replaces Homebrew llvm/lld |
| bison 3.8.2 from source, SHA-256 checked, cached | macOS has 2.3 |
| wine-native cache key has `x86_64` | host executables |
| Cargo key has `x86_64`, falls back to the arm64 entry | crate downloads are reusable |
| FEX WOW64 CMake cache removed before build | an arm64 cache names `/opt/homebrew` tools |
| Metal compiler probe tests the compiler's exit status | the source pipeline tests `head` |
| `contents: read`, own concurrency group, `-intel` artifact names | must not cancel or overwrite the arm64 build |

Same keys as arm64 (iOS or Windows output, or universal): gnutls, ffmpeg, llvm-mingw, FEX iOS, FEX WOW64,
LLVM 15.0.7, i386 farm, dxmt-ios. dxmt-ios matches only with the same Xcode version.

Verification (Linux): generator `--check` passes; actionlint clean; `bash -n` on every run block.
Not run on macOS. Cache hits not observed. llvm-mingw as the PE cross compiler for `wine/build-macos` is untested.

## Run 1 on `3f525c29`: failed in "Intel tools (clang, lld, llvm)"
The check ran `llvm-dlltool --version`, which exits 1 on a working tool. FEX and LLVM errors after it come from
`always()` steps. The check now writes an import library. The step script passes on Linux with llvm-mingw 20260421
(x86_64 Ubuntu build, not the macOS one).
