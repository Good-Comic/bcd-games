# MAP: remove the Epic Games and GOG stores

Status: PORT-ONLY (awaiting test). Branch `samp-edition`, base `fe2ec0de`. Deletion only; no upstream source copied.

| change | target |
|---|---|
| deleted | `app/Madeira/BCDEpic/`, `app/Madeira/BCDGOG/` (with `Galaxy/`) |
| sources unlisted | `app/Madeira.xcodeproj/project.pbxproj` |
| hooks removed | `BCDLiveStore.swift`, `BCDGamePageLive.swift`, `ContentView.swift`, `BCDAccounts.swift`, `BCDAccountsLive.swift`, `ExternalDrives.swift`, `BCDLiveFrontEnd.swift` |
| defect from strip-ea repaired | `BCDLiveStore.swift`: 7 calls to the deleted `ea()` |
| Epic and GOG options removed (`env.BCD_EPIC_HOST_START` kept: auto-tune rules name it) | `ConfigCatalog.generated.swift`, `build/tools/gen-config-catalog.py` |
| Epic and GOG check steps and their scripts removed | `.github/workflows/build-ipa.yml`, `tests/host/` |

Kept: Steam (the reported GTA SA copy is Steam's), `BCDStoreFront.epic` and `.gog` (stored data, preview samples),
`BCDContent/`, inert Epic and GOG code in `Library.swift`, `bcd-host/`.

Known stale host checks (their workflow steps are `continue-on-error`): `check-bcd-game-page.py`,
`check-bcd-launch.py`, `check-bcd-live.py`, `check-cloud-pending.py`, `check-dock-ea-installer.py`,
`check-game-recommendations.py`.

Verification (Linux): no reference to a deleted top-level symbol found by text search; tree-sitter error count of each
edited Swift file not higher than before. Not verified: Swift compile, Xcode build, IPA, run time, size change.
