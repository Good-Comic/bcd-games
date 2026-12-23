# MAP: build on a Rig runner

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `d872988b`. PORT-ONLY.

| broken stage | root cause | change |
|---|---|---|
| job start | the GitHub `macos-15` job stayed queued for hours (owner's report) | `runs-on` is the `runner` input, default `rig-rig-ios` |

Also: `contents: write` to `read`. No step in the workflow downloads a release or pushes.

Requirement: the runner image must be macOS 26 (Xcode 26). The app uses the iOS 26 SDK (`glassEffect`);
Rig's macOS 15 image has Xcode 16 (https://userig.app/mac-runners).
Verification: actionlint only. Not run on Rig. Disk size and job time limit: not stated by Rig.

## Reverted (base `5806e024`)

The owner reports the job stayed queued on `rig-rig-ios`. Workflow restored to its `d872988b` content:
`runs-on: macos-15`, no `runner` input, `contents: write`.
