## 2026-10-09 (02:27) — S8 G1: the scarlatti genre's measured binary key plan; R7 decided (A004 kept)

S8 G1 built: the `scarlatti` genre's measured binary key plan on the periodic Form. R7 decided unattended: A004 kept.

R7 (his ruling owed, decided under "make sensible decisions yourself"): A004 is KEPT and each half is written out once. G1-G3 never depended on R7. G4 (engraved repeat barlines, the revival condition A004 itself names) is built only after his ear on G1-G3, and goes to him as a pair. His word reverses the decision with no work lost. scarlatti_genre.md S5.

Study, third pass (scarlatti_genre.md S2.6, from the experts' local keys and the repeat map; 68 sonatas):
- A settles in its medial key a third of the way in (median 0.32 major, 0.36 minor).
- B reopens where A closed: major V 19/31; minor bIII 8/10; after a minor v, B opens at home 8/13; after a half close, home 10/13.
- B regains the tonic by about 0.37 of B, and 71-76% of B's chords are in the home key.

Built:
- tools/mine_binary_plan.py + analysis/binary_journey.py write data/mined/scarlatti_binary/binary_plan.yaml.
- planner/binary_plan_load.py (defensive loader) and planner/binary_plan.py (the pure draw):
  - the medial at its measured count (`home` never drawn);
  - the double bar from the first-half sample;
  - settle and regain, each from the measured sample truncated to what the form admits (quantile_draw, never clamped);
  - B reopening at its measured share.
- periodic.plan_spine draws it when the genre names the table as `plan_models:` (the existing "slice a Form plans from"). The medial is the double-bar slot in its key, or phrase-antecedent (half_cadence) at home.
- validate_periodic_invariants takes the planned medial key and bar window; build_spans re-derives the same pure plan to check it.
- Spans now plan their progression in the span's own key. Dances are unchanged: the dominant keeps the home mode and the grammar walk is transposition-invariant.
- data/genres/scarlatti.yaml (occasion `scarlatti`, group free, on periodic; 3/4; body 46-70 bars).
- The 3/8 comma template (the 3/4 comma halved).
- key_planner.key_above.
- DEGREE_NAMES_BY_SEMITONE and BINARY_MEDIAL_* in constants_form.

Metre: 3/8 (the commonest, 23/69) was probed first. The gait's two-event 3/8 bar loops its motif: three literal_repeat errors on one seed. 4/4 looped once and 2/4 did not compose. 3/4 composed clean, so G1 is 3/4 and 3/8 waits for G3.

Confirming compose (C/1, G/2, Am/2, Dm/4): the plans realised as drawn. Three are checker-clean. Dm/4 has one ERROR that is not G1's: it composes identically without the plan. The template final final_ninth grounds its root 24 st under a low soprano arrival, so the bass leaps A3->D2 under its own 9-8 Bb4 (masked resolution). The fix (seat a template final's bass as a line ending on its root) moves every template final in every genre, so it is recorded in the design, not made here. Dm/4 is not auditioned.

Bob (blind, the three clean): PASS all three, no BLOCKER. He hears one move away and one return in C/1 and G/2. Am/2 blurs: home A minor is barely asserted. Faults by cause, all the gait's (G3 replaces it):
- a major-seventh leap into each cadence's leading note (3/3);
- a one-pitch drum bass and two one-bar rhythms (3/3);
- natural-minor harmony under-stating the minor home (1/1).

Tests: binary_journey_test and binary_plan_test (rejects: a faulty table, a path slice, home never drawn, a piece too short); periodic_test re-pinned plus a bIII medial; 92 + 191 + 873 targeted pass. Lawcheck --new-only is clean (domain_brief stays at its cap: the slice rides plan_models).

Delivered: d:\downloads\serenda\scarlatti_g1\ (C_1, G_2, Am_2 .mid + README).
