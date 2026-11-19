## 2026-11-19 (12:28) — Make raw instrument playback deterministic

Removed SFZ pitch, delay, and gain randomization and fixed string round-robin playback to the first sample. Checked all 23 active binding address maps and renewed all 11 affected temperament certificates. Focused tests passed (59). The checker-clean recorder and bassoon duetto rendered through the normal path at -23 LUFS. Reference loudness tests and the remaining attack-duration problem are recorded in docs/Tier3_Design/sample_playback_calibration.md.
