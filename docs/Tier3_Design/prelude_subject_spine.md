# Prelude Subject Spine — the design

**Status: the live design for the motion prelude. Operator-ruled 2026-08-15.**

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
ONE both tiles the bar (`_fits_metre`) and clears the density floor (`_DENSITY_FLOOR_NPB = 16`), so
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

## The design

**Genre change (`data/genres/prelude.yaml`):**

- `cell_source: mined → subject_generator` — a subject, not a tiled figure.
- `idiom: broken_chord → dialogue` — the `D.trade` carrier-swap IS the dialogue (the invention's idiom).
- add `subject_length_bars` — a short spinning subject.
- keep `schedule_type: motion_preludes` — the motion slice still grounds schedule / length / journey.
- **add none of the fugal knobs** — no `inversion_distances`, `answer_interval`, `stretto`,
  `opening_degree`, `codetta`, `exordium`, `subject_modulates`, `archetype_bias`. Subject only, no
  constraints (operator 2026-08-15).

**"Subject only, no CS."** The second voice comes from the VM carrier-swap companion (the joined
runner+companion tables, `spun_dialogue`), never the fugal `subject_generator/countersubject.py`. The
prelude asks `generate_subject_cell` for a bare subject and lets `D.trade` hand it between the hands.
No answer, no countersubject, no exposition.

**The one real code change — the rhythm fix (the fault the operator named).**
`generate_subject_cell` stops hardcoding `_RUNNING`/`_PRELUDE_SPEED` and draws the subject's rhythm
from the curated km templates keyed by `brief.rhythmic_archetype` (the affect's — Zaertlichkeit is
`dotted`) at `speed=None`. The subject gets real rhythmic CHARACTER (dotted weight, lombardic snap,
held-then-run…) and varies per seed across the archetype's ~6 patterns. This fixes both the identical
subject and the uniform sixteenths at once — and it fixes the invention in the same stroke, which is a
**cross-genre change to gate (Bob on both), not to slip in silently.**

## What this does NOT address (stated so it is not oversold)

- **It gives a real subject; it does not yet develop it well.** `D.trade`'s current "develop" is
  mechanical ascend/descend/state — one shape transposed. A characterful subject *traded* between
  hands is far less wallpaper than a uniform cell tiled, so this is a large step; but the **arc**
  (break-is-form: currency acceleration, register migration, contrapuntal loosening toward a climax)
  is a separate piece with its own spec.
- **It does not fix the anchoring** (the running figure resolving into the prevailing chord rather
  than scaling against a static bass) — separate.
- **Whether it sounds un-noodly is ear-unknown** until composed and heard (E003).

## Build order (each ear-gated, one confirming compose)

1. **Fix `generate_subject_cell`'s rhythm** — curated templates keyed by the affect's archetype, not
   forced sixteenths. Gate: prelude AND invention subjects vary in rhythm across seeds; Bob on both.
2. **Re-point the prelude to the subject spine** — `cell_source: subject_generator`, `idiom: dialogue`,
   `subject_length_bars`, no fugal knobs. Gate: composes; subject varies per seed; no CS; length still
   in the motion range.
3. **Break-is-form development** — the arc. Its own spec.

## Provenance

Grounds on the `motion_preludes` banalyse (`data/mined/motion_preludes/`, 20-piece slice) and the
`harmonic_journey_spine.md` (always-on spine). Supersedes the figuration premise of
`prelude_probe.md` PD-2 for the motion prelude. Related open work: the identical-subject /
`_dense_first` collapse is retired by step 2 (the prelude leaves the mined-cell path).
