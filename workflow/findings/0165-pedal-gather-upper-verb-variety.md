---
id: 0165
slug: pedal-gather-upper-verb-variety
severity: low
disposition: implemented
scope: src/figuration/figuration_pedal.py, data/grammars/device_schedule/base_recipes.yaml
rules: [A003, D003]
blocked_by: []
---

# The pedal gather realises arpeggio only; the mined upper-verb distribution (arpeggio + scale) is not honoured

The device-schedule VM (device_schedule_executor.md S4/S10) has the `pedal` device DRAW its
upper verb from `expands` per bar, and the mined distribution is roughly
`{V.arpeggio ~60, V.scale ~40}`. But the shipped pedal renderer (`figuration_pedal._render_pedal_span`)
realises the **arpeggio family only** — it builds a continuous arpeggio figure over the drone/walk
bass and has no per-bar scale variant. So drawing `V.scale` and labelling a gather bar with it
would be a D003 lie (the trace would claim a verb the renderer never realised).

To stay honest this pass, `D.pedal.expands` ships as `{V.arpeggio: 100}` (S13), so the draw always
yields the realisable verb and the trace tells the truth. The consequence: every pedal gather is an
arpeggio figure; the mined scale-flavoured gathers do not occur, so the gather has less surface
variety than the corpus shows.

## Repro

Compose any fortspinnung whose walk contains `D.pedal` (e.g. seed 1000, C): every `b17-19` gather
bar realises `V.arpeggio -> pedal` in the `.trace`; no `V.scale` gather is ever produced, though
the mined pedal upper-verb distribution is ~40% scale.

## Fix (deferred)

Wire a per-bar upper figure-family switch into `figuration_pedal`: when the drawn upper verb is
`V.scale`, realise a stepwise run (the `scalar` family's figure) over the pedal instead of the
arpeggio, keeping the parallel-clean drone/walk bass. Then restore `D.pedal.expands` to the mined
`{V.arpeggio: ~60, V.scale: ~40}` and the `verb_schedule.bar_verbs` pedal branch to a real per-bar
draw (`draw_verb`). The draw mechanism already exists and is tested; only the renderer branch is
missing.

## Skipped 2026-07-19 (overnight run) -- a figuration feature build with a parallel follow-on risk + taste gate

Skipped: this is a genuine FEATURE build (a new scale-family gather figure) whose acceptance is a pure
taste question (does the scale gather sound good, does it add real variety), and whose implementation
carries a coupled D013 follow-on-fault risk -- both of which put it past what an unattended run should
land.

The build is well-scoped (the finding is right that the draw machinery exists and only the renderer
branch is missing): add a `V.scale` branch to `figuration_pedal._render_pedal_span` that realises a
stepwise diatonic run over the drone/walk bass, then restore `D.pedal.expands` to `{V.arpeggio:~60,
V.scale:~40}` and the pedal `bar_verbs` branch to a real per-bar `draw_verb`. But a descending diatonic
scale over a WALKING bass is exactly the configuration that breeds parallel octaves/fifths at common
offsets (D013) -- the arpeggio branch is parallel-clean by its chord-tone construction; a scale run is
not, and keeping it "parallel-clean" (the finding's own requirement) is the hard part, a coupled-space
problem in the same family as #0163/#0172. So the likely course is: build -> compose -> hit a
`parallel_perfect` (the first follow-on fault, a way_of_working hard stop) -> and even if clean, the
"is the scale gather musical / more varied" verdict is TASTE, which Bob's correctness floor does not
settle. High risk of whack-a-mole for a surface-variety enhancement (not a fault). Left open for an
operator-audited feature session; when built it needs a D013 reject fixture on the scale-over-pedal
vertical.

## 2026-08-01 -- the parallel risk this finding calls "the hard part" DISSOLVES, and the build is bigger than it reads

Two things established by tracing the renderer, both of which change how the next attempt
should start.

### The D013 parallel risk applies to the WALK bars only, and the scale need not go there

The 2026-07-19 skip note says the likely course is "build -> compose -> hit a
`parallel_perfect` (the first follow-on fault, a way_of_working hard stop)", because "a
descending diatonic scale over a WALKING bass is exactly the configuration that breeds parallel
octaves/fifths at common offsets".

That is true of the walk bars and **false of the drone bars**, which are the majority of a
pedal span. On a drone bar the bass is a HELD or re-struck pedal -- one pitch, oblique against
anything above it -- and `is_parallel_perfect_pair` excludes oblique motion outright
(`da == 0 or db == 0`). A scale run over a held pedal cannot make a parallel perfect. It is
parallel-clean by construction, in exactly the way this finding credits the arpeggio branch
with being.

So the scale variant should be a **drone-bar** figure, and the walk bars keep the arpeggio.
That is not a workaround: it is the musical distinction as well -- over a standing bass the
upper voice may run freely; over a moving one it must be steered. The predicted follow-on fault
is avoided by construction rather than by luck, which is the only way way_of_working permits
avoiding it.

### But the build is not "only the renderer branch is missing"

This finding says "The draw mechanism already exists and is tested; only the renderer branch is
missing." The renderer branch is more than a branch. `_figure_tones` returns exactly THREE tone
positions -- `[close, mid, peak]` -- and `_bar_figure_notes` does not tile them: it cycles a
ROLE WAVE (`FIGURATION_FIGURE_ROLE_WAVE`) whose values index those three, then forces the bar to
open on role 2 (the peak) and close on role 0 (the anchor), which is what keeps the
imperfect-endpoint seam invariant D013 depends on.

A scale is a variable-length stepwise run, so it cannot be expressed as three role-indexed
tones. It needs its own note builder beside `_bar_figure_notes`, one that keeps the same two
invariants the wave exists to hold: open on the peak, close on the anchor, both imperfect
against the bass. That is a real module, not a branch -- which is why this stayed low priority,
and it is worth knowing before someone budgets an hour for it.

### What the next attempt should do

1. Build `_scale_tones` + a stepwise bar builder that runs peak -> anchor diatonically, keeping
   the imperfect endpoints.
2. Wire it on DRONE bars only; assert the walk bars still take the arpeggio.
3. Restore `D.pedal.expands` to the mined `{V.arpeggio: ~60, V.scale: ~40}` and the
   `verb_schedule.bar_verbs` pedal branch to a real `draw_verb`.
4. Ship the D013 reject fixture this finding asks for -- but note it must be a scale over a
   MOVING bass, since that is the only configuration where a parallel is reachable.

Still ear-gated on whether the scale gather is musically better; that part is unchanged.

## OPERATOR RULING 2026-08-01 -- GREENLIT to build

The operator has approved building this. It changes notes, so it is auditioned AFTER landing,
not before: build it canonically, verify against the checker (Bob's correctness floor), commit,
and flag it for the ear.

## Resolution -- 2026-08-01: the cascade is BUILT, drone-only, and the predicted parallel never came

`figuration_pedal` realises both surfaces now. A drone bar drawn into the span's
`pedal_scale_bars` runs a stepwise diatonic CASCADE -- the run from the bar's peak down to
its anchor, restarting on the peak whenever it reaches the bottom, tiled across the SAME
attack budget the arpeggio branch would have taken -- instead of cycling the three-tone
stack. Real output, `wtc_prelude` G seed 1000 bar 33, upper voice:

```
before   G5 B4 G5 B5 G5 B4 G5 B4 ...      three pitches
after    A5 G5 F#5 E5 D5 C5 B4 ...        a scale
```

* `src/figuration/figuration_pedal_scale.py` -- the cascade bar builder. It keeps the two
  invariants the role wave exists to hold (OPEN on the peak, CLOSE on the anchor), so the
  bar seam and the span->cadence seam stay imperfect and D013 is satisfied by the same
  construction as before. A peak and anchor too close to run asserts and names the planner
  as the fix rather than degenerating into a two-note oscillation labelled "scale" (D003).
* `src/composition_model/pedal_surface.py` -- the planner draw at the mined ~40% share, per
  candidate bar, shared by both planners that lay pedal spans (A005/A007). WALK bars and a
  span's FIRST bar are never candidates.
* `FigurationSpec.pedal_scale_bars` carries it; empty is the byte-identical all-arpeggio path.

### The parallel risk this finding called "the hard part" did not materialise, as re-diagnosed

The 2026-07-19 skip note predicted "build -> compose -> hit a `parallel_perfect` (the first
follow-on fault, a way_of_working hard stop)". Measured over 54 pieces (three genres, six
keys, three seeds): **hard faults unchanged, 23 for `prelude_fortspinnung` + `wtc_prelude`
and 27 for the `pedal` genre, exactly the baseline in both.** No follow-on fault of any
kind. The re-diagnosis was right that the risk lives on the WALK bars, and the cascade never
goes there.

That claim is now a pair of fixtures rather than an argument
(`tests/pedal_scale_cascade_test.py`), and the pair is the point: one runs the cascade
against a bass descending with it and asserts the shared D013 authority DOES report faults
-- the danger is real -- and the other runs the same cascade over a held drone and asserts
it reports none. Either alone would prove nothing.

### `D.pedal.expands` is NOT restored, and the reason has changed

This finding's step 3 says to restore the mined `{V.arpeggio ~60, V.scale ~40}` once the
renderer branch exists. It cannot be, and the blocker is no longer the one recorded here: a
DEVICE pedal span is not rendered by `figuration_pedal` at all. `realize_plan.vm_figure_bars`
routes every `figure_family == "pedal"` span to the recipe-driven VM (`realizer/realize_span`),
which realises `F.arpeggio` only. Drawing `F.scale` there would still be the D003 lie this
finding was filed to avoid.

So the mined distribution is realisable on the LEGACY pedal path (the `pedal` idiom and the
prelude arch's GATHER/PEDAL phases, which is where the surface poverty was actually heard)
and blocked on the VM path until the VM grows the same branch. `base_recipes.yaml` records
that in place of its now-stale claim that "the shipped pedal renderer realises the arpeggio
family only". That VM branch is the remaining work and belongs to the realizer, not here.

**Ear-gated as filed**: whether the cascade is musically better than the broken chord is the
operator's call, and it changes notes in every pedal-bearing piece.
