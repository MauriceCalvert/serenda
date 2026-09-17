---
id: 0330
slug: prelude-single-rhythmic-currency
severity: medium
disposition: wontfix
scope: src/composition_model/device_schedule_cells.py, src/composition_model/device_schedule_seat.py, src/composition_model/device_schedule_climax.py, src/composition_model/device_schedule_model.py, src/brief/brief_resolver_metre.py, src/composition_model/metre_palette.py, data/grammars/device_schedule/motion_preludes_cells.yaml, tools/corpus/build_prelude_cells.py
rules: []
blocked_by: []
---

# Every device-schedule prelude holds ONE rhythmic currency end to end — Bach's preludes do not

**⚠️ DESIGN-FIRST, ear-gated.** The high-leverage half (Stage 2) is a schedule redesign, not a
patch — draft it on paper against the mined through-composed slice before writing code. Stage 1 is
a cheap, provable-no-regression complement that also unblocks Stage 2's material.

## The fact (repro: `compose --genre prelude --seed N`, batch of 3 auditioned 2026-08-25)

Three generated preludes (`prelude_Bb_1`, `prelude_F_2`, `prelude_Bb_3`; seeds 1/2/3) have varied
**pitch** but a near-identical **rhythmic surface**: perpetual even semiquavers, 8ths only at
bar-group ends, quarters only at cadences, and a single 32nd flurry at the climax. Operator ear:
"their melodies are varied but the basic rhythmic patterns are similar, they are all cut from the
same cloth."

Measured treble running-note share (16th+32nd) — the perpetuum-mobile index:

| piece | running share | distinct note-lengths | metre |
|---|---|---|---|
| prelude_F_2 | 0.87 | 4 | 3/4 |
| prelude_Bb_1 | 0.85 | 5 | 3/4 |
| prelude_Bb_3 | 0.83 | 8 | 4/4 |

## Why this is a defect — the corpus (`data/mined/preludes`, 92 movements)

Bach's preludes are the OPPOSITE of perpetual motion on average:

- `running_share` across 92 movements: **median 0.25, mean 0.36**. **52 of 92 fall below 0.35** —
  the fast note-value is punctuation, not the fabric.
- A running-share **≥ 0.84 occurs in only 5 of 92** (the BWV 846 / perpetuum-mobile family). The
  generator lands *every* seed in that 5/92 corner, and lands them all in the *same* corner.
- Most preludes use **4–7+ distinct note-lengths with real shares** (histogram peaks at 7 classes,
  tail to 20); the free/toccata type carries 15+.
- `fastest_currency` splits **42 sixteenth / 14 thirty-second / 4 eighth** — whole preludes are
  *governed* by eighths (BWV-mvt 833, 1699, 1196) or quarters, not sixteenths.
- **16 of 92 are compound metre** (6/8, 9/8, 12/8, 12/16) — a different rhythmic lilt entirely.
- The cell mine excludes **50 of ~96 as "no invariant cell (through-composed)"** — half the corpus
  changes rhythm across the piece rather than tiling one figure.

The dominant source of Bach's rhythmic diversity is therefore **sectional note-value contrast
WITHIN a piece** (52/92 through-composed; median running-share 0.25), not variety within a single
tiled figure.

## Root cause — three layers (traced on master @19cae5a6)

**Correction to the first hypothesis:** the flat surface is **not** a quantization step. The body
path (`D.trade` ground → `state_subject` → `spun_cell.spin_bar_figure`) lays the drawn cell's OWN
durations verbatim (`spun_cell.py:284-303`); a dotted cell like 846 `[1/16×5, 3/16]` would render
dotted. `base_subdivision`/currency (`realize_resolve.resolve_currency`) quantizes only the
**pedal & figure-ISA bars** (a minority), and its mined figure overlay is itself 16th-dominated
(`F.arpeggio {16:63, 8:34, 32:3}`). So this is a **cell-selection + architecture** problem.

1. **Pool skew.** `data/grammars/device_schedule/motion_preludes_cells.yaml` is **18 of 26 pure-1/16
   cells** (built corpus-wide by `tools/corpus/build_prelude_cells.py`, filtered to "running figures
   fit to tile a prelude" — a filter that self-selects flat runners).

2. **Weak ranking.** `device_schedule_cells._variety_first` only *prefers* variety, and
   `_is_bland` (`device_schedule_cells.py:88`) counts a cell "interesting" for a melodic **leap
   alone** — so rhythmically-flat leaping arpeggios crowd the top tier alongside the genuinely
   rhythm-mixed cells. All three seeds drew flat-16th cells (traces:
   `(3,2,-1,-1,2,2,-1,-1,2,3)`, `(2,3,-3,-2,2,-4,2,2,-2,1,1)`, `(5,-6,5)`).

3. **The compass seat gate is the real evictor.** `draw_cell` returns the *first* cell that seats in
   compass on **every** spun bar of the key journey (`device_schedule_seat.py:108-114`,
   `cell_seats_spans`). Wider-reaching varied cells fail on some bar and are dropped; the narrow flat
   scalar run survives. This is the same compass wall that spawned the #0329 `physical_leap`
   regression, so it **cannot** simply be overridden.

Orthogonally: the `D.trade` ground spans ~15 of ~23 bars on **one** cell (`motion_preludes.yaml`
`span_bars: {D.trade: 15}`), and `develop` only rotates/transposes the cell's *pitches*
(`state`/`descend`/`ascend`) — never its note-values. So even a perfect draw gives **one rhythmic
identity per piece**. The only currency change anywhere in the Form is the two-block special case in
`device_schedule_climax.py` (climax → diminish to 32nds; terminal → augment), justified there by a
theory mined from the **4 perpetual-motion movements**: *"Three of the slice's four analysed
movements hold ONE fastest currency end to end."* That theory generalized the rarest rhythmic corner
to every prelude.

## Remedy — staged, cheapest first

**Stage 1 — make rhythm-variety a real selection pressure (cheap; bounded by compass).**
- Split rhythm-variety out of `_is_bland` into its **own top-priority** ranking key, above
  leap-interest, so a metre-fitting rhythm-mixed cell outranks a flat arpeggio.
- Enrich the **pool**: re-mine `motion_preludes_cells.yaml` (via `build_prelude_cells.py`) to keep
  more **narrow-compass** rhythm-varied cells. The seat gate is correct — the fix is to give it
  varied cells it *can* seat, not to force ones it cannot.
- *Goal-gap:* ranking alone is inert if every varied cell over-reaches the compass; the pool
  enrichment is load-bearing and depends on the mine surfacing narrow-compass mixed cells that
  actually exist in Bach.

### Stage 1 ranking — BUILT & measured (2026-08-25, `s/prelude-rhythm-currency`)

`_variety_rank` (three tiers: rhythm variety > bare leap > bland) replaces the two-tier
`_is_bland` sort in `device_schedule_cells._variety_first`; `cell_draw_prefers_variety_test`
extended with the reject fixture `check_rhythm_variety_outranks_a_bare_leap` (11 pass; 57 pass
across the draw/seat/prelude_arch tests). Deterministic A/B on the three audition seeds (baseline =
two-tier, reproduces the 2026-08-25 draws exactly):

| seed (key) | baseline cell | with ranking | errors b→c | note |
|---|---|---|---|---|
| 1 (Bb) | 988 `[1/16x10, 1/8]` | **unchanged** | 0->0 | already rhythm-varied; nothing to lift |
| 2 (F) | uniform 16ths | **827** `[1/16x10, 1/8]` | 0->0 | clean win; running-share 0.87->0.79 |
| 3 (Bb) | uniform `(5,-6,5)` | **872** `[1/16x3, 5/16, x2]` | **1->2** | dotted cell, but +1 `chord_not_stated` |

**The coupling to #0329, measured.** Seed 3's dotted 872 cell has **8 treble onsets in bar 16 vs
the baseline's 32** -- so it states fewer chord tones and leaves the I-of-F third (E) unsounded, a
NEW `chord_not_stated` on top of the pre-existing bar-19 one (#0329's own seed-3 b19 case). Rhythm
variety RAISES the chord-statement burden: a sparse (dotted/long-note) cell has fewer onsets to
sound the moving chord. So Stage 1 is a clean win on **error-clean** seeds but exposes MORE #0329 on
seeds already blocked by it. This confirms the goal-gap above and **orders Stage 1 behind (or
alongside) #0329's sound-the-root** -- rhythmic variety is only safe once both voices jointly state
the chord per slot. Awaiting operator ear + sequencing call before landing.

**Re-verified against a RESOLVED #0329 (2026-08-25, master @15ff5228 = #0329 fully closed).** With
#0329's four fixes in (parallel root-opening, dialogue peer-root, suspension support-states-quality,
solo exempt), the Stage-1 ranking was re-applied and swept: seed 3's original coupling is GONE
(0 errors), BUT the ranking now adds **6 NEW errors** (seeds 4:1, 5:1, **8:0->4**) -- the SAME
`chord_not_stated` class, on other seeds. Root cause: a sparse rhythm-varied figure shifts the
chord-statement burden onto the second voice, and the dialogue peer's quality-tone term
(`spun_peer._ranked_peer_positions`'s `states_want`) sits UNDER the step tier -- the exact demotion
#0329 sub-case 2 fixed for the ROOT but never extended to quality tones; and the plain
`spun_gesture` support has no `want` term at all. So the ranking approach keeps fighting the
chord-statement invariant, one bar at a time. **Operator ruling 2026-08-25: DEFER the Stage-1
ranking (parked on `s/prelude-rhythm-currency`, uncommitted) and pursue Stage 2**, which does not
rely on sparse cells -- each phase's figure stays dense; the diversity is BETWEEN phases.

**Stage 2 — per-phase cell / currency (the within-piece fix; see design sketch below).**
Generalize per-block currency from the 2-panel special case to a **per-phase plan**, so note-value
contrasts *between sections* — reproducing Bach's dominant diversity source. Cheaper than a
from-scratch build because the multi-cell plumbing already exists (see sketch).
- *Goal-gap:* the phase-to-phase currency grammar must be **mined** from the through-composed
  movements' section deltas (not invented — "gestures not statistics"), and must interlock with,
  not double-fire, the existing climax/liquidation laws. Ear-gated.

**Stage 3 — compound metre (independent axis).** Not hard-blocked (`PIECE_VALID_METRE_DENOMINATORS`
admits denominator 8). The palette is simple only because the slice *attests* mostly 4/4, 3/4. Widen
by re-mining the slice to attest 6/8, 9/8, 12/8 and clearing the peer-rhythm profiling floor
(`profiled_metres()`) for them.
- *Goal-gap:* needs compound-fitting cells in the pool and a two-voice peer-rhythm profile; may
  re-open the retired "9/8 → bare oscillation" ear verdict (a per-genre call).

### Stage 3 — 6/8 ENABLED (2026-08-25, `s/stage3-6-8-metre`, operator ear-approved)

Stage 2's corpus-wide pool already attests 6/8 and `profiled_metres()` already carries a two-voice
6/8 profile (861 bars), so 6/8 needed only to be released from `prelude.yaml`'s `metre_exclude` (the
finding's own prediction: "REMOVE entries, one metre at a time, and clear whatever each still needs
downstream"). The design (paper-first, mined from `data/mined/preludes`):

- **6/8 is a 3/4-WIDTH bar.** `bar_length(6/8) = 6·(1/8) = 3/4 = bar_length(3/4)`. So cells tile it
  identically and it adds **no new register reach** vs the 3/4 preludes that already compose — the
  #0331 physical_leap surface is unchanged. (9/8 and 12/8 are the genuinely WIDE bars; 6/8 is not.)
- **Corpus grammar:** Bach's two-voice 6/8 prelude (BWV 810, mined) is a **16th-governed running
  figure** — the same currency world the motion prelude already produces; 6/8 differs only in
  *bar grouping* (two dotted-quarter beats of three). The compound lilt is carried by the peer
  voice's 6/8 rhythm profile (its two beat-peaks at slots 0 and 6), not by a different note-value.
- **Finals:** 6/8 MAJOR has stampable rooted Bach finals at the piece's sub=1/16 (probe: bwv 1046
  class, 4–8 survivors). MINOR 6/8 has **no** rooted, narrow-ambit, fast-enough final in the
  extracted vocabulary and would throw — but the prelude is **always major** (Zaertlichkeit affect,
  all-major key_set), so that gap is unreachable here.
- **Downstream proven:** `prelude_arch.yaml` (`metre_exclude: []`) already composes 6/8 in
  production, so beaming / tempo / peer / cadence are all exercised for 6/8.

**E010 result (predicted → confirmed):** of the 7 predicted-6/8 seeds among 1–24 (1,3,4,11,15,18,24),
**5 compose 0 errors** — all genuine `\time 6/8`, major (Bb/C). Seeds 15 (`voice_crossing` b23-24) and
18 (`chord_not_stated` b10, VII-of-local-minor F# unsounded) error on the **pre-existing #0331 class**,
NOT a 6/8-specific fault (seed 15's crossing was already logged in 0331 in a non-6/8 metre). Carried to
0331; not patched (hard stop). 6/8 introduces **zero new error class** — the clean-rate matches the
3/4 preludes'. Operator ear-approved the compound lilt on the 5 clean seeds (plain MID, 2026-08-25).

Code: drop `[6, 8]` from `prelude.yaml` `metre_exclude`; update `metre_seed_test` (palette now
`{2/4, 3/4, 4/4, 6/8}`, with 6/8 asserted present and 9/8 asserted still held).

### Stage 3 — 3/8 ENABLED (2026-08-25, operator ear-approved)

The best-attested held metre: **7 mined 3/8 preludes, 5 two-voice** (BWV 848/879/935/938/996), all
16th-governed runners on the 1/16 grid — a quick **one-in-a-bar simple triple** (the "little prelude"
manner). Prereqs met: profiled peer rhythm (2070 bars); **stampable finals in BOTH modes** (major 3,
minor 1 — a rare held metre where minor is not the block); metre-aware tempo (`beat_length(3/8)=3/8`,
one beat/bar; Andante → **84 bpm**, brisk, not the 3/4 walking 59). 3/8 is a **half-width bar** (unique
`bar_length 3/8`), so a ~22-29-bar 3/8 prelude is a short (~16-21 s) miniature — the duration was the
ear question, operator-approved. Register/#0331 risk is LOWER than 6/8 (fewer notes per narrow bar).

**E010:** 5 of 7 predicted-3/8 seeds (2,9,10,13,21) compose 0 errors, all `\time 3/8`. Seeds 7 & 23
error on `chord_not_stated` — the pre-existing #0331 class, not 3/8-caused. Carried to 0331; not
patched. Zero new error class; clean-rate matches the 6/8/3/4 preludes'. Code: drop `[3, 8]` from
`metre_exclude`; `metre_seed_test` palette now `{2/4, 3/4, 4/4, 6/8, 3/8}`.

### Stage 3 — 2/2, 3/2, 9/8, 12/8 UNACHIEVABLE on this Form (2026-08-25)

These four are **hard-blocked, not merely unaudited** — enabling any CRASHES the compose (confirmed
real tracebacks at `draw_retrieved_final`). **One shared root:** they are wide/half bars, and Bach's
finals for them **broaden to 8ths** (finest note ≥ 0.125), while the prelude fixes
`running_subdivision = 1/base_subdivision = 1/16` (device_schedule_model). `cadence_retrieval._appropriate`
then rejects every too-slow final ("the close must move at least as fast as the body", tol 1.5× →
ceiling 3/32 = 0.094), and the few that pass appropriateness fail `_composable_on_grid`/`_two_voice_fit`
— so **ZERO finals survive at sub=1/16** and the retrieval throws (no fallback, L030). Probed
2026-08-25 (metre&mode → appr → stamp+fit): 2/2 maj 23→1→0, min 12→0→0; 3/2 maj 17→0→0, min 6→0→0;
9/8 maj 4→0→0, min 1→0→0; 12/8 maj 17→2→0, min 10→0→0.

The wide bar simply does not cadence in 16ths in Bach — the motion broadens at the close, exactly what
the 16th-runner appropriateness filter forbids (that filter exists to stop a slow final rupturing a
fast texture — the cadenza_grande failure — so it over-fires on the metres where broadening is
idiomatic). **Unlocking all four needs a metre-aware CADENCE cadential-broadening tolerance,
corpus-measured — its OWN session, not a `metre_exclude` edit** — and 9/8, 12/8 (genuinely wide bars:
9/8, 3/2 whole-note) additionally carry the retired "9/8 → bare oscillation" ear risk. Until then the
prelude's composable palette is **{2/4, 3/4, 4/4, 6/8, 3/8}** and `metre_exclude` stays
`[[2,2],[3,2],[9,8],[12,8]]`.

**Resolved 2026-09-17 (branch `s/close-draw-guarantee`), and the premise corrected.** The close's
surface filter no longer compares the window's median note with a tolerance: a final qualifies when
its source BODY runs in the piece's currency and the lines the piece stamps still run that fast
(`cadence/finals_surface.py`, `cadence_redesign.md` §11). No metre-aware tolerance was needed -- the
median was measuring the held arrival, and Bach's closes after a 16th body broaden in every metre
(135 of 209 sat above the old ceiling). 2/2 and 9/8 now have closes and left `metre_exclude`; the
"9/8 → bare oscillation" risk was prelude_arch's pedal, lifted there on 2026-08-19. 3/2 and 12/8 left
it too, but the prelude pool promoted on 2026-09-16 attests no figure in either, so neither is
offered. The metre draw is also now filtered PER PIECE by whether its final can be drawn for its mode
(`cadence/final_coverage.py`): the "prelude is always major" premise was false (an Em klage prelude,
seed 34, drew 2/4 and crashed), and minor has no two-voice 9/8 close.

## Honest ceiling

Even fully fixed, the single-cell tiling Form will not reach Bach's **toccata/fantasia** preludes
(15+ note-length classes — recitative + runs + held chords, e.g. corpus mvt 1623). Those are
through-composed *rhythm as form* and belong to a different model (`prelude_arch`'s phase-bank or a
new free-prelude Form), not to this one. Do not oversell the remedy as covering them.

## Stage 2 design sketch — the per-phase currency plan

**Goal.** A device-schedule prelude should be able to change its governing note-value at a phase
seam, so a piece reads e.g. *quaver opening → semiquaver spin → demisemiquaver gather → broad
pedal* rather than one currency throughout. Target: pull generated `running_share` off the 0.85
ceiling toward Bach's 0.25 median, by sectional contrast — NOT by roughening the figure within a
bar.

**What already exists (reuse, do not rebuild).**
- The body renders whatever cell it is handed with the cell's own durations
  (`spun_cell.py:284-303`) — so a phase carrying a different-currency cell renders correctly for
  free.
- `device_schedule_seat.py:122` **already draws a SECOND distinct seatable cell** (the companion)
  and splits spans between head and companion by slot. The "carry N distinct seatable cells in one
  piece" machinery is present.
- `device_schedule_climax.py` + `planner/cell_transforms.py` (`diminish_cell`, `augment_cell`,
  subdivision) already render a **per-block currency change** correctly and deterministically. This
  is the proof-of-concept: currency shift at a block boundary is a solved rendering problem.

**The gap to close.** Currency is chosen ONCE (`running_subdivision = 1/base_subdivision`,
`base.py:192`, `device_schedule_model.py:185`) and the body draws ONE ground cell. There is no
per-phase currency, and the climax/liquidation transforms are hard-wired to two specific blocks.

**Proposed shape (to be pinned on paper first).**
1. **Mine the grammar, don't invent it.** From the 52 through-composed prelude movements, measure the
   per-section fastest-currency and the section→section **currency delta** distribution (halve /
   hold / double, and where in the arch each occurs). Emit a phase-currency transition table beside
   the existing device-walk bigrams. This is the "gestures not statistics" gate: the plan draws from
   an attested transition table, not a smoothed prior.
2. **Assign a currency per phase** in the schedule (the walk already partitions the body into
   `D.trade` / `D.sequence` / `D.pedal` / climax / gather). The plan draws a phase-currency path from
   the mined table, deterministically off a salted seed stream (A005).
3. **Realize each phase's currency** by drawing a phase-local seatable cell at that grain (reusing
   the seat draw), or by applying `diminish`/`augment`/subdivision to the ground cell where a
   distinct seatable cell is unavailable — exactly the climax mechanism, generalized off its two
   hard-coded block indices.
4. **Interlock with the existing laws.** The climax diminution and terminal liquidation become the
   *default* entries of the phase-currency path, not a separate bolt-on — so a phase plan that
   already crests to 32nds at the far point does not then double-fire the climax wave (the
   `peer_carries_lift` conditional already models this collision; extend it to the phase plan).

**What the sketch does NOT yet address (open design questions for the paper pass):**
- The compass seat gate applies per phase too; a faster phase-currency cell has more notes per bar
  and may over-reach differently. Need to confirm the seat draw composes with a per-phase grain
  without re-triggering #0329.
- Harmonic rhythm vs surface currency: does a currency change at a phase seam need a matching
  harmonic-rhythm change, or is surface-only contrast enough for the ear? (Bob checkpoint.)
- Whether phase-currency should be a `prelude_arch` (phase-bank) feature rather than a
  `device_schedule` (walk) feature — the phase-bank Form is the more natural host for sectional
  contrast and may be the correct home.

## Stage 2 — mined re-measurement (2026-08-25, from `data/mined/preludes`) and a design FORK

The sketch above frames the target as a within-piece currency **ramp** (quaver opening → semiquaver
spin → demisemiquaver gather → broad pedal). Re-measuring the 92-movement prelude slice from the
**mined artefacts** (`piece/<id>.txt` CURRENCY histogram = whole-piece governing note-value;
`form/<id>.txt` window `curr` column = per-4-bar fastest currency, both via `dur_name`) shows that
ramp is the **minority** pattern, and points the high-value work elsewhere:

- **[Between-piece] governing-currency diversity — THE big miss.** Whole-piece governing note-value:
  **8th = 21, 16th = 65, 32nd = 4, quarter = 1**. ~22% of Bach's preludes *flow in eighths*, ~68% in
  sixteenths, a few in 32nds — and each mostly **holds** that currency end to end. Our generator lands
  **every seed** in the 16th world (finding's own table: running-share 0.83–0.87). This — not
  within-piece ramps — is what "all cut from the same cloth" most directly names.
- **[Within-piece] sectional change is real but ~19%.** Of 96: **41 single-currency**; 49 "multi",
  but only **18 carry a sustained off-modal block (≥8 bars)** — a genuine section at a different
  currency. The other **31 are a lone window** (one climax flurry), which the generator's climax
  diminution (`transform_block_cell`, §Root cause) **already reproduces**. So the finding's Stage 2
  ramp describes ≈18/96 of the corpus.
- **[Framing] minority gesture.** First window ≠ interior in 16/96 (10 faster, 6 slower); last ≠
  interior in 22/96 (11 faster, 11 slower). Window→window transitions are near-symmetric (90 faster /
  92 slower) — no dominant accelerate-then-broaden arch.

### The three levers this exposes (all reuse the same seam — `FigurationSpec.spun_cell.durations`)

Body currency is **not** the piece-wide `running_subdivision` (that only gates final-cadence
retrieval — `cadence_planner.py:186`); it is the drawn ground cell's own `durations`, from
`base_subdivision` (default 16, `domain_brief.py:292`) + the mined cell. So all three levers are cell
choices, drawn by `device_schedule_cells.draw_cell` + transformed by `cell_transforms`:

| # | Lever | Bach rate | Build | Chord-statement risk (#0329/#0314) |
|---|---|---|---|---|
| **1** | **Per-PIECE governing currency** — draw an 8th- or 32nd-governed ground cell per seed instead of always 16th | ~22% 8th / ~4% 32nd | vary `base_subdivision`/the drawn cell's grain per seed; enrich pool with 8th- & 32nd-governed seatable cells | **medium** — an 8th body has ~half the treble onsets/bar; but the mined 8th-bodies keep ~16 onsets/bar total (peer fills in), unlike Stage-1's *dotted-sparse* cells. Needs ear + `check_prelude` verify. |
| **2** | **Framing** — open or close a phase at a different currency | 16–22% | augment the HEAD/close block cell (the liquidation augment already exists) | low |
| **3** | **Within-body per-phase ramp** (the sketch) — generalize `transform_block_cell` across the walk | ~19% | per-phase plan folding climax/liquidation in as defaults | medium; per-phase seat gate + #0329 (open Qs below) |

**Recommendation.** Make **Lever 1 the primary Stage 2** — it is the largest, cleanest, most
audible cure for "cut from the same cloth" (different seeds inhabit different rhythmic worlds), it is
closest to a *corrected* Stage 1 (a per-piece grain draw, not a within-bar roughening), and its
onset-density profile is friendlier to the chord invariant than the sparse cells that deferred Stage
1. Add **Lever 2** as a cheap complement. Treat **Lever 3** (the original sketch) as a bounded,
corpus-rate-limited follow-on applied to ≈1-in-5 pieces — not every piece, or it overstates a gesture
Bach uses sparingly and risks sounding gimmicky (operator: "surface variety ≠ real variety").

**Open design questions (unchanged, still paper-first before any code):**
- Does an 8th- (or 32nd-) governed body re-trigger `chord_not_stated` (#0329) or `physical_leap`? The
  seat gate favours *narrow* cells; a slower grain has fewer onsets/bar (chord risk ↑) but a faster
  grain has more (compass risk ↑). Must be predicted per lever before building.
- Currency vs harmonic rhythm: does a slower surface currency want a slower harmonic rhythm to read as
  a different *world* rather than a thinned-out same-world? (Bob checkpoint.)
- Host: `device_schedule` (walk) vs `prelude_arch` (fixed HEAD→SPIN→GATHER→PEDAL). Lever 1 is
  Form-agnostic (both draw via `draw_cell`); Lever 3's per-phase plan is more natural in `prelude_arch`.

**Blocking on operator: which lever is Stage 2's primary target (Lever 1 recommended), before the
full paper design is written.** → **Operator ruling 2026-08-25: Lever 1 (per-piece governing
currency).** Full paper design below.

## Stage 2 — Lever 1 full paper design (per-piece governing currency)

**One sentence.** Each seed draws a governing currency from {8th, 16th, 32nd} at Bach's mined rate,
and the piece's ground cell is rendered at that grain — so seeds inhabit different rhythmic worlds
instead of all landing in 16th perpetual motion.

### Where the currency actually lives (traced)

- Body currency = the drawn ground cell's own `durations` (`spun_cell.spin_bar_figure` lays them
  verbatim). It is **not** `running_subdivision` (that only gates final-cadence retrieval,
  `cadence_planner.py:186`) and **not** `base_subdivision` directly (16, the grid unit).
- The cell pool `motion_preludes_cells.yaml` (26 cells) is **~18 pure-1/16, 2 pure-1/32 (980,
  988/28), 0 pure-8th** — the closest 8th cells (809, 26) are mixed. So today's draw almost always
  yields a 16th cell; an 8th-governed prelude is *unreachable*.
- **Why the pool has no 8th figure:** `analysis/device/prelude_suitability.is_prelude_suitable`
  admits a cell only if `short_fraction ≥ 0.6` (≥60% of notes ≤ 1/16) **and** `density ≥ 8
  notes/bar`. Both floors encode "16th perpetual motion" (grounded on the 846/847/850/872 exemplars,
  all perpetual-16th) and both reject an 8th figure (an 8th cell in 3/4 runs ~6 notes/bar,
  short_fraction ≈ 0). The mine's own `excluded` counter drops **254 as "not a prelude figure (slow /
  sparse / not pervasive)"** — that is where Bach's 8th-flowing figures went. `is_prelude_suitable`
  is the finding's rarest-corner bias, in code.

### SUPERSEDED (operator 2026-08-25): the fix is a fact-based filter, not a transform

Operator question — *"is `is_prelude_suitable` based on fact?"* — answered **no**. Its floors are
calibrated to four perpetual-16th exemplars (846/847/850/872), not measured from the corpus
(`prelude_suitability.py:14-19`: density floor = the least-dense exemplar; short-note floor set
below the exemplars "on purpose"; coverage + held-note "the operator's"). It does not measure what a
prelude figure IS; it measures nearness to four perpetual-motion pieces — so it **manufactures** the
16th monoculture.

**Measured against the 46 real prelude invariant cells (`data/mined/preludes/cell_vocabulary.yaml`,
the genre fact base — 96 prelude movements, 50 through-composed excluded):**

| fact | corpus | current floor | verdict |
|---|---|---|---|
| governing currency of the cell | **16th 23 · 8th 15 · qtr 7 · 32nd 1** | (assumes 16th) | **⅓ of real prelude figures run in 8ths** |
| density (notes/bar) | min 3 · **median 6** · max 32 | ≥ 8 | floor above the median |
| short-fraction (≤1/16) | p25 0 · **median 0.5** | ≥ 0.6 | floor above the median; 8th figures score 0 by nature |
| coverage | p10 0.14 · median 0.25 | ≥ 0.15 | ≈ fair |
| held-note (longest/bar) | median 0.17 · max 0.67 | < 0.5 | rejects 999 (a canonical prelude) |
| **combined** | — | all four | **admits only 13 of 46 real prelude figures** |

So the exemplar-tuned filter throws out **33 of 46 genuine Bach prelude figures**, the 8th-governed
ones (539, 823, 862, 875, 889, 921, 930, 936, 939, 943, **999**…) among them. The transform-derive
plan below (augmenting a 16th cell to fake an 8th one) is therefore the wrong tool — the corpus
already HAS the 8th figures; we were filtering them out.

**Revised mechanism — corpus-ground the pool, draw the real figures:**
1. **Rebuild the pool from real prelude figures with fact-based admission.** Preferred source: the
   `preludes` slice's own invariant cells (46, already mined) — every one a genuine prelude figure by
   provenance, carrying the real 16th/8th/32nd spread. (This also retires the corpus-wide detour in
   `build_prelude_cells.py`, which existed only because the *narrow* `motion_preludes` genre slice
   gave 4 cells; the full `preludes` slice gives 46.) Admission floors re-derived from the fact table
   above: keep a light **coverage** floor (pervades its source) and a light **density** floor (it is a
   figure, > 1 note/beat), **drop short-fraction** (it is the bias, not a discriminator), and reconsider
   the held-note rule so 999 survives. Every retained floor ships with a reject fixture (a
   through-composed subject it must exclude).
2. **Per-piece currency target** from `brief.seed` at the mined rate **≈ {8th 0.22, 16th 0.70, 32nd
   0.08}** (operator-confirmed Bach-measured), used as a **`prefer_currency` ranking** on the enriched
   pool (currency-first preference, like `prefer_contour`) — a preference, never a filter, so a target
   with no seatable cell falls back gracefully.
3. **Seat + chord-statement gates unchanged** — the real 8th figure passes the SAME `cell_seats_spans`
   and (per the risk below) the grid-support gate; on failure the draw falls back to a 16th cell.

The chord-statement risk (below) and determinism/host/verify sections still hold — a real 8th figure
also carries ~half the onsets/bar, so the #0329 coupling is unchanged; only the SOURCE of the 8th
grain changes (a mined figure, not an augmented one). *Superseded transform-derive plan retained
below for the record:*

### ~~Chosen mechanism — TRANSFORM-derive~~ (superseded — see above)

Rather than reconceive `is_prelude_suitable` (a big change that risks admitting junk and needs a
corpus re-run), **derive the slower/faster grain from the drawn 16th cell by the existing
transforms**:

1. **Per-piece currency target.** Draw `target ∈ {8th, 16th, 32nd}` deterministically from
   `brief.seed` (A005; a dedicated salt), at the mined governing rate **≈ {8th: 0.22, 16th: 0.70,
   32nd: 0.08}** (measured 21/65/4 of 90; 32nd nudged up for audible variety — operator tunes by
   ear). 16th = today's behaviour unchanged.
2. **Draw the ground cell as today** (variety-first from the 16th pool) — the contour stays a real,
   provenance-tiled Bach figure.
3. **Scale the grain:** `target==8th → augment_cell(cell)` (durations ×2); `target==32nd →
   diminish_cell(cell)` (×½); `16th → unchanged`. This is *exactly* the `transform_block_cell`
   mechanism that already renders climax (diminish) and liquidation (augment) correctly and
   deterministically — generalized from two block indices to a per-piece choice, and it reuses
   `cell_transforms.{augment,diminish}_cell` verbatim (`can_augment`/`can_diminish` guard
   `VALID_DURATIONS`, so 32nd stays engraveable and 8th never overflows).
4. **Re-gate after transform.** An augmented cell has a longer statement (must still `_fits_metre` —
   divide the bar) and fewer notes/bar (compass-safe, seats more easily); a diminished cell has more
   notes/bar (compass risk — the #0329 `physical_leap` wall). Run the SAME `cell_seats_spans` seat
   check on the transformed cell; **on failure, fall back to 16th** (prefer-never-filter, the pool's
   own philosophy). The realized currency distribution therefore approximates Bach bounded by
   seatability — honest, and self-limiting.

Contrast with the deferred Stage-1 ranking: that made a *within-bar* cell sparser (dotted/mixed),
raising the chord-statement burden on specific bars. Lever 1 keeps the cell's contour and evenness;
it only scales the whole grain. An augmented 846 is the same arpeggio sweeping root-3rd-5th, in
straight 8ths — a coherent 8th-prelude world, not a thinned figure.

### The central risk — currency ↔ harmonic rhythm ↔ #0329 (predicted on paper)

An 8th grain halves the treble onsets/bar. Where the harmonic grid changes chord **faster than the
augmented cell can sweep root+quality**, `chord_not_stated` (#0329/#0314) fires — the same invariant,
re-exposed. Prediction: safe where a harmonic slot spans enough 8ths to sound a triad (slot ≥ ~½ bar
→ 3 eighths in 3/4), at risk where the grid puts a chord on every beat (2 eighths/slot cannot sweep a
triad). Bach's own 8th-governed preludes are expected to carry a correspondingly *slower harmonic
rhythm* (mine did not yet isolate per-slot HR by currency — a verify-gate item).

**Mitigation (additive, minimal): gate the target on the piece's grid, don't change harmonic
planning.** Apply the drawn 8th/32nd target only when the piece's harmonic grid already supports
stating the chord at that grain (8th: every body slot spans ≥ K eighths; 32nd: compass headroom);
else fall back to 16th. This makes Lever 1 **#0329-safe by construction** and reuses the existing
grid — no new harmonic-rhythm machinery. (A richer future option — draw a slower harmonic rhythm
*with* the slower currency — is deferred; it changes harmonic planning and belongs to its own pass.)

### Determinism, host, and blast radius

- Deterministic (A005): currency target is a pure function of `brief.seed` via a named salt; no RNG
  reaches the engraved music.
- **Host = the shared draw seam.** The transform sits at the ground-cell draw, which BOTH
  `device_schedule` (prelude) and `prelude_arch` reach through `draw_cell` — so Lever 1 is
  Form-agnostic and needs no per-Form wiring. The plumbing point is `device_schedule_seat`'s
  head/companion draw (and the arch's `draw_cell` call), where `brief.seed` is in scope.
- Touches: a new currency-target helper (seed→currency), the seat/draw call site (apply
  augment/diminish + re-seat + fallback), and the grid-support gate. No change to `spun_cell`,
  the harmonic grid, or `is_prelude_suitable`. The `realize_resolve.py` FINEST_DENOM doc drift
  (below) is folded in since 32nd currency now reaches the body path.

### Verify plan (gate order per CLAUDE.md)

1. Predict per-seed: for seeds 1–10, state the drawn target and whether the grid-gate applies it.
2. Compose 1–10; **E010 checker must stay 0 errors** (the #0329 classes especially). A single
   `chord_not_stated` on a slower-currency seed = the grid-gate is mis-set → re-analyse (not a knob).
3. Bob (does an 8th seed read as a *different world*, not a slowed 16th one?) → Chaz.
4. Ear-gated: operator hears an 8th seed, a 16th seed, a 32nd seed and rules on the currency *rate*.

### Open questions carried to the operator before coding

- **Rate:** measured {0.22/0.70/0.08} or a different mix by ear (e.g. more 8th for stronger contrast)?
- **Grid-gate K** (min eighths/slot to allow an 8th body) — propose K=3 (½ bar in 3/4), confirm at audition.
- **Transform-derive vs re-mine:** ship the augment/diminish derivation first; only re-mine real
  8th figures if the ear finds augmented figures too plain?

## Stage 2 Lever 1 — FALLBACK FIX (2026-08-25, operator: "fallback is illegal")

The first cut drew a currency target off the seed and used `prefer_currency` as a soft RANKING, so a
seed whose 8th cells did not seat SILENTLY rendered a 16th cell (seed 22: 8th target -> 16th surface).
That is an illegal fallback. Fixed by the **metre pattern applied to currency**: the currency is drawn
from the FEASIBLE set -- the currencies that actually have a seatable cell for this piece
(`feasible_currencies`) -- so the target is always honoured, never degraded. The decision moved to
`seat_spun_cell` (where seatability is known); the probe upstream is now a plain structure-builder,
and every span's cell is **re-derived onto the seated head** (`_rederive_cell`), which also fixes a
latent bug: the climax diminution / terminal liquidation used to be LOST whenever head != probe -- now
they follow the drawn currency (diminish/augment of head). Companion draws at the same currency or is
dropped (no mixed-currency piece).

Result on seeds 1-40: realized 8th-world rate **12%** (5/40) -- honest, no fallback, but below Bach's
~24% because many pool 8th cells over-reach compass and do not seat (the narrow-compass gap the finding
flagged; enriching narrow 8th cells would lift it). Clean 8th-world preludes: seeds 24, 27, 31, 38.
Audition A/B (C major, both 0 errors, mid only): seed 9 (16th, 193:19 sixteenths:eighths) vs seed 27
(8th, 85:11 eighths:sixteenths).

## Stage 2 Lever 1 — BUILD STATUS (2026-08-25, worktree `s/stage2-per-phase-currency`)

Built: corpus-grounded `is_prelude_suitable` (drop short-fraction, density>=3, coverage>=0.15,
held<3/4, finest>=1/16) + reject fixtures; pool rebuilt corpus-wide -> **81 cells (16th=37, 8th=30,
qtr=11, d-8th=3)**; per-piece currency draw `piece_currency` ({8th 0.24, 16th 0.76}, deterministic) +
`prefer_currency` ranking on `draw_cell`, wired at probe + head/companion; `metre_exclude` on the
prelude genre to hold the pool's newly-attested compound/half metres for Stage 3; tests updated
(suitability, currency, metre_seed, figuration_trading xfail removed -- pool change roots seed
3331/42/13's arrival, clearing #0315 there).

**E010 gate: 9 of 10 seeds compose 0 errors. Seed 5 (Eb, 16th) regressed with 2 errors** -- and the
root is NOT the currency axis (all of seeds 1-10 draw 16th; the first 8th seed is 15):
- `physical_leap` bar 24: the drawn cell's spans are octave-placed by the register trajectory at
  D6 (bar 23 end) then C4 (bar 24 figure start) -> a 26-semitone seam leap. The cell's own figure is
  tame; the leap is the trajectory's inter-span octave choice.
- `chord_not_stated` bar 15: the VII quality tone does not land in its slot.

Both are the **open #0329/register-trajectory class**, exposed because the richer pool hands seed 5 a
different 16th cell. The draw picks a cell; the register trajectory is stamped downstream, so the seat
gate cannot see the seam -- fixing it is the "reconcile the register trajectory with the root-anchor
ON PAPER FIRST" work #0329 flagged as reverted, NOT Stage-2 currency scope.

**Operator ruling 2026-08-25: DEFER E010-clean for later.** The register-trajectory + chord-statement
errors on the minority of seeds (16th: seed 5; 8th: seeds 15, 28) are the open #0329 class -- exposed
(16th) and worsened (8th, sparser surface) by the currency work but not caused by its mechanism --
and are carried to **finding 0331** (their own session on the #0329 register-trajectory root). Stage 2
Lever 1 stands as built; the audition uses the error-clean seeds. Sampled error map: 16th 9/10 clean
(seed 5 errs); 8th 3/5 clean (24/27/31/38 clean; 15/28 err). Full fault list for 5/15/28 captured:
seed 5 physical_leap b24 (D6->C4 seam) + chord_not_stated b15; seed 15 chord_not_stated b7 +
voice_crossing b23-24; seed 28 chord_not_stated.

## Minor drift — RESOLVED (2026-08-25, `s/legal-grid-rename`)

Both earlier notes here were WRONG, for the same reason: **there are two `VALID_DURATIONS`**, and
each earlier author reasoned about the wrong one.

- `common.constants_duration.VALID_DURATIONS` — the **note-CARRY** vocabulary, finest **1/32**
  (demisemiquaver reinstated 2026-08-03). `min()` of it was `COMPOSED_GRID`, now **renamed
  `LEGAL_GRID`** (operator 2026-08-25): the finest a Note may legally CARRY (a stamped Bach-final
  ornament), enforced by `score_source._validate`. `COMPOSED_GRID` was a misleading name — it is
  not the compose grid.
- `theory.sg_constants.VALID_DURATIONS` — IS `GENERATOR_DURATIONS` (verified `is` identity), finest
  **1/16**: what the generator may CONSTRUCT. `realize_resolve` imports THIS one, so
  `FINEST_DENOM = 16` — correct. Its comments (which had said "finest engraveable grain (1/16)") are
  fixed to say "finest CONSTRUCTED grain": 1/16 is the construct floor, 1/32 the legal-carry floor.

So the **compose grid is 1/16** (operator ruling holds) and the **legal-carry grid is 1/32**; the old
"`FINEST_DENOM = 32`" note and the "no 1/32 exists" correction were both artefacts of conflating the
two sets. `LEGAL_GRID` rename + the `realize_resolve` comment fix land together on `s/legal-grid-rename`.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
