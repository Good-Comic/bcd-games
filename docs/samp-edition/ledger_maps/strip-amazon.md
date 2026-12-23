# MAP: remove the Amazon Games store

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `6f4bde39`. Deletion only; no upstream source copied.

Purpose: GTA SA + SA-MP edition needs no Amazon store. The store was off by default (`env.BCD_AMAZON`).

| change | target |
|---|---|
| deleted, 4 files | `app/Madeira/SwiftAmazon/` |
| deleted, 2 files | `app/Madeira/BCDAmazon/` |
| 6 sources unlisted | `app/Madeira.xcodeproj/project.pbxproj` |
| hooks removed | `BCDLiveStore.swift`, `BCDGamePageLive.swift`, `BCDStores/BCDStoreCards.swift` |
| `BCDStoreFront.amazon` removed | `BCDStore.swift` |
| `env.BCD_AMAZON` entry removed by hand | `ConfigCatalog.generated.swift` |
| Porthole rows for the deleted files removed | both `THIRD-PARTY-NOTICES.md` |
| sentence trimmed | `README.md` |
| check step and its 2 files removed | `.github/workflows/build-ipa.yml`, `tests/host/` |
| Play start count 7 to 6 | `check-bcd-launch.py`, `check-bcd-live.py`, `check-game-recommendations.py` |

Kept: `"amazon"` in `BCDCompatibilityCore.swift` (accepted report ID format, not the store).

Behavior (inferred from source, not run): stored Amazon sign-in stays in the Keychain, unread; a set `env.BCD_AMAZON`
does nothing; an already installed Amazon game keeps its library entry without store actions.

Verification (Linux, python host checks, no swiftc):
- `check-bcd-launch.py`, `check-bcd-live.py`, `check-game-recommendations.py`: exit 0.
- `check-ea.py`, `check-itch.py`: fail before and after on missing `docs/EA.md`, `docs/ITCH.md`; assertions past that
  point not run.
- `check-config-catalog.py`: fails before and after, same output.

Not verified: Swift compile, Xcode build, IPA, run time, size change.
