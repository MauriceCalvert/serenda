# v1.6 plan — from fault-clean to musical

Status: DRAFT, opened 2026-06-19. Supersedes v1.5 (subjects that sing +
the fifth-listening fixes), which is complete: every v1.5 operator
decision is ruled and implemented, and the episode-realisation defect
cluster it exposed is drained.

## Where v1.6 starts

The realisation defect queue is **drained**. 61 findings filed, 59
closed, 2 open — and both open ones are LOW severity:

- **#0058** — a parallel octave across a rest at the last-rep → free-tail
  seam (one swept seed). The one genuine open defect.
- **#0061** — every episode's sequential transposition is the same
  ascending step (+1), so the sequences sound predictable across a piece.
  Explicitly post-v1 calibration, the concrete instance behind the one
  weakness an external ABRSM-style assessment flagged in an otherwise
  Distinction-graded invention.

The v1.5 cycle did more than drain a list. It **inverted the episode
architecture**: the two blind per-voice solves were replaced by a single
joint pair solve over the merged attack grid (#0057), the skeleton's
interior/last knots were made soft so the one solve yields the minimal
legal step instead of pinning a defect (#0054), and *every* downstream
realised-parallel repair pass was deleted — no "left to the checker"
trace survives. On top of that: entry clangs gone (double counterpoint,
#0056), minor cadences sound their leading tone (#0045), the stretto
subject-vs-subject clang is prevented at the entry planner's realised
grid (#0050), the free tail breathes (#0042), register frames and crossed
openings are correct (#0059/#0060), determinism is machine-stable (#0020),
and the humanisation engine is ported, validated as deterministic, and
wired as the default renderer with a genre-owned intensity knob and a live
lab slider.

So the surface is **fault-clean on the target corpus** (Full /
`briefs/full.yaml`, seeds 13/42/3331), and the last Bob→Chaz checkpoints
read the dominant high-confidence faults as resolved. The character of the
work therefore changes. v1.0–v1.5 were driven by *what the checker flags*.
The checker now flags little of consequence. v1.6 is driven by **what the
ear flags** — variety, calibration, and the architectural debts that were
deferred precisely until the queue drained. The ordering principle for the
whole cycle is listening, not the queue.

## The gate that fires first

**M0 — the sixth listening (ratify the drain).** v1.5's entire acceptance
hinged on a sixth listening that never fired: the subjects-tab gesture
audition (S1 ruled `gesture_pool_bias = 0.5`, S2/S3 gated on it surviving
the ear) plus a full-piece batch. Since that ruling, the entry / episode /
cadence surface changed substantially. So v1.6 opens by cutting a fresh
batch of Full/{13,42,3331} (and re-auditioning the previously listened
inventions, e.g. `output/lab/run-0037` `invention_G_3331`), writing the
Bob→Chaz checkpoint, and putting it under the operator's ears.

This gate does two things and nothing proceeds until it fires: (a) it
confirms the drain held *perceptually*, not just dispositionally — the
queue-drain acceptance bar is "Bob high-confidence clean on
Full/{13,42,3331}", which is an ear verdict; (b) the operator's notes
**re-rank Phase B below**. The phases that follow are a menu ordered by my
best current guess; the sixth listening is what turns that guess into the
real order.

*What this requires that "just listen again" does not address:* the
auditions must be the humanised default render (that is what ships), at the
genre intensity, and the comparison must be against a named prior artifact
so "better/worse" is anchored, not remembered.

## Phase A — pay the clean architectural debts (no behaviour change)

These were blocked on the drain by explicit ruling and are now unblocked.
Each is bit-identical on the regression corpus; none needs an audition.

**Both delivered 2026-06-20**, bit-for-bit identical on Full/{13,42,3331}
(.note, .trace, .mid all diff clean vs the f6e22c6 baseline). A1 as ruled;
A2 to the operator-ruled **narrow** scope (see below). Phase A is closed.

**A1 — the Strasheela context applicator** (design ruled and delivered in
`docs/Tier3_Design/strasheela.md`, deferred "until the findings queue is
drained" — that condition is now met). Collapse the checker's three
copy-pasted vertical walks (`_check_voice_crossing`, `_check_spacing`,
`_check_parallel_perfects`) into one `for_simultaneous_pairs(by_voice,
rule)` applicator: the context selection (which voice pairs, which common
offsets, what is sounding there, higher-voice-canonical-first de-dup) lives
in exactly one place; each rule shrinks to its differing body. An A007/D013
consolidation, checker-only, no solver change. Acceptance bar: bit-for-bit
identical checker output on Full/{13,42,3331}. Ships with the falsifiable
fixture the design names — a parallel fifth sustaining across an offset
where only one voice attacks, which fails the moment the applicator reverts
to attack-only sampling. **Take nothing else from Strasheela** — not the
score-object tree, not the distribution kit, and emphatically not the
dataflow-scoped simultaneity Anders himself flagged as not working for
CSPs (§3 of the design note: CP-SAT has no analogue, which is exactly why
D013 lives as a realised-surface authority, not an in-model constraint).

**A2 — humanisation declarative-rules pass (A001).** The timing / dynamics
/ articulation models still accumulate offsets through per-note `if`
chains. They are local formulas, not transform dispatch, but a rules-as-data
rewrite brings them in line with A001/A003. Determinism (A005) is the
invariant: the rewrite must stay a pure function of the note set, byte-
identical render. *What this requires that a mechanical rewrite does not
address:* the models are calibrated by feel; a rules-as-data form must keep
every coefficient addressable by the same single intensity dial, or it
trades A001 cleanliness for a worse tuning surface.

*Operator ruling (2026-06-20): narrow extraction.* On inspection the
literal "rewrite every model" realises exactly that worse-tuning-surface
harm — the articulation gate chain is non-commutative (`min`/`*`/`max`,
order load-bearing) and rubato / envelope / motor / contour / metric are
continuous scalar formulas, not the flag-dispatch A001 governs. So only
the genuinely additive boolean-flag contributions were lifted into one
shared declarative applicator (`sum_flag_contributions` over a
`FlagContribution` tuple, in `humanisation/analysis.py`): the four agogic
flags, the two voice-balance flags, and the two flag arms of harmonic
tension. The continuous/non-commutative formulas stay as calibrated local
formulas. Coefficients remain typed profile fields / constants, addressed
by the same single intensity dial (applied once, downstream). Delivered
byte-identical.

## Phase B — variety and calibration (ear-ordered, freeze-protocol)

The musical lifts. Every one is a ruling-3 freeze amendment: it lands
**wire-but-zeroed**, is auditioned in the lab before any default moves, and
closes only on an operator ear verdict — soft terms do not close a finding.
The M0 notes set the order; the list below is the default.

**B1 — #0061 episode transposition variety.** The backbone the ear hears
as predictable. Compute the sequential interval from the budget and the arc
(D005), not as the constant `+1` a same-key episode collapses to today:
alternate ascending/descending step across successive same-key episodes, or
use the descending-fifth sequence where the gap is long enough, keyed off
`gap_idx`/arc as data (A003). *What the goal requires that "just alternate
±1" does not:* a same-key episode is prolongational — the sequence must
depart and return inside one key frame and inside the instrument, so the
interval is bounded by `EPISODE_DRIFT_CAP_DIATONIC` and must land the final
statement near its anchor; a larger or descending interval changes the
drift arithmetic and must be sized against gap length, not picked blindly.
Companion (the lesser contributor): break the
`follower_transform_schedule = transform_schedule` placeholder so the two
voices can argue via contrasting treatment, not just contrasting figures.

**B2 — figuration attribute consumption (the v1.5 calibration tier).** The
loaded-but-unused treatise attributes, in value order: `harmonic_tension`
(figure matched to slot tension), `requires_compensation` /
`compensation_direction` (a leapy figure obliges the next gap to recover by
step — R014 tier 8 at figure level), and Andante's "controlled
misbehaviour" (a *planner-seeded*, low-probability filter relaxation so
surfaces do not read textbook). This is the "style is the distribution of
figures, not their legality" lesson applied to the figure attributes the
engine already loads but ignores. *Requirement the obvious approach misses:*
controlled misbehaviour must be A005-legal — the relaxation seed is drawn in
the planner and replayed deterministically in the executor, never an RNG
call in realisation.

**B3 — subject gestures S2/S3** (tail cells, then kadenz formulas), the
staged continuation of v1.5 Phase S. **Gated on M0:** proceed only if the
sixth listening endorses the S1 head-gesture verdict (`gesture_pool_bias
0.5`) as an improvement worth extending. Same wire-but-zeroed, subjects-tab
audition protocol; #0021 was the stated prerequisite and is resolved. If
M0 says the subjects are still bland, the lesson is upstream of gestures and
B3 is re-scoped, not executed.

## Phase C — the last defect + validation rigour

**C1 — #0058 last-rep → free-tail seam veto.** The one open real defect.
Add a seam veto for the last-rep → free-tail boundary (today it runs with
`boundary=None`): the last rep's final common-sounding vertical (rest-aware)
must not complete a D013 parallel into the free tail's opening seed,
mirroring the cross-rep `PairBoundary` and the start-seam contract. Because
the tail seed is the continuity pin, the resolvable side is the last rep's
soft last knot and/or a deterministic tail-seed re-pitch — prevention at
source (D008), A005. The merged-grid rest-aware pass was tried and reverted
as corpus-inert; do not re-add it without a fixture it actually rejects.

**C2 — humanisation validation corpus.** Turn the hand-tuned profiles into
validated calibration: compare humanised output against the transcribed Bach
performances under `docs/Tier6_Reference/andante/viterbi/bachsamples/`, per
the design's Validation Strategy. Until then the intensity defaults are
hand-tuning, not measurement.

**C3 — humanisation stochastic (live RNG).** Reinstate the dropped
stochastic-drift / touch-variation models as a true render-time RNG draw.
*Whether* to add them is still gated on C2 (do it only if the deterministic
layer reads as mechanically regular against the Bach samples); what changes
here is the *mechanism*. Each render draws a fresh seed, so a second render
of the same piece differs — exactly as a human performance would; log the
seed so any take can be replayed, and allow pinning a seed on demand
(default = fresh). Tests assert distributional properties or pin a seed,
never exact onsets.

*Operator ruling (2026-06-22): A005 bounds the engraved music, not the
performance.* A005 (RNG in planner, determinism in executor) governs
everything up to and including the engraved music — composition, the
`.note` file, the score must be byte-reproducible. Performance is OOS;
humanisation is the one sanctioned exception to that OOS rule, and because
it sits past the engraving boundary A005 does not reach it. Humanisation
may therefore use a true RNG, and non-reproducible renders are correct by
design. This supersedes the earlier "planner-seeded replay is the only
A005-legal path" framing — in this item and in `docs/Tier5_Guides/
humanisation.md` (§2.5, §3.5, §5.1). The engraving layer stays deterministic
because the engine already shapes only the rendered `.mid`, leaving the
`.note` / checker / scorer mechanical.

## Phase D — the Andante lifts (large, conditional)

Only if Phase B calibration shows the *figure vocabulary itself* is the
limiting factor on musicality:

- Add Andante's full 28K diminution table to the episode solver.
- Audit Andante's 30+ Viterbi cost terms
  (`docs/Tier4_Specs/viterbi_specs.md`) against the episode solver's
  implemented set; port the terms that earn their place. (Follows the
  2026-06-10 episode-canon ruling, option A.)

These are a deliberate horizon, not a commitment — they are the answer to
"the figures are too few/too plain", which is a verdict only the ear can
return, and only after B2 has wrung the existing vocabulary.

## Operator decisions (v1.6)

- **OD-1 — does the sixth listening (M0) ratify the drain?** The gate for
  the whole cycle. If yes, Phase B proceeds in the M0-ranked order; if no,
  the flagged faults become new findings and re-scope B before A2/B*
  calibration.
- **OD-2 — B-tier order.** Set by the M0 ear verdict. Default B1 → B2 → B3.
- **OD-3 — B3 go/no-go.** Continue subject gestures S2/S3 only on an M0
  endorsement of S1. Otherwise re-scope.
- **OD-4 — Phase D trigger.** Lift the Andante table/Viterbi terms only on
  an explicit "the figures are the ceiling" verdict from B2.

## Acceptance (cycle)

The sixth listening ratifies the drain (Bob high-confidence clean on
Full/{13,42,3331}); the deferred architectural debts (A1/A2) land bit-
identical; #0058 closed; the "predictable sequences" note answered (B1) and
confirmed by ear; figure attributes consumed where they improve the surface
(B2), each closed on an operator verdict not a soft term; suite green and
`validate.py` OK before every commit; deterministic cross-run hashes hold.

## Ground rules (unchanged from v1.5)

One commit per milestone; `validate.py` + full pytest before every commit;
doc drift fixed in the same commit; every validator ships a fixture it must
reject; subject/figuration generator changes only under the wire-but-zeroed
protocol with a lab audition; concrete repros become findings (next free id
#0062); soft terms cannot close a finding whose target is skeleton-pinned —
fix at the layer that can satisfy the requirement.
