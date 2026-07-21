## 2026-07-21 (19:42) — 0179 canonical fix: notes carry their own local_key; speller never re-derives

Finding 0179 (a tonicised fugue subject crashed engraving with a triple accidental)
reframed and fixed CANONICALLY on s/spelling-explicit (off master, 3 commits).

ROOT (operator ruling "guess is illegal"): spell_voice re-derived each note's letter
by joining note.degree against a SEPARATELY-maintained grid.local_key. The two are
denormalised copies of one fact (the key the degree is in), produced by different
subsystems, re-joined by matching -- so they drift (a tonicised statement the journey
never recorded). Re-deriving downstream what the emitter already knew is a guess
(D008/L025). The _fold assert was the guard correctly refusing to guess.

FIX: Note gains local_key (str|None); spell_voice reads it and DROPS the grid entirely
(L017). _fold stays as a note-internal-consistency validator; a missing local_key
asserts (no silent grid fallback). Every emitter stamps the frame it minted its notes
in, at the render boundary: render_figuration (all figuration families incl. spun_*),
render_entry, render_episode, render_cadence, render_exordium, render_variation,
render_arioso, render_surface, render_melody_core, render_gait(+_development), and
dialogue_model.render_body stamp their span key (from_key / spec.local_key / home_key);
the two degree-against-the-slot emitters (ritornello grammar, fortspinnung tower) stamp
the per-onset slot key they already computed the degree in.

VERIFY: fugue Am/1000 engraves (0179 repro fixed; the tonicised G spells G-natural in
its Dm frame, 0 errors). 48-genre sweep: 39 engrave; the rest fail for PRE-EXISTING
non-spelling reasons confirmed identical on master (planner bar-count, GestureSeed
signature drift, unusual metres, the bwv1054 grammar degree bug, a 3-voice staff limit).
79 spelling-path tests pass incl. the tonicised positive + two reject fixtures. lawcheck
clean (M008 split: notation_key_helpers_test out of notation_spelling_test).

NOT integrated / not pruned -- awaiting operator go. Separate: the derivation-prelude
Task 1 (spun_parallel reduction) sits committed... no, UNCOMMITTED on s/seed-audition.
