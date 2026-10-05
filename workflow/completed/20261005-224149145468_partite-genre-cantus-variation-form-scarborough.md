## 2026-10-05 (22:41) — Partite genre (cantus variation Form): Scarborough partite approved

The PARTITE genre (docs/Tier3_Design/partite_genre.md, S11 as built): a GIVEN tune stated whole once per
variation in one key, a fresh setting each time -- the Form `cantus_variation`. Scarborough Fair, seed 1000:
50 bars of 3/4 at crotchet 100 (93 s), six variations (tune top / bass / top over a syncopated walk / bass under
it / ornamented in the bass / ornamented on top with Bach's 16th + four 32nds + two 16ths run), then the close.
Operator: "great, partita approved"; blind Bob: FIT, narrowly.

How it got there (operator-steered by ear, the record in the design's S0-S10): import-certified level lines
(S3) were built, measured and removed -- the quaver level is a wall of the LINE envelope, semiquaver lines
rumbled, a constructed answering line shuttled ("complete fail"). Every line is now a walk (accompany's solver)
whose register falls through each phrase; the harmony is planned BEAT by beat so every beat's chord holds the
tune's note -- the root cure of the on-beat clashes after three patch rounds he called whack-a-mole.

Shared code, all byte-neutral elsewhere: accompany walk_grid(unit), Voicing.slot_relations, AreaGrid.avoid
(opt-in); admitting_skeletons(tune_raises) + subject_dcp_tune_raises (the checker's warrant for a given tune's
raised notes); skeleton_refusal names the onset rule; import_write drops exactly its own stems (a prefix match
deleted every import whose name extends it -- fixed, tested); canon_grid_infer.close_protos public.

Screen: invention + duetto seeds 1000-1011, .note and .trace byte-identical (24 pieces, baseline = HEAD export
via PYTHONPATH, probed). Targeted tests green (cantus_variation_test new; roster tests incl. a probe that skips
a genre refusing an unpinned draw).

Follow-up commit: the beat grid's dominant third (in minor V sounds C#, so it never holds a tune's natural 7th);
moves 10 upper-line notes of the approved piece, held back so v8 publishes exactly as heard.
