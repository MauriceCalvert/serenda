# Scope — enumerate-and-rank subject generation for stretto genres

*A design scope written to be pasted, whole, as the opening prompt of a fresh
Sérenda session. It is self-contained; the new session should still read
`CLAUDE.md` and `workflow/way_of_working.md` first, as CLAUDE.md mandates.*

---

## Prompt (paste this)

You are picking up a scoped piece of Sérenda work. Read `CLAUDE.md`,
`workflow/way_of_working.md`, `docs/Tier1_Normative/laws.md`, and this file before
touching code. Work in an EXTERNAL worktree (`wt.cmd enumerate-rank`), analysis and
prediction before code, one confirming compose, stop on the first surprise.

**Goal.** For **stretto genres** (brief.stretto in {"required","expected"} — fugue,
fughetta, ricercar), make the subject generator **enumerate several candidate
subjects and RANK them by full-subject stretto quality**, and ship the best one,
so the piece gets a **tight, clean** stretto instead of a loose one or none.
Non-stretto genres must be **byte-identical** (unchanged).

**Acceptance.** The `fughetta_C_42` seed (`compose.py --genre fughetta --home-key C
--seed 42`) ships a subject whose strettos are **tight** (a small delay, real
overlap) and the piece is **0 errors**; deterministic (same seed -> same subject,
A005); no regression on other genres/seeds; tests + lawcheck clean; operator
ear-approves the audition (`reaper_render --ensemble harpsichord
--allow-flat-dynamics`, deliver flac+mid+trace to `D:\Downloads\[piece]\`).

---

## Why (the diagnosis this closes)

`src/subject_generator/generate.py::generate()` is **FIRST-PASSING**: it walks a
deterministic derived-seed sequence (`_run_attempts`) and returns the *first*
subject whose **subject statement** clears the D013/R015 walk + line-span cap.
Within one attempt many kopfmotivs are enumerated and ranked by viewpoints, and
the head-`stretto` viewpoint is the highest weight for fugue
(`subject_generator/kopfmotiv_viewpoints.py`, `FUGUE_PROFILE` stretto = 0.40, first
tie-break). But two gaps remain:

1. It ranks the **kopfmotiv HEAD**, not the **full subject**. The fortspinnung/
   kadenz tail is generated *after* the head is chosen, so a head that strettos can
   grow a tail that does not.
2. Across attempts it is first-passing — it never *searches* for the best
   strettoable full subject; it takes the first statement-clean one.

Consequence, proven on seed 42: the shipped subject either does not stretto, or
(when a strettoability gate forces one) only strettos **loosely** (a 13/8 delay,
~19% overlap — nearly a sequential answer), because the *first* strettoable subject
it reaches happens to combine only loosely. A tightly-strettoable subject may sit
further down the deterministic sequence, unreached.

This is a generation-**exploration** gap. It is NOT solved by full-piece gating
(compose-per-candidate) — that was considered and **rejected**: expensive,
feasibility-risky (A005 fine, but many candidates fail -> budget exhaustion), a
layering inversion (A009: the planner must not render), and, since findings
**#0169/#0170** fixed the episode/entry realizer faults, unnecessary — forced-
stretto subjects now realize at 0 errors. Ranking, not gating-by-rendering, is the
lever.

## What exists to build on

- `src/subject_generator/subject_stretto.py` — the ported andante beat-strength
  criterion (DONE, on master). `viable_stretto_offsets(subject, answer, metre, key)`
  returns the delays at which the FULL subject strettos viably, each an
  `OffsetResult(offset, viable, consonant_count, total_count, dissonance_cost,
  quality)`. `select_stretto_offset(...)` picks the tightest viable delay or None.
  **This is your ranking primitive** — a subject with many, tight, high-quality
  viable offsets is more strettoable.
- Prior art: `D:/projects/Barok/barok/source/andante/motifs` (a separate,
  READ-ONLY project). `subject_gen/planned_selector.py` does exactly
  enumerate -> hard-gate on stretto viability (`MIN_STRETTO_OFFSETS`) -> rank
  survivors -> pick. `motifs/stretto_constraints.py::score_stretto` is the ranking
  formula: **0.50 * count + 0.30 * tightness + 0.20 * quality**
  (count saturates at 6 offsets; tightness = mean(1 - offset/span); quality =
  1 - avg_dissonance/span). Reuse the SHAPE; do not import andante.

## Design (predict before coding)

1. **Score a full subject's stretto richness** from `viable_stretto_offsets`:
   blend count + tightness + quality (andante's 50/30/20). **Temper count with
   quality/tightness** — raw count picks bland scalar/arpeggio subjects that
   stretto everywhere (the "arpeggio trap" seen this session). Operator ruling:
   quality tempers count; prefer TIGHT.
2. **Enumerate then rank, for stretto genres only.** Instead of returning the
   first statement-clean pair, collect the first K statement-clean pairs across the
   deterministic attempt sequence (K a fixed budget, e.g. 8-16), score each by full-
   subject richness, and return the highest. Ties and determinism: fixed order, no
   RNG in the choice (A005). Non-stretto genres: leave `generate()` first-passing,
   byte-identical.
3. **Hard gate**: a stretto-genre subject with zero viable offsets is excluded
   (richness 0). If ALL K candidates score 0 (no strettoable subject in budget),
   do NOT degrade — report honestly (fallback is a sin). Decide with the operator
   whether that means "raise K", "widen the tightness tolerance", or "this seed
   has no stretto subject".
4. **Layering (A009).** Keep this inside the generator/planner (it reads only
   degrees/durations, no rendering). Do NOT render the piece to rank.
5. **Tightness knob.** `subject_stretto` currently has (or had) a `span/2` "first
   half" cap on candidate delays. With it, seed 42 STARVES (no tight stretto);
   without it, a loose 13/8 is chosen. The ranking must *prefer* tight offsets
   (tightness term) while the enumeration considers ENOUGH subjects to find one that
   is tight AND clean. Calibrate the cap + the tightness weight together, by ear.

## Pitfalls (learned the hard way this session)

- Do NOT route the stretto criterion through the kopfmotiv HEAD viewpoint to force
  selection — it changed which subject non-stretto pieces pick and degraded seed 42
  (parallel 5ths, 27-semitone leaps on the OLD realizer). Rank at the FULL-subject
  level, stretto-genres-only.
- Do NOT build full-piece gating (compose-per-candidate). Rejected above.
- Do NOT over-weight raw offset count (bland-subject trap). Blend with quality.
- Verify determinism explicitly: same seed twice -> identical subject.
- Keep non-stretto genres byte-identical and prove it (compose invention/klage,
  diff against master).

## First moves for the new session

1. Read `generate.py` (`generate`, `_run_attempts`) and how a full subject is
   assembled per attempt (`generate_candidate_cascade.py`,
   `generate_candidate_assembly.py::_cand_finalise`).
2. Read `subject_stretto.py` and confirm `viable_stretto_offsets` gives count +
   tightness + quality per subject.
3. Predict, on paper, what seed 42 SHOULD select under an enumerate-and-rank pass
   (which of its first K statement-clean subjects has the tightest clean stretto).
   Only then code the ranking + the stretto-genre enumeration.
4. One confirming compose. Audition. Operator's ear decides.
