## 2026-07-22 (19:31) — Tier 2 harmonic grid (T2) built + validated

Adds the Tier-2 harmonic grid (spec bach_clean_decoration_interpretive.md T2), the
second spine layer after the key-area map. Branch s/bach-deco-harmony.

analysis/interpret/: chords (pitch-class template matching, triads+sevenths, lru_cached),
harmony (chord-span segmentation over Tier-1 slices; inversion; function = tonic/
predominant/dominant/tonicisation, never roman numerals per L008/L009; local key from
tKeyArea), harmony_schema (tHarmony w/ method/confidence/run_date), harmony_build driver.

Ran over bach_clean.db (48s w/ chord cache): 882 pieces, 459,586 chord spans. Function
distribution: tonic 39% / predominant 23% / dominant 9% / tonicisation 5% / other 25%
(the honest ambiguous bucket for 2-voice implied harmony -> NCT/verify tail refines).

VALIDATOR (spec T2/S3) PASSES: a chord labelled dominant contains the local leading
tone -- 39,729 dominants, 0 missing. Enforced by construction: dominant detected by
ROOT INTERVAL (fifth / leading-tone root) + actual LT-membership, mode-independent, so
a minor-key raised-7 vii-dim IS dominant while the natural subtonic dim is NOT (bug
found + fixed mid-build: 1404 -> 0 LT-less dominants).

5 new falsifiable tests (each w/ reject fixture: empty/lone-pitch names no chord;
minor-v/subtonic-dim not dominant; consecutive same-chord slices coalesce), 18 total
across the decoration+interpret+harmony suite; lawcheck clean. Dated snapshot (E008).
Run: decorate.py -> interpret/build.py -> interpret/harmony_build.py.

REMAINING Tier 2: T3 NCT roles + local-key degree, T4 cadences + form, T5 theme +
vocabulary/distinctiveness, T6 classification, T7 certify.
