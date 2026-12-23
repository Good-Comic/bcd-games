# MAP: remove the EA store

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `f4e80546`. Deletion only; no upstream source copied.

Purpose: GTA SA + SA-MP edition needs no EA store. It was off by default (`env.BCD_EA`).

| change | target |
|---|---|
| deleted, 7 files | `app/Madeira/SwiftEA/` |
| deleted, 4 files | `app/Madeira/BCDEA/` |
| deleted (only held the EA card) | `app/Madeira/BCDStores/BCDStoreCards.swift` |
| 12 sources unlisted | `app/Madeira.xcodeproj/project.pbxproj` |
| hooks removed | `BCDLiveStore.swift` (also unused `present`), `BCDGamePageLive.swift`, `BCDGamePage.swift`, `BCDAccountsLive.swift`, `ContentView.swift` |
| `BCDStoreFront.ea` removed | `BCDStore.swift` |
| `env.BCD_EA` entry removed, download note reworded | `ConfigCatalog.generated.swift`, `build/tools/gen-config-catalog.py`, `BCDSettingsSections.swift` |
| rows and text for deleted files | both `THIRD-PARTY-NOTICES.md`, `licenses/THIRD-PARTY-NOTICES.txt` |
| 2 check steps, 2 checks, `ea-formats/` removed | `.github/workflows/build-ipa.yml`, `tests/host/` |
| Play start count 5 to 4, EAAPI entry dropped | `check-bcd-launch.py`, `check-bcd-live.py`, `check-game-recommendations.py`, `check-parity.py` |

Kept: EA handling that is not the store (EA app launcher in `BCDLaunchers.swift`, EA installer lines in
`DockInstallers.swift`, `MADEIRA_EA_CEF`, auto-tune rules). Candidate for a separate patch. `extraStoreCards`
in `BCDAccounts.swift` stays with its empty default.

Behavior (inferred from source, not run): a stored EA sign-in stays in the Keychain, unread; a set `env.BCD_EA`
does nothing; an installed EA store game keeps its library entry without store actions or EA licence setup.

Verification: see the handoff of this patch. Not verified: Swift compile, Xcode build, IPA, run time, size change.
