## 2026-10-09 (01:52) — Preludes family lands; the frame's mode split refuses a lone-outlier valley

The preludes slice family lands on S1b. The register frame's mode split refuses a lone-outlier valley.

Cause of the earlier refusal (register_frame_test: a lute-low home leaked through): it was not the DCML staves. The re-mine admitted one new movement, BWV 924a, with upper home 66.0. That sits in the lute/harpsichord valley (62.3 -> 67.7) and narrows it to 3.73 st. BWV 847's lone 76.7, 3.84 st above the rest, then became the widest gap. band_nearest_mode cut 847 off and drew the harpsichord's home from a marginal that still held the five lutes.

Fix: band_nearest_mode splits only at a gap that leaves _MODE_MIN_MEMBERS (2) movements on each side; a one-movement "mode" is an outlier. It is a no-op on every frame that was live before (the inventions and the old preludes frame, measured at five band centres). It does change the census-only preludes_3v frame, whose middle and lower rows the old rule split into one-movement modes; no composed piece reads that frame. Test file: register_frame_quantile_test (outlier rejects, valley split, unimodal).

Landed: the preludes slice; _corpus/chord_quality.yaml; preludes/register_frame.yaml; device_schedule/preludes.yaml; the side files (break_grammar, prelude_journey, cell_vocabulary ...). Still held: half_bar_clock, the toccata lane's (toccata Gm/1005).

Pieces (16, before = master): praeludium G/1002 moved 6.1% and toccata Dm/1000 8.3% (warnings 38 -> 33). The other 14 are unmoved. All 16 have zero checker errors. Bob read both moved pieces blind and passed them, no BLOCKER. FLAWs:
- praeludium bars 19-20: the left hand is silent under the dominant (named on two reads of this seed; logged).
- toccata Dm bars 14-21: the bass rests and the texture sits low in bars 9-12.

Tests re-pinned:
- journey_vocabulary: the preludes median dwell 2 -> 6 bars an area (S4's confirmed areas).
- metre_seed: the 2026-10-09 finals pool closes minor 9/8 at two voices. The mode reject fixture moves to three voices (2/2 closes in major, not minor), and the brief-refusal fixture to minor three-voice 9/8. This should have been in the finals commit 21366d7ef, but metre_seed reads the pool through brief_resolver_metre and was missed there.

Wide targeted set (329 files): green apart from the known prelude_cell_pool_test (the live cell pool's drift, prelude lane) and score_video_test (imageio_ffmpeg absent from this venv).
