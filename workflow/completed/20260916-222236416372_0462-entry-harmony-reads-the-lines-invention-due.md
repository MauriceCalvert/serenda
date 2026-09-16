## 2026-09-16 (22:22) — #0462 entry harmony reads the lines (invention, duetto)

#0462 closed (branch s/f0462-minor-leading-tone). Measured Bach (canonical.db): the leading-tone speller and the
checker were both right; a leaping raised 7th is a dominant chord tone (86/89 over a dominant bass), and 68-80% of
invention/sinfonia 4/4 bars carry two+ chords. The planner gave an entry bar one whole-bar chord and never read the
countersubject. Now a block-rendered entry bar (invention, duetto) is planned per half-bar window from every note the
entries sound (renderers' own exordium_raw/entry_raw): non-figural chromatics must be licensed (pitch_is_licit moved to
theory.grid_harmony_warrant, shared with the checker) via V or the applied dominant of the sounding leading tone;
arrival half tonic unless excluded; best duration fit; unlicensable -> plan on, checker reports (D015). Woven sinfonia
keeps its whole-bar fit (is_woven hoisted to composition_model.woven); Cm/1000 note-identical to master.
Dropped after blind Bob: baking stored spellings into restatements (CS raised 6 vs subject Bb at every entry, checker
blind). Dm/1000 1 error -> 0, one note changed; Am/Gm/Cm/C/duetto Dm 0 errors; warnings up (chord_not_stated on
half-bar windows). No audition (operator): Bob 6/6 NOT FIT on pre-existing faults (bar-2 answer bend, episode parallel
octaves, repeats, closing unisons). Em invention (#0438) and Gm sinfonia (#0379) crash on master too.
