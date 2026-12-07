# Prelude Subject Spine — the design

**Status: SUPERSEDED -- a historical record of the 2026-08-15 subject-spine design. Operator-ruled
2026-08-15; overtaken four days later.** (Banner added 2026-12-07.) The Phase 5 ruling of 2026-08-19
returned the prelude's figure to the mined path: `data/genres/prelude.yaml` declares
`cell_source: mined` (with `cell_kind: figure` kept for the seat gate), the figure is drawn from the
slice's mined cell vocabulary by `composition_model/device_schedule_cells.draw_cell`, and the prelude
opens on its figure and states no subject. The generator path this document builds on was deleted
with the kopfmotiv engine (128812bf): `subject_generator/spun_cell.py` (`SubjectCellRequest`,
`generate_subject_cell`, `figure_cell_request`) and `subject_generator/countersubject.py` are gone;
the tiling now lives in `src/realizer/spun_cell.py` (`spin_bar_figure`), and the density-first draw
(`_DENSITY_FLOOR_NPB`, `_dense_first`) was replaced by the draw's current ranking. The prelude's
current design lives in `prelude_break_plan.md` (the two-voice contract, the half-bar clock, the
promoted figure pool) and `prelude_voices.md` (the texture presets), with the live choices recorded
in the comments of `data/genres/prelude.yaml`. The ear findings below (dense running cell; variety
from development) still hold.

## The verdict

A motion prelude is built like an **invention**: state a subject, develop it, trade it between two
hands — differing from the invention only in surface idiom (figuration, not overt imitation). So it
rides the invention's existing spine (`form: device_schedule` + the VM realizer + `D.trade`
carrier-swap) and drops everything fugal. A motion prelude is **not** figuration-over-chords; that is
one prelude — BWV 846 — the very type the operator excluded from the ideals (BWV 850/856/860/865).

## What this overturns

`data/genres/prelude.yaml` and `prelude_probe.md` PD-2 declared: *"the prelude opens cold on
figuration and never states a subject."* That premise is TRUE for BWV 846 and FALSE for the motion
preludes the operator chose as ideals — the corpus itself labels their head `subject` (Tier-2:
`subject ×46` in BWV 850, `subject ×23` in BWV 865; the banalyse `motion_preludes` dossiers). The
engine was built on the figuration premise and then pointed at the motion preludes. That mismatch is
the operator's "noodling" and "identical subject despite different seeds."

## The two root causes it fixes

**1. Identical subject across seeds.** The device-schedule prelude drew ONE mined cell
(`device_schedule_cells.draw_cell`, `cell_source: mined`) and tiled it. The 20-piece motion slice
mines only 6 invariant cells — because **14 of the 20 motion preludes are through-composed** (no
invariant cell at all: they develop and break the figure, not tile it). In 4/4, of those 6 cells only
ONE both tiles the bar (the metre gate, now `device_schedule_cell_metre.cell_fits_metre`) and clears the density floor (`_DENSITY_FLOOR_NPB = 16`), so
`_dense_first` floats it to the front deterministically. Every seed drew `[-3,-1,1,-2,2,-1,1]`. The
seeded shuffle was real but had nothing to shuffle.

**2. Uniform sixteenth rhythm.** `subject_generator/spun_cell.py:generate_subject_cell` hardcodes
`_RUNNING` and `_PRELUDE_SPEED = 1/16`, so `theory/rhythm_km_templates.enumerate_km_rhythm_patterns`
takes its `speed` branch (`_running_patterns_at_speed`) and returns only `[1/16]*n` — bypassing the
**curated km rhythm templates** (`data/rhetoric/km_rhythm_templates.yaml`) entirely. This — not "the
generator" — is why the 2026-08-04 rescope found *"every prelude sounds the same, despite rng"*: the
request was for nothing but sixteenths. The rescope misattributed the fault to the generator and
moved the prelude to the mined-cell path; that produced root cause 1 by a different route. The
invention calls the same function, so **it has been forced into uniform sixteenths too.**
(History: the km selector and its template catalogue were retired 2026-09-16, #0419.)

## The design

**Genre change (`data/genres/prelude.yaml`):**

- `cell_source: mined → subject_generator` — a subject, not a tiled figure.
- ~~`idiom: broken_chord → dialogue`~~ — SUPERSEDED 2026-08-16. The `D.trade` carrier-swap is
  indeed the dialogue, but #0306 route A retired the axis rather than re-pointing it: the
  `device_schedule` Form admits **no** idiom, because its ISA stamps the figure family on every
  span itself. `prelude.yaml` now declares `continuous_flow: true` outright instead of inheriting
  it from an idiom label. No behavioural difference — `dialogue` and `broken_chord` are both
  members of `CONTINUOUS_FLOW_IDIOMS`.
- ~~add `subject_length_bars` — a short spinning subject.~~ — SUPERSEDED. The figure became a mined
  cell that fits one bar (Phase 5 ruling 2026-08-19, `device_schedule_cells`), so the key was read by
  nothing on this Form (`DeviceScheduleModel.resolve_knobs` supplies an inert 1); it was removed from
  `prelude.yaml` and `praeludium.yaml` on 2026-09-17.
- keep `schedule_type: motion_preludes` — the motion slice still grounds schedule / length / journey.
- **add none of the fugal knobs** — no `inversion_distances`, `answer_interval`, `stretto`,
  `opening_degree`, `codetta`, `exordium`, `subject_modulates`, `archetype_bias`. Subject only, no
  constraints (operator 2026-08-15).

**"Subject only, no CS."** The second voice comes from the VM carrier-swap companion (the joined
runner+companion tables, `spun_dialogue`), never the fugal `subject_generator/countersubject.py`. The
prelude asks `generate_subject_cell` for a bare subject and lets `D.trade` hand it between the hands.
No answer, no countersubject, no exposition.

**The one real code change — the rhythm fix (the fault the operator named).**
~~`generate_subject_cell` stops hardcoding `_RUNNING`/`_PRELUDE_SPEED` and draws the subject's rhythm
from the curated km templates keyed by `brief.rhythmic_archetype` at `speed=None`.~~

**REFUTED BY EAR, 2026-08-15.** Auditioned and rejected: *"unbearably slow."* A curated template is a
head rhythm for a subject that then SPINS; tiled as a prelude figure it lands as crotchets, and the
piece stops moving. The premise behind this step — that the cell should carry the rhythmic variety —
is the error. **The operator's ruling: the cell is a short DENSE running cell, and rhythmic variety
comes from DEVELOPMENT across the piece, not from a rhythmically-varied cell.** `_PRELUDE_SPEED = 1/16`
stands; what was wrong was never the speed.

The identical-subject fault is real but has a different cause, diagnosed below.

## What this does NOT address (stated so it is not oversold)

- **It gives a real subject; it does not yet develop it well.** `D.trade`'s current "develop" is
  mechanical ascend/descend/state — one shape transposed. A characterful subject *traded* between
  hands is far less wallpaper than a uniform cell tiled, so this is a large step; but the **arc**
  (break-is-form: currency acceleration, register migration, contrapuntal loosening toward a climax)
  is a separate piece with its own spec.
- **It does not fix the anchoring** (the running figure resolving into the prevailing chord rather
  than scaling against a static bass) — separate.
- **Whether it sounds un-noodly is ear-unknown** until composed and heard (E003).

## What landed, 2026-08-15 (ear-approved: seed 1008, 19 bars, cell `(2, 2, -1)`)

Three changes, each with one confirming compose. The unifying finding: **the subject generator was
hard-coupled to fugal genres**, so a prelude asking it for a figure got a fugal head's geometry, a
fugal head's admission gates and a scorer that could not measure pitch.

**1. The invocation CONTRACT (`subject_generator/spun_cell.SubjectCellRequest`).** The caller states
the rhythm geometry and every admission parameter; nothing is inferred from the genre. Two presets:

| | `subject_cell_request` (the invention) | `figure_cell_request` (the prelude) |
|---|---|---|
| note counts | the kopfmotiv ZONE geometry (`min_zone = bl/3`, `km_dur_cap`) | those whose statement DIVIDES the bar |
| required leaps | the tunable (`km_min_characteristic_leaps = 1`; *deleted 2026-09-17, read by nothing*) | **0** |
| sized by | a head sitting in front of two more zones | TILING |

Selected by a new genre field `cell_kind` (default `subject`), because `cell_source` can no longer
discriminate: both device_schedule genres now generate. The subject preset is byte-identical.

*The tiling rule.* A figure is stated whole and repeated across the bar (`realizer.spun_cell.
spin_bar_figure`, last statement truncated at the bar line), so its statement must divide the bar —
the invariant `device_schedule_cell_metre.cell_fits_metre` enforces on the mined pool and the
generator path never had. Since #0507 (operator ruling 2026-09-21) dividing the bar is necessary but
no longer sufficient: the repeat must also fall where that bar's beats fall, so a 3/8 figure may not
tile a 3/4 bar six-and-six down the middle. At 4/4 in
sixteenths that leaves exactly 4 notes; the 3-note cells the zone rule also admitted tiled to
statements at 0, 3/16, 6/16, 9/16, 12/16 plus a stub, contradicting the metre in every bar.

*The leap rule.* Grounded, not tuned: BWV 863's mined figure of this very slice
(`[1,1,-2,1,2,2,-1,-1]`) spans no interval wider than a third, so a mandatory leap refuses a real
Bach motion-prelude figure. A prelude has no fortspinnung or kadenz zone, so the zone geometry that
produced the requirement does not apply either.

**2. `_score_melodic_quality` reads PITCH LEVELS, not wrapped degrees.** Its five pitch-shape
components (span, interval variety, contour changes, characteristic leap, contour alignment) were
measuring `degrees` — wrapped by `% 7`. That representation cannot answer any of their questions: it
capped every span at 6 against a `span_limit` of 9, folded a seventh onto a second, read a DESCENDING
fifth from the tonic as ASCENDING, and — the load-bearing symptom — scored a rising fourth and a
falling fifth IDENTICALLY, because they wrap to the same degrees. The choice between them fell
through to enumeration order, and since `valid_intervals` lists `-4` before `+3`, **every generated
prelude figure opened by dropping a fifth**. 8 seeds out of 8.

No constant changed: `span_limit` was always documented as a diatonic-STEP span and `_max_leap_norm`
as a "raw (unwrapped)" leap, so the formulas were written for pitch levels and handed degrees. The
bug was the argument. Components 6–7 (tonic economy, closing strength) stay on degrees — a scale
degree is the right frame for a harmonic-function question. The dead
`min_characteristic_leap_semitones` argument went with it.

**3. The rosalia agogic lean (`_ARTIC_LAST = 1/8`) is DELETED.** It lengthened each develop
statement's last note, on three counts wrongly: a hardcoded rhythm literal with no corpus behind it
and invisible to L029; a SECOND, undrawn relief mechanism running beside `bar_rhythm_cell`'s
planner-drawn schedule (corpus-measured 5.14% pooled / 2.4% median) at a 100% rate; and it turned a
4/16 statement into 5/16, so it broke the tiling on the MAJORITY of bars (seed 1000's `D.trade` block
develops 12 of 15). Bar 1 went from 13 figure notes at 0, 5/16, 10/16, 15/16 + a stub to **16 notes
opening on beats 1/2/3/4**. What the lean reached for is the drawn relief schedule's job.

**What the ear got.** Dense running sixteenths, thinned on the drawn relief and carrier-swap bars,
32nds at the climax panel, liquidating to the close — variety from development, not from the cell:

```
b1-2=16  b3=9  b4-5=16  b6=7  b7-9=16  b10=10  b11=8  b12=16  b13=8
b14=16  b15=8  b16-17=32  b18=8  b19-20=4  b21=3  b22=1      (seed 1000, figure notes/bar)
```

**Still leapy, and now honestly so.** `-4` survives in 7 of 8 seeds, but on MERIT: from the tonic the
affect's `max_leap_semitones: 5` leaves only `{+1, +2, +3, -4}` legal, and a correctly-measured
span-and-leap reward picks the widest. That is a taste question about what the seven components
should reward — worth having now that the measurement is honest, and NOT a defect.

## Build order (each ear-gated, one confirming compose)

1. ~~Fix `generate_subject_cell`'s rhythm — curated templates.~~ **Refuted by ear** (above).
2. **Re-point the prelude to the subject spine** — DONE, plus the three changes above.
3. **Break-is-form development** — the arc. Its own spec. Now the live next piece: with the cell no
   longer carrying the variety, development is the only thing that can.

## Provenance

Grounds on the `motion_preludes` banalyse (`data/mined/motion_preludes/`, 20-piece slice) and the
`harmonic_journey_spine.md` (always-on spine). Supersedes the figuration premise of
`prelude_probe.md` PD-2 for the motion prelude. Related open work: the identical-subject /
`_dense_first` collapse is retired by step 2 (the prelude leaves the mined-cell path).
