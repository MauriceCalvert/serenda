## 2026-07-17 (19:19) — Imitative development architecture — dense entries + devices + continuous flow

Rebuilt the imitative model's development, grounded in the Bach 2-part inventions
(BWV 775/780, via analysis/worksets/bach_invention.yaml: ~1 entry per 3 bars,
~30% inverted). Committed on s/imitative-octave @403b7b9 (NOT merged to master —
ear-gated).

WHY: the model spun in place — 3 subject entries in 32 bars over 7-bar
static-tonic episodes. The confirming compose proved no episode-fill fix could
stand alone: forcing the fill to cover a 7-bar static gap turned the old
grid-stretch (static-ornament noodling) into a 7x literal_repeat. Root: the
development architecture was missing (entries hung off interior cadences, which
continuous_flow removes -> zero dev entries).

WHAT:
- Entry-density grid (entry_planner_sections._append_development_entries): subject
  re-enters every ~(entry_bars+MIN_EPISODE_BARS) bars across the development,
  keyed by the journey — it travels the tour keys. Replaces the per-cadence rule.
- Device arc (entry_planner_lines.treatment_for): prime / INVERSION (rotating ~1/3)
  / STRETTO at the climax; aug/dim reserved for the fugue.
- Continuous flow: dialogue idiom -> CONTINUOUS_FLOW_IDIOMS (one final PAC).
- Episode fill (episode_planner_build._fill_schedule): whole statements tile the
  gap; a DIRECTED free tail (#0024) takes any remainder — never a static pad,
  never a sliver rep < the 2-knot floor. transposition 0 for same-key kills the +1
  drift. Loud illegal-stretch assert (render_repetition) names the planner.
- MIN_EPISODE_BARS (=2) shared by the grid + the journey-split min-guard.

BOB (fughetta C/42): the subject is everywhere now — stated, answered, re-entered
at b5/b9, inverted at b13, in G at b17, Am at b21; the harmony genuinely travels;
a stretto cluster (b21-27) tightens into the close; the bass is alive throughout.
Blemishes: the answer still enters high and crossed at b3; one cross-relation off
the inversion at b14; a weak-beat dissonance at b16. A real invention, not a spin.

CHAZ: 9 entries (was 3), 6 two-bar episodes, 1 cadence, 0 hard faults (3 warnings).
Robust across the imitative genres: fughetta/fantaisie_canon clean; ricercar no
longer crashes (the free-tail fix) and carries no physical_leap. 169 targeted tests
+ lawcheck + validate.py green. Ricercar keeps 1-2 unwarranted_chromatic (the
split-guard's cross-key tradeoff) — not gated, likely pre-existing; worth a look.

Deliverable: audition at d:\downloads\fughetta_C_42\ (flac + mechanical mid + trace
+ note). Awaiting the operator's ear before the master ff.
