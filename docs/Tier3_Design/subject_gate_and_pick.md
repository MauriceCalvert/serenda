# Subject Gate-and-Pick — design + knob diet

> **Historical record (bannered 2026-12-07).** This is the design record of the kopfmotiv
> subject generator's gate-and-pick head selection. That generator was deleted @`128812bf`
> (2026-08-19, `subject_generator_retirement.md`), and with it `_select_rhythm_pool`,
> `KOPFMOTIV_MIN_POOL` and every knob of §6 but one: `subject_long_note_fraction_max`
> (`data/rules/sg_tunables.yaml`), which the corpus subject extractor reads
> (`corpus.tools.subject_extract.reject`). Subjects are now composed and certified by the DCP
> pipeline; the live authority is `counterpoint_solver_legal_set.md`, and the committed library
> is described in `data/counterpoint/subjects/_readme.md`. The status below is as of 2026-08-16.

Status (2026-08-16): HEAD SIDE IMPLEMENTED 2026-08-16 (worktree `s/subject-gate-pick`); continuation gate-and-pick
+ the full knob diet DEFERRED; the tail-minim/CS strand SUPERSEDED (see § *Implementation status*).
Supersedes the argmax core of `docs/Tier4_Specs/subject_scorer.md`. Was load-bearing across every
imitative genre until the generator's deletion.

## Implementation status (2026-08-16)

**Landed and gate-passing** (varied subjects, all seeds compose; affected tests + `validate.py`
clean): the head selection moved from argmax to gate-and-pick. `_select_rhythm_pool` now dedupes the
admissible candidates, ranks by pair-viability (`n_clean_inversion_keys`, then `n_clean_stretto`),
caps at `KOPFMOTIV_MIN_POOL`, and shuffles -- operator ruling "choose 20 selecting for feasible, then
try" (a blind uniform-20 misses feasible heads for hard seeds; the full set is too slow). The
gesture/archetype positional STEERS are retired (the +0.5 gesture steer was a prime clustering
cause). Head RHYTHM gate (`_long_note_fraction ≤ SUBJECT_LONG_NOTE_FRACTION_MAX = 0.6`) added in
`_evaluate_candidate`. invention → `stretto: optional`; invention reverted to `form: imitative`.
Corpus-mined `running` head templates replace the hand-authored ones (correct per mined-grammar,
though currently INERT -- head GESTURES win the feasibility-ranked selection).

**Deferred:** the CONTINUATION gate-and-pick (fork B) and the full knob diet (deleting the melodic
score, genre-profile weights, the retired steer knobs, the 7 continuation weights). Selection no
longer reads the melodic score, so those are inert-but-present; deleting them is code hygiene for a
later pass.

**SUPERSEDED -- the tail-minim / CS strand.** "Every subject has a minim" was PROVEN to be a
COUNTERPOINT problem, not a rhythm one: every route to a minim-free running tail (fort filter;
removing 1/2 from the vocabulary; capping the fort partition) makes ~3/4 seeds fail, because the CS
solver relies on held notes to counterpoint a running subject in two voices. The fix is NOT to
rework that solver here -- it is to draw the invention's subject+CS from the **DCP solver** (another
session, `serenda-wt/dcp-frame`), which already generates hundreds of validated, triple-invertible,
strettable subject+CS pairs with clean counterpoint. gate-and-pick then draws one by seed. That
integration is its own work; this doc's continuation strand is retired in its favour.

## 1. Problem

The subject generator ranks candidates by a deterministic weighted score and returns the
**argmax** (`rank_candidates` → top, or first-seating). The seed only shuffles near-top ties.
A deterministic optimum per brief means one favourite: device_schedule produced "one arch tiled
96×"; the reverted imitative route produces a **triadic head in 4 of 5 seeds**. The pool is not
small (~20 head gestures pass the 4/4 filter; the enumerator is combinatorial) — the *selection*
is the fault. Operator ruling: **gate the good subjects, pick by seed; the deterministic
objective must go.**

## 2. Principle

Replace **score → argmax → top** with **GATE (admissible set) → seed-pick**. Scoring survives
only as *admissibility predicates*, never as a ranking. This holds for BOTH stages: the head
(kopfmotiv pool) AND the continuation (CP-SAT tail) — operator chose fork B.

## 3. The gate (admissibility predicate)

A candidate is ADMISSIBLE iff it passes every gate. All gates are pass/fail; numeric ones carry
one corpus-grounded bound.

**Kept (already hard gates):** opening degree; max-leap ceiling; no repeated consecutive degree;
tonic count ≤ `km_tonic_max_count`; ≥ `km_min_characteristic_leaps` realised leaps (≥ a 4th);
e/f/g — strong-beat chord membership, inversion consonance, stretto compatibility, answer
derivation.

**Restored from the soft score (were gates, softened by the 2026-07 knob-diet):**
- SPAN within the span window (`kopfmotiv_span_inv`/`_fugue`).
- CLOSING: the subject ends on a I/V chord tone.

**New (corpus-grounded, or reusing an already-computed signal):**
- RHYTHM — `long_note_fraction ≤ subject_long_note_fraction_max (= 0.6)`. Fraction of notes ≥ a
  quarter. Corpus p90 over 43,793 mined subjects (`tTheme` role=subject). Rejects
  minim/quarter-DOMINATED (plodding) subjects; admits one sustained opening before a run (a
  single minim head keeps the fraction ≤ 0.6). **Binds gesture seeds too** — they currently carry
  their own rhythm and ignore the running archetype, which is the minim leak.
- STRETTO — only when `brief.stretto == required` (`expected` merged into it, 2026-09-28): `count_clean_stretto_offsets ≥ 1`.
- SEQUENCEABLE — `n_transposable_levels ≥ 1` (already computed).
- Harmonic clarity of the leap: expected to be already enforced by the e/f/g strong-beat
  chord-membership gate. VERIFY before adding anything; add a gate only if it does not bite.

**Dropped (marginal, or clustering axes):** interval-variety, contour-changes, contour-alignment,
span-bonus/excess soft costs, ascending bias, "directional arc" as a standalone.

## 4. Selection

Among all admissible candidates, **`rng.choice` uniformly** (design default — uniformity IS the
variety goal). If the admissible set is empty the gate is too tight: **assert naming the gate that
emptied it** (never a silent fallback — "fallback is a sin"). Light score-weighting may be added
later only if the ear asks; default uniform.

## 5. Continuation (CP-SAT tail) — gate-and-pick (fork B)

The tail solve stops being an optimiser. Enumerate feasible continuations, gate each with the same
predicate (rhythm long-note, span, leap, closing), seed-pick among the feasible-admissible. Delete
the 7 continuation weights. The CP-SAT stays only as a *feasibility* generator (hard counterpoint
constraints), not an objective.

## 6. Knob diet

**DELETE (no ranking to weight):** the 10 genre-profile weights + tie-break order; the 7-component
melodic score; `gesture_pool_bias`; `KM_ARCHETYPE_STEER_WEIGHT`; `line_span_soft_target`;
`line_span_excess_penalty`; and the 7 continuation weights (`figure_weight`, `ascending_bonus`,
`span_bonus`, `leap_bonus`, `span_excess_penalty`, `span_soft_limit`, `stepwise_weight`).

**ADD:** `subject_long_note_fraction_max = 0.6` — the only new number.

**KEEP (gates / structural):** span window; `km_tonic_max_count`; `tonic_max_recurrence`;
`km_min_characteristic_leaps`; `km_leap_floor_diatonic`; `KM_MIN_NOTES`;
`phase3_subject_cap`; `line_span_safety_ceiling` *(deleted 2026-09-17 with the other two `line_span_*` keys: a
countersubject's span is the span law, drawn from and capped by Bach's measured spans --
`counterpoint_solver_legal_set.md` §20)*; `cs_max_descent_diatonic`;
CS suspension/contrary bonuses (`cs_weights.yaml`, out of scope here).

Net: ~34 numbers → ~12, one new; archetype pin becomes an admit-only-that-family gate (boolean).

*(2026-09-17: an audit of `data/rules/sg_tunables.yaml` found every KEEP knob above, and the seven continuation
weights, read by nothing -- the engine they gated was deleted @`128812bf`, 2026-08-19 -- and deleted them with their
`sg_constants` exports and `relaxation.assert_knob_invariants`. `subject_long_note_fraction_max`, the ADD, is the one
key left; the corpus subject extractor reads it.)*

## 7. Falsifiable checks (each ships a must-reject fixture — E007)

- `check_rhythm_gate_rejects_minim_dominated` — >60% quarter+ rejected; sustained-opening-then-run
  (one minim head, running tail, ≤60%) admitted.
- `check_stretto_gate_only_when_wanted` — a stretto-incapable subject is rejected under
  `stretto=required`, admitted under `stretto=optional`.
- `check_sequenceable_gate_rejects_untransposable` — `n_transposable_levels == 0` rejected.
- `check_pick_varies_by_seed` — the anti-clustering falsifier: two seeds over one brief return
  DIFFERENT admissible subjects.
- `check_empty_admissible_set_asserts` — an over-tight gate asserts naming the gate, never a
  silent fallback.

## 8. Corpus grounding (canonical.db `tTheme`, whole-DB, run 2026-08-04)

- `subject_long_note_fraction_max = 0.6` = p90 of the quarter+ fraction over 43,793 subject themes
  (p50 = 0.0 — half of real subjects are pure sub-quarter running).
- Note-value mix: 46% sixteenth, 31% eighth, 8.7% quarter, **2.1% minim**.
- Minim-as-opening: 8% of subjects (12% fugue-family) carry a minim, always positional.
- Stretto gate justified: **77%** of fugue-family movements (152/198) use stretto.

## 9. Implementation order

1. Rhythm long-note gate; wire the gesture seeds through it (kill the minim/archetype-ignore leak).
2. Restore CLOSING + SPAN as gates; add SEQUENCEABLE + STRETTO gates; verify the leap-clarity gate
   is already covered by e/f/g.
3. Replace `rank_candidates` / `_select_rhythm_pool` argmax with gate-then-`rng.choice`.
4. Delete the weight knobs, genre profiles, melodic score.
5. Continuation: gate-and-pick; delete the 7 continuation weights.
6. `invention.yaml` → `stretto: optional`.
7. Falsifiers + corpus-grounded constant. Compose across seeds → Bob→Chaz → audition.
