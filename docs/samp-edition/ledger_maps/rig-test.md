# MAP: test whether Rig picks up jobs from this repository

Target: `.github/workflows/rig-test.yml` (new), branch `samp-edition`, base `053199ba`. PORT-ONLY.

| stage | question | change |
|---|---|---|
| job start | the IPA job stayed queued on `rig-rig-ios`; cause not known | one short job on the same label, no checkout, no token permissions |

Verification: actionlint only. Delete the file once the question is answered.

Base `782fb616`: the job stayed queued on `rig-rig-ios` (owner's report). Label changed to the ready-made `rig-macos-15-small`.
