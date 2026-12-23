# MAP: remove the Japanese locale font

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `35073890`. PORT-ONLY.

Source: `tools/fetch-japanese-font.sh` header: without the file the app builds and runs, the game page hides the
Japanese switch and `MADEIRA_JAPANESE = 1` changes nothing (`app/Madeira/BCDJapanese.c:275`).

| change | purpose |
|---|---|
| added: delete `fonts-ja/NotoSansJP-Regular.otf` from the archived app | 4,533,028 bytes; Japanese locale only |

Kept: the fetch step and the licence files.
Verification: actionlint and patch apply only. Not built on macOS.
