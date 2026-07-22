## 2026-07-22 (11:29) — Derivation prelude: passing key modulation (Task 2)

Gave the derivation prelude an audible home->dominant->home passing key journey
(Task 2), corpus-grounded and 0179-safe.

Corpus mining (bach.db D-minor little preludes 926/935/940): the tonal goal is the
DOMINANT (not the relative major); the excursion occupies the middle and returns home
~0.80; the modulations are PASSING (no interior cadence).

Design (modulation-journey machinery kept SEPARABLE from the prelude verbs, per the
whole-piece-development framework):
- prelude_derivation.plan_spine builds a region-anchored journey
  [(1,home),(dom_start,dominant(home)),(reprise_start,home)] via a shared
  derivation_regions(body_end) helper -- dom_start ~0.35 (mid-development), reprise_start
  = ret_end+1 so the thematic reprise coincides with the tonal return (a modal v->i home).
  The single explicit final cadence is kept (D017: one close, no interior stamp).
- build_derivation_ledger threads the journey: each key area OPENS on its LOCAL tonic
  (departure + reprise bars reset to degree 1); the RETURN region is reconceived from the
  fixed deg-5 "over the home dominant" to a tonic-centred LOCAL prolongation ending on the
  local tonic. A falsifiable assert requires the RETURN to sit in one non-home area.
- ledger_to_specs stamps from_key = key_at_bar(journey, bar), matching the grid keying so
  the note's local_key frame is consistent (finding 0179). trace_ledger tags each bar's key.

One root-cause fix mid-build: a literal_repeat (bars 25-27) traced to deg1 & deg5 sharing
a chord tone the register-targeted spun seat collapses; fixed at the DESIGN level (RETURN
uses step-adjacent degrees 1/7, like the baseline's proven-safe 5/4), not a knob.

Verify (Dm/1000/40b): Dm[1-12]/Am[13-29]/Dm[30-40], 0 errors, engraving clean, key_corr
0.706->0.773. Bob + Chaz clean; lawcheck + 73 regression + 14 derivation tests pass.
Audition bundle at d:\downloads\prelude_Dm_1000\.

Taste flag: built the MINOR dominant (Am, pipeline dominant_label="v"); the corpus (926)
tonicises A MAJOR -- a 1-line swap if a brighter excursion is wanted.
