# MAP: remove ieframe.dll and vbscript.dll from the ARM64 set

Branch `samp-edition`, base `cca7d8a9`. PORT-ONLY. Status: awaiting test.

Target: `.github/workflows/build-ipa.yml:6791`. Deleted from the archived app only; 2097152 bytes uncompressed.

Design basis:
- `build/wine-i386/build.sh:74` already leaves both out of the 32-bit set.
- `mshtml.dll`, `jscript.dll` and `iexplore.exe` are already removed (MAP: strip-aa64-extras).
- PE import and delay-import scan of the kept ARM64 files: nothing imports either.
- Text search of app sources, the prefix tarball listing and the workflow: no reference.

Also removed: the comment block left behind by the deleted OTA step.

Risk: COM and LoadLibrary loads do not show in an import scan.
Tests still required: iOS build, GTA SA launch, SA-MP join, check the log for a missing ieframe or vbscript.
