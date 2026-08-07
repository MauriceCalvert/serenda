---
id: 0291
slug: the-broken-chord-figure-discards-the-planned-chord
severity: high
disposition: wontfix
scope: src/common/constants_figuration.py, src/figuration/figuration_arpeggio.py, src/planner/harmonic_planner_resolve.py
rules: [D008, A002]
blocked_by: []
---

# The broken-chord figure re-derives a triad from the scale and never reads `slot.chord_pcs`

The prelude's figuration renderer takes the **root** from the harmonic grid and rebuilds a chord from
scale position. It never reads the chord the planner planned. So a planned `dom7`, `halfdim7` or
`diminished` is voiced as a diatonic triad, and **the only part of a drawn quality that reaches the
page is its chromatic spelling**.

## The proof is byte-identity, not argument

Measured 2026-08-07, after §18's quality draw was built and proven correct:

* **Seed 1003 draws a seventh on 11 of its 24 chords. Its `.note` is BYTE-IDENTICAL to the run
  before the change.** Not similar — identical.
* Seed 1000 (35 slots, 18 sevenths) differs in **four lines of 343 notes**, and every one is the
  same edit:

  ```
  <  4.5,65,0.25,0,5,3.00,F4        >  4.5,66,0.25,0,5,3.00,F#4
  ```

  An F→F♯ in bar 5 — `raised_natural_pcs` re-deriving an accidental. Nothing else moves.

## The line

`common/constants_figuration.py:118`:

```python
FIGURATION_CHORD_TONE_LADDER: tuple[int, ...] = (0, 2, 4, 7, 9)
```

Those are **diatonic scale-step offsets from the root — 1-3-5-8-10** (root, 3rd, 5th, octave, 10th;
the constant's own comment names indices 2..4 as "5th, octave, 10th"). The arpeggio voices a
three-tone stack by scale position in the local key. **A seventh is offset 6 and is a rung on no
figure shape.**

`grep chord_pcs src/figuration/*.py` returns four hits — two in `arioso_voicing.py`, one in
`figuration_spun_thread.py`, one in `spun_thread_bass.py`. **None is the broken-chord path.**

## What this does and does not overturn

**#0290 said "the planner emits root motion with no quality." That is now false** — the planner
emits 7 qualities and 48.1% sevenths, its profiles differ per seed, and the draw is proven correct.
**#0290's symptom survives anyway**, because the surface is unchanged: the sounding prelude is still
plain triads.

So the defect moved one layer down rather than being fixed, and `planner_authority_specs.md` §18.5's
"no data-model change is required — the plan can already express every quality" is **true and beside
the point**. The plan expresses it; the renderer discards it. This finding is that discard.

It is also a D008 violation read strictly: the renderer is re-deciding harmony the planner already
decided, which is the renderer's own prohibition in `planner_authority.md` §6 — *"the renderer may
not decide … which chord tone is taken"*.

## Repro

```
python tools/compose.py --genre prelude --home-key C --seed 1003 --out <dir>
```

Compare the `.note` against a run with the §18 quality draw disabled. Byte-identical, while the
`.trace` grid shows 11 sevenths.

## Resolution shape — three rulings needed BEFORE any code

The fix is that the broken-chord figure takes its rungs from `slot.chord_pcs` rather than from a
fixed diatonic ladder. It is a **renderer** change, it is **ear-gated**, and **it will move every
existing prelude**. Three questions must be ruled first:

1. **Does the ladder become chord-derived for all four figure shapes, or is a fifth shape added?**
   Converting all four changes every figuration genre at once; adding a shape confines it but leaves
   the same defect in the other four.
2. **What happens to the 1-3-5-8-10 spacing cap when a seventh is a rung?** The cap exists to keep
   the figure top within `PIECE_MAX_SPACING_SEMITONES` of the bass. A seventh changes which tones
   are available at each rung and the cap was authored against triads.
3. **Is a seventh always voiced when planned?** Bach's two-voice textures imply sevenths as often as
   they state them, which is exactly why the slice reads `diminished` where the thick-texture set
   reads `halfdim7` (§8's 96-vs-30 delta). A renderer that voices every planned seventh literally may
   overshoot the corpus it was drawn from.

**RULED 2026-08-07: question 3 is measured FIRST, before questions 1 and 2 are answered at all.**
It is a measurement wearing a design question's clothes, and it is cheap to take and expensive to get
wrong. The measurement: in the 96-movement two-voice slice, when `tHarmony` reads a seventh, **how
often are all four chord tones actually sounding** against how often the seventh is implied by
context or a passing tone? That number decides whether the renderer voices a planned seventh
literally, voices it sometimes, or treats the planned quality as a spelling-and-context instruction
rather than a voicing instruction. Questions 1 and 2 are only answerable once it is known.

**Do not begin on a reading of any of these.** Getting question 3 wrong makes the prelude worse in a
way §18's distribution test cannot see.

### Question 3, ANSWERED 2026-08-07 — voice it; the seventh is a chord member, not an implication

Measured by `tools/mine_seventh_realisation.py` over the same 96 preludes §18's draw table was mined
from — 5,755 seventh spans, 4,036 triad spans as the control, and a 35-movement two-actuator subset.
Full tables and every caveat: `planner_authority_measurements.md` **§8.10**.

| | seventh | third | fifth |
|---|---|---|---|
| present anywhere in the span | 100.0% (forced) | 86.2% | **79.2%** |
| sounding against another tone of its own chord | **91.8%** | 82.8% | 75.8% |
| share of the span's sounding time | .217 | .218 | .187 |
| reached by leap | **32.6%** | 44.6% | 53.2% |
| walked into (passing or neighbour) | **49.6%** | 23.7% | 22.0% |

**The premise of question 3 as written is refuted.** In two voices the seventh is not implied: it
sounds simultaneously against another tone of its own chord in 88.7% of two-actuator seventh spans,
it is in the BASS in 18.1% of them, and it holds as much of the span as the third does. Whether Bach
also *implies* sevenths the identifier read as triads is untested and untestable from this grid —
§8.10 says so explicitly — but the half this question rested on is dead.

**One number is not evidence, and is flagged as such**: "the seventh always sounds" is FORCED by the
identifier (`score` = weighted precision x unweighted recall, so a template whose seventh is silent
loses to its own triad). It is worth stating anyway, because it fixes what the plan MEANS — §18's
table was mined off these labels, so **a drawn `dom7` names a corpus event in which the seventh was
sounded**, and a renderer that discards it is unfaithful to the table it draws from.

**What this hands questions 1 and 2, and what it does not.**

* **Question 2 is answered too, and for free.** The tone Bach drops from a four-note chord is the
  **fifth** — absent in 20.8% of seventh spans against the third's 13.8%, while a triad's fifth is
  never absent. Neither absence is forced by the identifier, so the comparison is a measurement. A
  three-rung figure choosing three of four tones drops the FIFTH; the spacing cap does not have to
  grow a rung to carry a seventh.
* **Question 1 is NOT answered — the measurement narrows it rather than settling it.** Converting the
  ladder to `slot.chord_pcs` buys the **32.6%** of sevenths reached by leap, the ones an arpeggio can
  state. It buys none of the **49.6%** walked into by step, which a fixed scale-step ladder cannot
  express at any rung count. A chord-derived ladder is a real fix to a real defect and is *not* "the
  renderer now voices Bach's sevenths"; claiming the second would be the over-claim this finding was
  written to stop.

The ear gate, and "it will move every existing prelude", stand unchanged.

## Related

- **#0290** — the planner half, done and awaiting commit. Its premise is corrected there.
- `planner_authority_specs.md` §18 — the quality draw, which is necessary and insufficient.

## Resolution

**`wontfix`, operator 2026-08-07.** The defect is real and confirmed. It is not being fixed
*here*, because "here" is the engine being retired.

### What was ruled, and then overtaken

Question 1 was ruled **A** — convert all four figure shapes rather than add a fifth. The design was
worked to the point of prediction and then abandoned unbuilt, on the operator's ruling **"build vm
and excise figuration"** later the same day. The design is recorded below so it is not re-derived.

### Why the engine, not the ladder, is the root

The repo has TWO broken-chord implementations:

| | legacy `src/figuration/` | VM `src/realizer/` |
|---|---|---|
| ladder | scale steps `(0,2,4,7,9)`, hardcoded | derived from `slot.chord_pcs` |
| respects the planned chord | **no — this finding** | **yes, by assertion** |
| modules / statements | 100 / 3,820 | 29 / 634 |
| genres rendered | all 7 | none |

`realize_contract.py:45` is this finding, already solved, in the other engine:

```python
assert all(_is_chord_tone(m, slot) for m in midis), "broken_chord laid a non-chord tone"
```

Fixing the ladder in `src/figuration/` would have hand-authored three things the VM gets from data:
a chord-derived ladder, the fifth-drop rule, and a shape table that already contradicts a mined
`contour: {arch: 50, up: 27, down: 23}` (1,985 arpeggio cells, `data/mined/preludes/figure_recipes.yaml`)
that nobody consulted. That is more of exactly what is broken.

### The design, recorded so it is not re-derived

Should the VM route ever need the legacy shape semantics, or should this be revisited:

* **The coordinate systems are the root.** Legacy works in diatonic positions with spelling deferred
  to `spell_lines`; the VM works in MIDI with a chord-tone contract. That is *why* one can read
  `chord_pcs` and the other structurally cannot.
* **The ladder is derivable in position space** via the existing `chord_degrees_in_frame` — the
  frame-aware sibling of `theory.chord_ladder.chord_tone_ladder`. For a plain diatonic triad it
  derives `(0,2,4,7,9)`, byte-identical to the constant, so **only four-tone chords would have
  moved**; secondary dominants are triads and would not.
* **The four shapes are all "top K / bottom K" rungs** — V0 K=3 reach 10th, V1 K=3 reach 10th,
  V2 K=2 reach 10th, V3 K=2 reach octave — so `peak_indices` could have become `extreme_rungs: int`
  exactly, not approximately. V0 and V3 share a wave; there are only three distinct waves.
* **Q2's fifth-drop needed a second change.** `_figure_tones` picks mid as the highest tone below
  the peak, which on a seventh chord drops the THIRD. §8.10 measured that Bach drops the FIFTH
  (absent 20.8% vs the third's 13.8%). The fix would have contradicted its own measurement without it.

### What stands

Questions 2 and 3 are **measured and keep their value** — they are corpus facts about Bach, not
about this engine, and `planner_authority_measurements.md` §8.10 holds them. The seventh is sounded;
the dropped tone is the fifth. Q1's narrowing stands too: a chord-derived ladder buys the 32.6% of
sevenths reached by leap and none of the 49.6% walked into.

**#0290 is closed `implemented` on its planner scope.** The plan says what Bach's grid says; the
surface does not; the route to the surface is the mined realizer.
