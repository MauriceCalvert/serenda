---
id: 372
slug: render-surface-opt-in-cannot-be-taken
severity: medium
disposition: wontfix
scope: surface.surface_render
rules: []
blocked_by: []
---

# The surface algebra's opt-in cannot be taken: `render_surface` asserts a head and an AriosoPlan no production planner draws

**PRECONDITION HALF FIXED 2026-09-21 (see `## Resolution`); the finding stays OPEN because the
blanket assertion was never the dance's blocker.** Read `## What the operator must decide`.

## Problem

The surface algebra has exactly one production entry. `PeriodicModel.render_model_body` hands a
figuration span to `render_surface` when the genre declares a `surface:` block
(`src/composition_model/periodic.py:335`). `render_surface` then asserted, before any family dispatch:

```python
assert variant is not None and variant.head_name and spec.arioso_plan is not None, (...)
```

No production planner satisfies either half:

- `PeriodicModel` builds the only production `GaitVariant` (`periodic.py:268-275`) without
  `head_name`, which defaults to `""` (`src/common/domain_plan.py:208`). The comment above that
  default already says so: the planner that drew the head fields was deleted under
  vm_implementation.md D3, and every dance leaves them empty.
- Nothing in `src/` assigns `arioso_plan=`. The only spec carrying both fields is built by hand in
  `tests/surface_fixtures.py` (`head_name="sic"`, `arioso_plan=plan`).

The producer of both was `src/composition_model/periodic_arioso.py`, deleted with the D3 excision
(`eef62753`, 2026-08-07). So the first `surface:` block on any periodic genre raised AssertionError
before a note is rendered, whichever recipe it declared -- the assert preceded the register dispatch.

The surface tests could not see this: they inject exactly the two fields production never sets, so
`surface_render_test` exercised an input the planner cannot produce.

## Which families actually read the head and the plan (read from source, 2026-09-21)

The fix sketch named this as the first step. Every entry of every family table, read:

| family | entry | reads the head | reads the `AriosoPlan` |
|---|---|---|---|
| register | `keyboard_4voice`, `two_voice`, `continuo` | no | no |
| rhythm | `cantabile` | no | **yes** (`arioso_rhythm` indexes `plan.bar_class`) |
| rhythm | `dotted_compound`, `bourree`, `gavotte`, `sarabande` | no | no (`plan=None` on the signature) |
| deployment | `voice_led_cantabile` | **yes** (`arioso_fill` sprays its intervals) | **yes** (per-bar class) |
| accompaniment | `pulsing_triad`, `bass_line`, `continuo_realize` | no | no |
| voicing | `voice_led_veto` | no | no |

So the blanket precondition was wrong for **four of the five families**. And, separately, it was
never what stopped a dance.

## The measurement that matters: tightening the assertion does NOT make the opt-in takeable

`DEPLOY` has exactly ONE entry, `voice_led_cantabile`, and it sings a planner-drawn head. Every recipe
must name a deployment, so after the precondition correction a dance's `surface:` block is still
refused -- now by `voice_led_cantabile`, naming the missing draw, instead of by a blanket assert four
families never earned. Two further facts from the same read:

- **The dance's own designed deployment was never registered.** `surface_algebra.md` §7.4's table
  (line 210) gives the minuet `sequence_head`, wrapping `melody_fill.fill_line`. `fill_line` still
  exists at `src/surface/melody_fill.py:91` and **has no caller anywhere** -- it takes
  `goals: list[GoalNote]`, produced by the melody-core arch planner that D3 deleted. Registering it
  is not a wrapper; it is that planner's replacement.
- **`voice_led_cantabile` is bound to the ARIOSO rhythm classes, not to any rhythm.** `arioso_fill`
  yields 2 pitches for a `sustain` bar and 3 for a `sigh`, matching `_BAR_PATTERNS` by construction;
  over a dance cell (6 onsets for a bourree statement) the emit `zip` silently dropped the rest of the
  bar. That is an L030 degrade, and this finding's own repro recipe (`bourree` +
  `voice_led_cantabile`) would have hit it the moment a head existed. Now asserted.

## Repro

Static, read from the code; the precondition half is now covered by four rejection fixtures in
`tests/surface_render_test.py` (no head / no plan / a named head with no shape / an arioso class over
a mismatched rhythm). To see the remaining refusal, add a `surface:` block to a periodic genre, e.g.
`data/genres/bourree.yaml`:

```yaml
surface:
  register:       two_voice
  rhythm:         bourree
  deployment:     voice_led_cantabile
  accompaniment:  bass_line
  voicing:        voice_led_veto
```

then `.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 1000 --out <dir>`.
Prediction: AssertionError from `voice_led_cantabile`, naming the undrawn head (D020) -- not from the
dispatch, and not a truncated bar.

## Fix sketch -- not settled

Establish first which recipe families actually READ the head and the plan. Then either the periodic
planner draws them for a surface span -- and a dance's head must come from a legitimate source (D020
names the subject generator for thematic material) -- or `render_surface` requires them only for the
families that consume them. Not a default head: that is a fallback.

**Both halves were needed, not either one.** The second is done; the first is the decision below.

## What the goal requires that this fix does not address

Making the `surface:` opt-in **takeable by a dance** requires a lead-line producer a dance can use and
a planner that draws its material. Correcting the precondition only moves the refusal from the
dispatch to the one deployment primitive that demands arioso material: it creates no such producer, it
does not decide where a dance's head comes from, and it changes no note in any genre today (nothing in
`data/genres/` declares `surface:`).

## What the operator must decide

Which of these a dance's lead line is. It is a musical decision, ear-gated, and it is the dance
unshelving's first question, not a patch:

1. **A head-derived line.** Then the periodic planner must draw a head for a surface span, and D020
   says it comes from the subject generator (`pair: GeneratedSubjectPair` already reaches
   `PeriodicModel.build_spans`). This also demands a deployment that fits a DANCE rhythm --
   `voice_led_cantabile` fits arioso classes only (above) -- i.e. `sequence_head` rebuilt, including
   the arch `goals` its `fill_line` needs.
2. **A line that is not head-derived.** Then a new deployment primitive is the work, and what seats
   its contour is the design question.

A default head is not on the list: it is a fallback, and this finding's own sketch refuses it.

Until he rules, the dormant tables stay dormant and honest: the refusal names the missing draw.

## Provenance

Found 2026-09-15 by the `workflow/todo.md` triage that followed the 2026-09-14 uncompleted-work
survey. The survey's three surface entries stopped at "unreached in production" and did not notice the
path would throw if reached. Measured and half-fixed 2026-09-21 on `s/f0372-surface`.

## What landed first: the precondition half (s/f0372-surface, superseded by the ruling below)

This section was written while the finding was still open and asked for a ruling. The ruling
came, and it is the `## Resolution` below -- this half is the code that had already landed, kept
for the record. **The finding is CLOSED; nothing here is outstanding.**

A precondition belongs to the primitive that READS the input.

- `src/surface/surface_render.py` asserts nothing about the head or the plan. `_head_seed` builds the
  `GestureSeed` only when the planner named a head, returns `None` otherwise, and never invents one; a
  NAMED head carrying no intervals is refused at that mint point.
- `src/surface/surface_deploy.py` -- `voice_led_cantabile` asserts its own head and plan, naming D020
  and the missing draw.
- `src/surface/surface_rhythm.py` -- `cantabile`'s plan assert is now the only one in the rhythm
  family and says so; the four plan-free rhythms are type-hinted `plan: AriosoPlan | None = None`
  (`surface_dance.py` likewise).
- `src/surface/arioso_fill.py` -- the empty-head `+1` fallback in `_head_step` is deleted (a default
  head in miniature) in favour of an entry assert; and a bar whose class yields a different pitch
  count from its rhythm's onsets now refuses instead of letting `zip` truncate the bar (L030).
- Four rejection fixtures in `tests/surface_render_test.py`; docs updated in the same commit
  (`surface_algebra.md`, `arioso_prelude.md`, `continuo_realization.md`, `src/surface/_readme.md`,
  `workflow/todo.md`).

No compose was run and none was warranted: no file in `data/genres/` declares a `surface:` block, so
`brief.surface` is `None` for all 19 genres and `render_model_body` never reaches `render_surface`.
The change cannot move a note in any genre.

## Resolution -- the dances stay shelved, so this stays shelved (operator ruling, 2026-09-21)

No code. Two rulings he had already given answer this one between them: the dance genres are
shelved, and this machinery is revived only when they are.

The drain parked it asking a real question -- what a dance's lead line IS, a head-derived line
drawn from the subject generator or a new deployment primitive with its own contour source -- but
that is the dance unshelving's FIRST question, not a patch to take now. Nothing that plays today
touches this code, and nothing sounds different either way.

Deleting the dormant code was also refused: 18 files that nothing can reach cost nothing to keep,
the dance work would rebuild them from the design doc anyway, and he had already declined this
keep-or-delete call once.

**Re-open this only in the same breath as the dances.** The tune-source question re-asks itself
then, with the design doc beside it.

## The question answered for one genre (operator ruling, 2026-10-09)

The surface algebra was revived for the `scarlatti` genre without unshelving the dances (`docs/Tier3_Design/scarlatti_genre.md` S4 G3). For that genre the lead line is HEAD-DERIVED (option 1 above): `PeriodicModel.generate_pair` draws a subject from the subject source when the genre's surface deployment sings a head (D020), its Kopfmotiv rides the `GaitVariant`, and `sequence_head` is registered -- `melody_fill.fill_line` rebuilt around a measured figure plan (`planner.figure_plan`), its goals the gait's arch anchors. Measured first (S2.7): the right hand restates a figure at once in half its bars, twice Bach's rate. The finding stays closed; a dance's own `surface:` block still waits on the unshelving.
