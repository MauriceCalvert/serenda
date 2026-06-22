---
id: 62
slug: exposed-weak-beat-second-unpoliced
severity: medium
scope: episode/episode_solver, checker/piece_checker
rules: [R015, D012, D013]
blocked_by: []
disposition: wontfix
---

# An exposed vertical 2nd on a weak final beat, sustained to the bar seam and resolved by leap, is unpoliced — the ear catches it, the checker does not

## Origin (M0 sixth listening, 2026-06-19)

Operator audition of the v1.6 M0 batch (`output/v1_6_m0`, Full/C). Seeds
13 and 3331 passed ("close to faultless" / "nice"). Seed 42 drew two
specific complaints: *"last note in bar 17 is dissonant, idem bar 24."*
Neither offset appears in the piece's warning set (the checker flagged
`23.1` and `28.1`, not 17 or 24) — so these are dissonances the checker
**misses by design**, not warnings the operator merely noticed.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 42 --out output/x`

`output/x/full_C_42.note`, the final weak beat (beat 4) of two bars:

- **Bar 17** (end of `Episode bars 14-17 G`), offset 16.75: voice 0 `C4`
  (60) over voice 1 `B3` (59) — a **minor 2nd**, both dur 1/4, both
  sustained to the barline 17.0, then the music jumps to the Am episode.
- **Bar 24** (inside `Entry bar 22 Dm stretto`), offset 23.75: voice 0
  `E4` (64) over voice 1 `D4` (62) — a **major 2nd**, both dur 1/4 to the
  barline 24.0, left by leap (voice 0 jumps to `G5` on the next downbeat).

Both: a vertical 2nd between the two voices, on the **weak final beat**,
**sustained to the bar/phrase seam**, and **resolved by leap or seam — not
by step**. That last-note exposure is exactly why the ear lands on it.

## Root cause

R015 / the episode joint solve (#0057) police unprepared dissonance only
on **strong beats**, and even there cadence-scoped (D012). A 2nd on beat 4
is a weak-beat vertical, below the strong-beat gate, so neither the
in-solve dissonance term nor `check_piece` ever sees it. The merged-grid
joint solve *does* visit this offset (both voices attack at 16.75 / 23.75),
but its dissonance constraint is keyed to strong indices, so the weak-beat
2nd is admitted with no cost.

This is the correct default for *passing* weak-beat 2nds (a neighbour or
passing tone a 2nd away on an off-beat is idiomatic and must stay free —
the figuration engine emits these constantly). The defect is the narrow
**exposed** sub-class: a weak-beat 2nd that (a) sustains into a bar/phrase
seam and (b) is not left by step. Those two conditions are what turn a
legal passing 2nd into an audible clang.

## Direction

Extend the episode joint solve's dissonance term (NOT the strong-beat gate,
and NOT a blanket weak-beat ban) to price a vertical 2nd that is **exposed**:
the later of the two notes sustains to the next strong beat / section seam
*and* neither voice steps into its following attack. Prevention at source
(D008/D010); the joint solve already owns the merged-grid vertical, so the
term lives there, soft, escalating like the existing knot windows so the
solve stays feasible. The checker gains a matching falsifiable guard so the
authority and the generator agree (the #0056/#0057 shared-gate pattern).

**What the goal requires that "flag all weak-beat 2nds" does not address:**
it would over-fire on the legitimate passing/neighbour 2nds the figuration
engine produces on nearly every off-beat — regressing the very surface
liveliness #0042/#0057 bought. The discriminator is *exposure* (duration to
the seam + absence of step resolution), and the threshold for "exposed
enough to clang" is an ear-sized number, calibrated against the M0 audition,
not a hard rule. Sizing it without the audition risks trading two audible
clangs for a dozen stiff episodes.

## Notes

Seed-42-specific in this batch (13/3331 clean), so not piece-wide; but it is
the dominant high-confidence fault the operator's ear flagged now that the
strong-beat entry clangs (#0056) and episode parallels (#0057) are gone —
the next layer down. Same scoping lesson as [[0054]] (fix at the layer that
can satisfy the requirement); same shared-gate construction as
[[0056-cs-knot-pinning-entry-strongbeat-clang]].

## Update (2026-06-19) — detection landed; root cause is TWO sub-classes

Implementing the fix corrected the root cause. The class splits by where the
exposed second is GENERATED, and the two halves need different prevention:

1. **Entry-side (the bar-24 repro).** The clang is between the two stretto
   voices inside the entry render. **PREVENTED** for free: the new checker
   warning is counted by the #0050 entry-planner realised-fault grid
   (`_best_candidate_for_treatment` keys on `(errors, warning_count)` of the
   faults a candidate ADDS), so it now selects a stretto delay/register that
   does not add the exposed second. On re-compose, seed-42's bar-24 second is
   gone (the stretto re-rendered, 298→299 notes, no new strong-beat fault).

2. **Episode-side (the bar-17 repro + bars 14/18 on the swept seeds).** The
   finding's stated direction — "extend the episode joint solve's dissonance
   term" — is **wrong**. These seconds are between FIGURATION sub-beat notes
   (seed-42 bar-14 `A3` is a diminution note), not skeleton knots. The joint
   solve (#0057) controls skeleton ATTACK verticals; the figuration engine
   fills sub-beats per voice with no cross-voice realised-pitch coupling. So
   this is the **#0023/#0028 realised-pitch-leak class at the sub-beat
   level**, entangled with the figuration leaps of
   [[0063-episode-upper-voice-clumsy-leaps-melodic-tritone]]. A prototype
   pricing the leap-isolated second in `solve_episode_pair` (interior term +
   terminal surcharge) was **corpus-inert** — it changed no swept output,
   because the offending notes are not in the skeleton solve — and was
   **reverted** ("a validator that has never failed proves nothing"; the
   [[0058-joint-solve-misses-parallel-across-a-rest]] precedent).

**Landed this commit (detection, D010 "guards detect"):** a falsifiable
checker guard `_check_exposed_seconds` — a literal vertical 2nd on a weak
beat where a voice is leap-isolated (leapt in and out), via the exposure test
`_voice_leap_isolated`. R015's either-voice lenience wrongly forgives bar 17
(the lower voice is a clean neighbour while the upper is plonked in by leap).
New `exposed_second` warning kind (never gates). Four fixtures (reject the
isolated 2nd; accept a neighbour 2nd; no double-flag on strong beats;
sub-eighth figuration gate). Full suite 569 green.

**Remaining (prevention of the episode sub-class):** the sub-beat figuration
realised-pitch coupling — the systemic #0023/#0028 follow-up, to be ordered
with the figuration calibration ([[0063-episode-upper-voice-clumsy-leaps-melodic-tritone]],
v1.6 Phase B2): a figuration-engine change, not a checker or joint-solve one.
Disposition stays `open` until the episode side is prevented.

## Update (2026-06-20) — diagnosis sharpened; #0062-episode == #0063, two cost paths

Operator merged #0062-episode with #0063 ("build the joint fix"). Traced
the seed-42 repro precisely and confirmed they are ONE figuration-realisation
defect in the bars-14-17 G episode, voice 0:

- **16.75 (the clang):** v0 `C4`(60) under v1 `B3`(59) — v0's line is
  `A4->G4->C4->C5`, so the C4 is leapt into (5th down) and out (octave up):
  leap-isolated AND **octave-displaced** (a C in the C5-register line dropped
  an octave). It is a chord tone of IV (C=root) realised in the wrong octave.
- **15.5 (the #0063 tritone):** v0 `C5->F#5` — the diatonic 4<->7 tritone of
  G, a melodic leap.

Both are clumsy v0 figuration notes; the clang is a *symptom* of the clumsy
leap, not an independent dissonance. The figure targets are RELATIVE to the
gap's start knot (`pl_a + degrees[i]`), so a figure cannot octave-displace by
itself — these are free-fill / pulled realisations.

**Why "price it in the solve" is inert — sharpened.** The episode has TWO
melodic-cost paths: `_find_path` (the SOLO / leader DP, `episode_solver.py`
~896, inlined costs) and `_voice_melodic_cost` (the PAIR / follower per-voice
cost, ~2213, which calls the standalone `step_cost`/`zigzag_cost`/... fns). A
wire-but-zeroed `melodic_tritone_cost` added to `_find_path` ALONE, armed and
swept: it moved seeds 13/3331 (their tritones are in solo/leader voices) but
left **seed 42 byte-identical even at weight 200** — seed 42's bar-16 tritone
is in the **pair/follower** path, which `_find_path` does not own. So the
"corpus-inert" the prior note saw is really *single-cost-path coverage*: a
term must live in BOTH `_find_path` and `_voice_melodic_cost` (ideally a
shared `melodic_tritone_penalty` helper; `_voice_melodic_cost` lacks
`prev_deg`/`mode` and must be threaded them).

**And it must be surgical.** Arming the blanket melodic-tritone term PERTURBED
the LIKED seeds 13/3331 — exactly the "trade two clangs for stiff episodes"
risk. The term should fire only on the EXPOSED/clumsy sub-class (an
unresolved leap-isolated tritone), not every melodic tritone (a tritone
inside a smooth fill or resolved by step is idiomatic). The octave-displaced
C4 (#0062) is a separate lever again — the figure-target/register pull
(`figure_target_cost` 5.0/pl drags the voice to a low target), not the
tritone term. Both land wire-but-zeroed and close only on a lab audition.

## Update (2026-06-22) — the melodic-tritone lever landed in BOTH cost paths, wire-but-zeroed

Built the first of the two levers the prior update specified: a shared
`melodic_tritone_penalty(...)` helper in `episode_solver.py`, surcharging an
EXPOSED melodic tritone — a direct 4<->7 (major) / 2<->6 (minor) leap of a
fourth/fifth that is left by leap rather than resolved by step. A tritone
filled in or step-resolved pays nothing; a compound / octave-displaced tritone
is excluded (that is the separate figure-target lever, not this one).

Wired into **both** melodic-cost paths, which is the whole point — the prior
attempts were single-path and so corpus-inert:
- `_find_path` (solo/leader DP), guarded on the hoisted weight so the hot loop
  pays nothing when zeroed.
- `_voice_melodic_cost` (pair/follower), threaded `pp_deg`/`pv_deg`/`mode`
  (the fields the 2026-06-20 update said it lacked).

Config field `melodic_tritone_penalty: 0.0` (wire-but-zeroed,
no-default-without-audition). Lab knob "melodic tritone (exposed)" in the
`solver · melody` group. Falsifiable unit fixtures in
`tests/episode_melodic_tritone_test.py` (rejects the exposed major/minor
tritone; accepts step-resolved, non-tritone, compound, and weight-0).

**Armability proven (the bar the prior attempts failed):** with the term armed
at 100 in both paths, `full` seed 42 re-composes to a DIFFERENT surface
(6 changed note lines) — whereas the leader-only attempt left seed 42
byte-identical even at weight 200. With the term at the shipped 0.0 it is
byte-identical to the pre-wiring output (inert when off; the liked seeds are
untouched). So the mechanism reaches the follower-path tritones and is real,
not inert.

**Disposition stays `open`.** What landed is the armable mechanism, not the
calibration. The weight-100 probe moved bar 8, not the bar-16 region cited
above — which tritones to catch and at what weight is the "ear-sized" decision
this finding reserves for the operator's lab audition. The second lever (the
octave-displacement figure-target pull for the #0062 C4) is not yet built.
Closes only when a lab audition confirms the exposed clangs are gone without
stiffening the liked seeds.

## Resolution (2026-06-22) — WONTFIX the prevention; detection is the contract

Operator ruling after the nth attempt: "either we fix it or declare wontfix."
Bob validated the just-landed melodic-tritone lever (armed at 100 and 200,
all three M0 seeds re-composed against zeroed baselines):

- The lever is technically correct and safe: at both weights only seed 42
  moves, and only at bar 8 — its lower voice's exposed tritone `B3->F4->C4`
  (leapt in, left by leap, frame key C) smooths to the stepwise `B3->C4->B3`.
  Seeds 13 and 3331 are byte-identical (no stiffening). No new faults.
- But it is the WRONG TOOL for the originating clang. The bar-16 `C5->F#5`
  tritone (frame G) **resolves by step** (`F#5->E5`), so it is idiomatic and
  the term correctly ignores it. The note the ear actually caught — bar-17
  `C4` (16.75) under `B3`, a minor 2nd — is reached by a leap of a 5th and
  left by a leap of an octave: an **octave-displaced fill**, the SEPARATE
  lever this finding reserved, not a melodic tritone.

So "fixing" #0062 means starting a THIRD mechanism (octave-displacement /
register coherence) after the detection guard and the tritone lever. Weighed
against: the defect is one weak-beat clang, seed-42-specific in the M0 batch
(13/3331 clean), and **already detected** — `_check_exposed_seconds` warns, so
a piece that trips `exposed_second` is a reject candidate. The operator can no
longer fault the music by ear (the remaining errors are below his threshold;
see the acceptance-labour split: Bob rules correctness, operator rules taste),
so the only driver for a third lever — an audible-taste complaint — is gone.
And the octave-displaced fill is a symptom of the head-blind, register-careless
figuration that #0070 must rebuild anyway; bolting on a register clamp now
patches a floorboard in a room about to be gutted.

**Shipped and kept (not reverted):** (1) the `_check_exposed_seconds` checker
guard + `exposed_second` warning — the standing contract; a seed that trips it
is rejectable. (2) the `melodic_tritone_penalty` lever in both cost paths,
wire-but-zeroed — available if ever wanted, inert by default.

**Deferred into [[0070-episode-figuration-head-agnostic-so-distinctive-heads-are-inaudible]]:**
dedicated prevention of the octave-displaced fill, as part of the figuration
rebuild rather than a bolt-on.
