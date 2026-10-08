## 2026-10-09 (01:20) — DCML S1b decided (one track per staff); finals refuse recitatives; prelude Am/1001 co-run crash fixed

DCML S1b decided; the finals extractor refuses recitatives; prelude Am/1001's co-run crash fixed; four tests repaired.

S1b, decided on measurement: a DCML transcription stays one track per STAFF. Against the played MIDI's own
actuators over the 88 suite files, per staff agrees in 67, per notated (staff, voice) pair in 16 -- MuseScore's
per-staff voices are engraving layers (806/1 spreads over six). The preludes family, re-mined on it, fell at its
own gate (the re-mined preludes register frame lets a lute-low home through: register_frame_test; solo_tacet loses a
seat) and stays HELD for that measured reason.

Finals: extract_bach_finals.FINAL_SOURCES_SQL refuses a movement the catalogue titles a recitative ("Recitative",
"Recit."): BWV 207/5, newly metred by S3, was toccata G/1003's hole (test bach_finals_sources_test). The
regenerated pool still gives the C-major four-voice running closes (fugue4 C/1, toccata C/1002) a sparse close --
the suite closes count two voices -- so the finals JSON stays HELD; no sparseness gate invented.

Prelude Am/1001 crashed (max() of an empty co-run window): its walk bars 16 and 19 change chord on beat 2, and the
relief pace left the second window with no attack. planner/spun_corun_fill._literal now walks the relief pace only in
a bar ONE chord holds. Am/1001 composes (41 bars, 0 errors); the 16 S6 pieces are unmoved by it. Test
corun_walk_window_test (spun_plans helpers take an optional home_key).

Tests repaired: checker_bowed_preludes (Note carries Ticks since the ticks lane -- the type check named Fraction; all
16 movements still fault exactly as calibrated), driver_block_strettos (walk_workers now required), spun_lines
(fixture seed 8 -> 7: the S6 grammar redrew seed 8's plan to three spun families), corun_wiring (BWV 860's swell
direction +1 -> -1 off the re-mined runner seats; pace and shape unchanged).

Left, not this programme's: the live motion_preludes_cells.yaml pool has drifted from its staged vocabulary (30 of
37 cells not rows of it; prelude_cell_pool_test fails on master) -- the prelude lane's re-promotion, ear-gated.
score_video_test needs imageio_ffmpeg in this venv (environment).
