# R2.6 — N-voice checker rule content (SPEC)

Status: **SPEC — no build this session (2026-08-28).** This is the R2.6 deliverable of
`nvoice_readiness.md` ("Checker **rule content** … spec here, build with must-reject fixtures").
It states, falsifiably, the four checker-rule changes the N-voice texture needs, classifies each
**build-now / spec-only / operator-gated**, and records the must-reject/must-pass fixtures each
owes on build. **None is built this session** — the reasoning is in §5.

*(Status corrected 2026-12-07: (a) was built 2026-08-29 at R5.3 sub-stage 2 (`f312a75b0`, with the cs2
triple certifier): `checker/piece_checker_consonance.chord_context_consonant`, read by
`piece_checker_dissonance._check_pair_dissonance` with every other voice's sounding pitch, and the constants
`PIECE_FOURTH_SEMITONE_CLASS` and its third classes in `common/constants_piece.py`. (b), (c) and (d) remain
unbuilt: no `doubled_*`, adjacent-spacing or `hidden_perfect` kind exists.)*

Authority: `nvoice_readiness.md` R2.6 (this doc's home) and the R2 EXIT; `laws.md` D012 (severity
tiers), R014 (relaxation hierarchy, rank 6.5), R015 (dissonance treatment), E007 (falsifiable
checkers), E010 (error gates the audition); `nvoice_perceptual_target.md` §1/§2 (the make-or-break
core every stage answers to); `planner_authority_rejected.md` (the forbidden mechanisms).

The make-or-break constraint on this whole item: these are **checker** rules, so **strictness
direction is the whole game**. A rule that ADDS strictness can newly-flag the shipped, ear-approved
2-voice base (the R0.3 reference) and break E010; a rule that RELAXES can only un-flag. The operator
paused the checker-recalibration BUILD (2026-08-28) precisely because the ERROR bar was measured
stricter than Bach; nothing here re-adds strictness on the 2-voice base while that pause stands.

---

## 0 · The one machinery fact this rests on

The **simultaneous-pair applicator** is already N-voice: `piece_checker_applicator.for_simultaneous_pairs`
runs a rule once per *unordered voice pair* (`_all_voice_pairs`), and the crossing/unison and parallel
detectors route through it. **The rules are per-PAIR; none carries the full vertical sonority at an
offset.** So any rule that needs a *chord* (three notes stacked — sub-item (a)) cannot be a per-pair
rule; it needs the other voices sounding at `t`, read inside a rule that already holds `by_voice`
(the dissonance rule does — `piece_checker_dissonance._check_strong_beat_dissonance` runs its own
`by_voice` loop). Do **not** widen the `VerticalPair` contract to smuggle cross-pair context in.

---

## 1 · (a) Chord context for the fourth — RELAXATION · byte-inert on 2-voice · **build deferred to R5**

**The over-constraint.** `PIECE_CONSONANT_SEMITONE_CLASSES = {0,3,4,7,8,9}` (`constants_piece.py`)
omits class 5, so a perfect fourth is **unconditionally** dissonant — even when it is the upper
interval of a 6-3 sonority (a P4 over a lower third, a chord tone, not a non-chord clash). This
unconditional-fourth was measured to produce **part of the first 3-voice failure's hollowness**
(#0100/#0151): a technical over-constraint, not merely a false positive.

**The rule.** In `piece_checker_dissonance._check_strong_beat_dissonance`, thread `by_voice` into
`_check_pair_dissonance`; immediately before the `unprepared_dissonance` append, add a guard scoped
to `iv == 5` **only**: skip the fault when some **third** voice (id ∉ {va, vb}) sounds, at offset
`t`, a note a **major or minor third (3 or 4 semitones) below `min(na.pitch, nb.pitch)`** — i.e. the
fourth is the upper interval of a 6-3. Pure vertical geometry (the notes the other voices sound at
`t`); no harmonic grid needed. Constants (fourth = 5; third classes {3,4}) at module-private scope.

**Precise boundary.** The exemption keys on a **third below specifically**, not any consonance below:
a P4 over a **sixth** (a 6-4 second-inversion, the classic dissonant six-four) or over a fifth stays
flagged. So `_third_below(t) ⇒ skip`; `_sixth_below / _fifth_below ⇒ still fires`.

**Classification: BUILD-NOW-SAFE but BUILD DEFERRED.** It is a pure relaxation (can only un-flag),
fires only at N≥3 (a 2-voice texture has no third voice, so the guard never triggers), and is
provably **byte-inert on the shipped strict-2-voice base**. It is NOT built now for a way-of-working
reason: there is **no generator to exercise it**. The generator's own mod-7 `CONSONANT_INTERVAL_CLASSES`
(sg side) *also* bars the fourth unconditionally, so even at N≥3 no generated surface would contain a
6-3 fourth for the relaxed checker to pass — and no 3-voice generation path exists at all until R5.
Building the checker half alone lands an **un-exercised checker/generator asymmetry**. The right home
is **R5**, where the generator's fourth-handling is generalised in the same change, so the checker
relaxation and the generator's admission of the 6-3 fourth are reconciled and exercised together.

**Fixtures owed on build** (unit-level — the checker takes `Note` streams directly, so all three are
buildable without any genre):
- must-PASS: a 3-voice strong-beat vertical, P4 (C5 over G4) with a M3 below (E4 under G4) ⇒ **0**
  `unprepared_dissonance`.
- must-REJECT: a 3-voice strong-beat P4 with **no** third below (bare fourth against the bass, or a
  6-4 / fifth-below), unprepared ⇒ still fires `unprepared_dissonance`.
- byte-inertness: a 2-voice strong-beat unprepared P4 ⇒ still fires exactly as today.

---

## 2 · (b) Doubling rules — NEW STRICTNESS · **spec-only, deferred behind the recalibration**

**The gap.** No doubling fault kind exists. The classical rules: a **doubled leading tone** and
**doubled sensitive degrees** (a tonicised leading tone, a chordal seventh) are faults at an
authentic cadence.

**The rule (to build later).** New kinds `doubled_leading_tone` / `doubled_sensitive`, added to
`PIECE_FAULT_KINDS` **and** classified into the severity tiers (`constants_piece.py`) in the same
commit they are built (an unclassified kind trips `_assign_severities`; since W4, 2026-09-23, the
tier-partition assert in `constants_piece.py` also refuses it at import). Per D012 the natural
severity shape is **cadence-scoped** (error at authentic cadences, warning elsewhere). Two
independent voices sounding the leading tone an octave apart across a cadence ⇒ the fault.

**Classification: SPEC-ONLY.** A doubled leading tone is expressible in the *outer* (only) pair at
2 voices, so a naive rule ADDS strictness on the shipped base. It must be either **N≥3-scoped**
(byte-inert on the base, buildable once the recalibration un-pauses) or ruled warning-tier — an
operator + recalibration decision — and **calibrated against Bach first** (measure-first). Deferred.

**Fixtures owed on build:** must-REJECT — two voices on the leading tone (octave apart) at an
authentic cadence ⇒ `doubled_leading_tone`. must-PASS — a single leading tone resolving up by step,
and a doubled *non-sensitive* degree (doubled tonic) ⇒ clean.

---

## 3 · (c) Adjacent-pair spacing — **OPERATOR RE-RULING REQUIRED · do NOT reinstate**

*(Terminology guard, 2026-09-05: the episode SOLVER now measures its spacing cost, spacing ceiling
and crossing cost against the adjacent neighbour on each side (`episode_solver.md` §5.10a). That is a
generator cost's measurement scope. It is **not** this rule, it adds no checker verdict, and it does
not touch the operator's removal of the vertical-spacing gate.)*

**The history that makes this a decision, not a build.** There is **no** spacing check in the
checker: the operator **personally removed** the vertical-spacing gate on 2026-07-11 on 2-voice-ear
grounds (Bach's own WTC preludes exceed it — it flagged real music). `piece_checker_geometry.py`
records this; `PIECE_MAX_SPACING_SEMITONES` survives only as a **generator voicing guide**, "not a
checker verdict." The removed gate was an **outer-pair** ceiling.

**What the N-voice texture needs is different:** adjacent-*interior*-pair spacing is a real 3-voice
fault class (a middle voice stranded a tenth-plus from its neighbour — the T1b middle-voice spacing
faults). It is **not** the removed gate re-enabled: it is a **new** rule, scoped to the
**adjacent interior pair only** (never the outer pair — that stays ear-judged), and **N≥3-only** (so
byte-inert on the 2-voice base by construction).

**Classification: OPERATOR-GATED (decision point #6 in `nvoice_readiness.md`).** The readiness doc
mandates an operator **re-ruling**, not a silent reinstatement, because the operator removed the
spacing gate himself. Two things are owed before any build: (1) his yes to an adjacent-interior
spacing gate at all; (2) the **ceiling itself** — the removed outer-pair value (30 st) is not the
interior ceiling; the interior ceiling is a fresh corpus measurement (**R3.3/R3.5 per-pair seam
types**), so (c) may be blocked on mining as well as on the ruling.

**Fixtures owed on build:** must-REJECT — a 3-voice texture whose adjacent interior pair exceeds the
(mined) adjacent-spacing ceiling ⇒ `spacing` (adjacent-pair). must-PASS — a 2-voice piece whose
**outer** pair exceeds 30 st (the removed-gate case) ⇒ clean; a 3-voice piece with a wide **outer**
span but tight adjacent interior gaps ⇒ clean.

---

## 4 · (d) Hidden octaves/fifths in the outer pair — NEW STRICTNESS active at 2 voices · **spec-only**

**The gap.** Hidden/direct perfects (similar motion by leap into a perfect octave/fifth) are
**deliberately excluded** from the parallel detector (`piece_checker_parallels` fires only on
same-direction motion into a *repeated* perfect class). R014 rank **6.5** already ranks "hidden fifth
or octave" in the relaxation hierarchy, and D012 already prescribes hidden-motion rules as
**cadence-scoped** — so (d) has a normative home and a prescribed severity, but **no detector**.

**Classification: SPEC-ONLY, deferred behind the recalibration.** The outer pair at 2 voices **is**
the only pair, so a hidden-perfect rule is **active on the shipped base** and would newly-flag it.
Worse, a hidden perfect is **softer** (R014 rank 6.5) than the open parallels the operator **just
demoted to warnings** on corpus evidence (@4d762670, 2026-08-28) — building it as an error now would
re-add exactly the stricter-than-Bach bar the paused recalibration exists to remove. Spec it as
**cadence-scoped** (per D012), tie it explicitly to `checker_bach_calibration.md`, and defer the
build behind that campaign's un-pause **plus a Bach-rate measurement**.

**Fixtures owed on build:** must-REJECT — the outer pair moving in similar motion by leap into a
perfect octave/fifth at a cadence ⇒ `hidden_perfect` (error inside the cadence span). must-PASS —
contrary motion into a perfect ⇒ clean; a hidden perfect off a cadence ⇒ warning, not error (D012).

---

## 5 · Build plan and R2.6 EXIT

| Sub-item | Direction | Active arity | Gate on build |
|---|---|---|---|
| (a) chord-context fourth | relaxation (un-flags) | N≥3 only; byte-inert on 2-voice | **R5** — reconcile with the generator's fourth-handling; no exercise path before it (BUILT 2026-08-29, R5.3) |
| (b) doubling rules | new strictness | outer/only pair at 2v ⇒ scope N≥3 or warning | operator/recalibration ruling + Bach calibration |
| (c) adjacent-pair spacing | new strictness | N≥3 only (interior pair) | **operator re-ruling** (decision #6) + R3.3/R3.5 ceiling |
| (d) hidden perfects, outer pair | new strictness | active at 2 voices | recalibration un-pause + Bach-rate measurement |

**R2.6 EXIT** (`nvoice_readiness.md` R2 EXIT) is **not reachable this session**: three of the four
need an operator ruling or the paused recalibration, and (a)'s honest home is R5. What is landed now
is **this spec** — each rule stated falsifiably with its loci, classification, byte-inertness, and
owed fixtures — so each build session starts warm. The spacing re-ruling (decision #6) and the
recalibration un-pause remain the operator's.

**Same-commit doc-drift, deferred to each build (not now):** when a rule is built, add its kind to
`PIECE_FAULT_KINDS` + a severity tier; update `docs/Tier4_Specs/piece_checker.md` (which also
carries **pre-existing** drift a build session must fix while there — it still lists `spacing` as a
live kind, which is not R2; its listing of `parallel_perfect`/`voice_crossing`/`voice_unison` as
errors, stale after the 2026-08-28 recalibration, was corrected 2026-09-15 by #0396). `constants_piece.py`'s comment "The
fourth (5) is dissonant in two-voice texture" gets the N≥3 6-3 qualifier when (a) lands.

**Procedure followed once, 2026-09-23 (W4, `fingerprints_w4_octaves.md`).** W4's `beat_octaves` is
not one of (a)–(d): it is an octave/unison on two consecutive beats with a voice moving, judged per
voice pair through `_all_voice_pairs`, so it is N-voice by construction. It was built by this
procedure: the kind entered
`PIECE_FAULT_KINDS` and the warning tier in the same commit (a warning by operator ruling
2026-09-18, so it adds no ERROR strictness to the 2-voice base), and `piece_checker.md`'s
pre-existing drift was fixed while there — the stale `spacing` kind, the six-kind vocabulary and
the `PieceSpan` fields. The same session made the tier list a partition of `PIECE_FAULT_KINDS`,
asserted at import, so the next build here cannot leave a kind untiered.

**Procedure followed a second time, 2026-09-25 (`metric_parallels.md`, C1).** The kind
`metric_parallels` (similar perfects or contrary octaves on consecutive beats or subdivisions, both
pitch classes moved, minus what `parallel_perfect` and `beat_octaves` report) is not one of (a)–(d)
either, and is N-voice by construction the same way (`_all_voice_pairs`). It entered
`PIECE_FAULT_KINDS` and the warning tier in one commit (a warning under the 2026-09-18 precedent,
delegated ruling 2026-09-25, so it adds no ERROR strictness), the partition assert enforcing it, and
`piece_checker.md` was brought to it in the same commit.
