---
id: 0330
slug: prelude-single-rhythmic-currency
severity: medium
disposition: open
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

## Minor drift to fold in

`src/planner/realize_resolve.py:21-25` comments still say "the 1/16 floor / finest engraveable grain
(1/16)", but `VALID_DURATIONS` now includes 1/32 (demisemiquaver reinstated 2026-08-03), so
`FINEST_DENOM = 32`. Doc drift — correct in the same commit that touches this area.
