# MAP: remove the General MIDI sound bank

Target: `.github/workflows/build-ipa.yml`, branch `samp-edition`, base `01a43eb7`. PORT-ONLY.

Source: `build/ntdll-unix/bcd_midi_ios.c:242` reports no MIDI device when there is no bank.
`build/ntdll-unix/bcd_midi_synth_ios.m:147` looks up `soundfont/TimGM6mb.sf2` in the app.

| change | purpose |
|---|---|
| added: delete `soundfont/TimGM6mb.sf2` from the archived app | about 5.7 MB; used for MIDI music only |

Kept: the MIDI driver, the fetch step, the notice. A bank in Documents/SoundFonts still works.
Assumption, not verified in game: GTA SA plays its audio from its own stream files and sound effects, not MIDI.
Verification: actionlint and patch apply only. Not built on macOS.
