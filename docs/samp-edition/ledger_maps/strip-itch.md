# MAP: remove the itch.io store

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `f00e1c06`. Deletion only; no upstream source copied.

Purpose: GTA SA + SA-MP edition needs no itch.io store.

| change | target |
|---|---|
| deleted, 3 files | `app/Madeira/SwiftItch/` `ItchAPI.swift`, `ItchInstall.swift`, `ItchLibrary.swift` |
| deleted, 2 files | `app/Madeira/BCDItch/` |
| 5 sources unlisted | `app/Madeira.xcodeproj/project.pbxproj` |
| hooks removed | `BCDLiveStore.swift`, `BCDLiveFrontEnd.swift`, `BCDGamePageLive.swift`, `BCDLibraryView.swift`, `BCDStores/BCDStoreCards.swift` |
| `BCDStoreFront.itch`, `openStoreTool` removed | `BCDStore.swift` |
| `env.BCD_ITCH` entry removed, download note reworded | `ConfigCatalog.generated.swift`, `build/tools/gen-config-catalog.py`, `BCDSettingsSections.swift` |
| rows for the deleted files removed, text updated | both `THIRD-PARTY-NOTICES.md` |
| store check removed | `.github/workflows/build-ipa.yml`, `tests/host/check-itch.py` |
| Play start count 6 to 5, other expectations | `tests/host/` checks |

Kept: `SwiftItch/ItchArchive.swift`, `itch_7z.c`, `itch_7z.h` (`BCDMods/BCDModImport.swift` unpacks with them),
their .7z check, and `"itch"` in `BCDCompatibilityCore.swift` (accepted report ID format).

Behavior (inferred from source, not run): a stored itch.io key stays in the Keychain, unread; a set `env.BCD_ITCH`
does nothing; an installed itch.io game keeps its library entry without store actions.

Verification (Linux, python host checks, no swiftc): the checks that mention the touched files were run before and
after. `check-bcd-file-names.py` passes after its expectation and the index were updated. Checks that already failed
(no Swift, missing docs or release files) still fail; assertions past those points were not run.

Not verified: Swift compile, Xcode build, IPA, run time, size change.
