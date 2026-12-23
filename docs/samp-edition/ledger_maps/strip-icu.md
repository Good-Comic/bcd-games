# MAP: strip the ICU opt-in libraries

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `bfa4a171`. PORT-ONLY.

Source: the workflow comments on the removed steps: `icuuc-optin.dll` and `icuin-optin.dll` are ARM64EC
builds for Qt 6 programs. No copy is tracked in git.

| change | purpose |
|---|---|
| removed: restore, build, save of ICU | not built or shipped |
| removed: "Check the ICU opt-in DLLs" | it tests the removed build |
| added: package check refuses `icu*-optin.dll` | nothing left over ships |

Kept: `tools/build-icu-optin.sh`, `build/icu-win/`. The opt-in DLL name check may report them missing
(continue-on-error).
Verification: actionlint and patch apply only. Not built on macOS. Size and time saved: not measured
(the removed workflow comment says about 14 MB for the two DLLs and their stamp).
