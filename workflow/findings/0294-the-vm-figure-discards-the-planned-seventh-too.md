---
id: 0294
slug: the-vm-figure-discards-the-planned-seventh-too
severity: high
disposition: implemented
scope: src/register/chord_ladder_pos.py, src/realizer/realize_ladder.py, src/realizer/realize_broken_chord.py
rules: [D008, A007, D010]
blocked_by: []
---

# The VM's figure discards the planned seventh too, so excising figuration carries the defect across

**#0291 is `wontfix` on the reasoning that "here is the engine being retired". That reasoning holds
only if the destination does not have the same defect. It does.** This finding is the destination's
half; #0291's disposition stays correct for its own scope — nobody should fix the legacy arpeggio
ladder in an engine being retired — and its measurements and abandoned design stand and are cited,
not repeated.

## The mechanism, read end to end

`src/realizer/` contains **two** chord ladders, and the figure uses the one that is not
chord-derived.

| ladder | space | chord-derived | callers |
|---|---|---|---|
| `theory.chord_ladder.chord_tone_ladder` | MIDI | **yes** — `m % 12 in pcs` | `realize_parallel_filter.py:75` (the **companion's** candidate filter), `dialogue_model.py:47`, `spun_thread_figure.py:103` |
| `realizer.realize_ladder.chord_tone_pos` | diatonic position | **no** — `_TRIAD_POS_OFFSETS = (0, 2, 4)` tiled by 7 | `realize_broken_chord.py:31`, `realize_hold.py:27`, `realize_osc_axis.py:24` — **three of the four runner primitives** |

The production chain, all three links:

1. `figuration_span_frame._bar_base_positions` returns `fig_base_pos` — its own docstring,
   *"octave * 7 + root degree - 1"*: the slot's **root degree** in the frame key.
2. `realize_ladder.chord_tone_pos` adds `(0, 2, 4)[rung % 3] + 7 * (rung // 3)` — a diatonic triad,
   tiled octave by octave.
3. `RealizeRoles.pos_midi` is `_skeleton.key_pos_midi(key)`, which returns
   `lambda pos: diatonic_pos_to_midi(pos, root_pc, scale)` — a **pure diatonic scale map of the frame
   key**, capturing only the parsed root pitch-class and the major/minor scale. It never sees the slot.

**`slot.chord_pcs` appears nowhere in that chain.** It appears once in the figure path, at
`realize_contract.py:45`, inside an `assert` over the *already-emitted* midis:

```python
assert all(_is_chord_tone(m, slot) for m in midis), "broken_chord laid a non-chord tone"
```

That is a detector, and **a detector cannot add a tone** (D010 inverted — the guard permits the case
rather than preventing it). On a `dom7` slot the ladder emits root/3rd/5th, all of which are in
`chord_pcs`, so the assertion passes and the seventh is never a candidate.

**This corrects a false row in #0291's archived Resolution table**, which records the VM ladder as
*"derived from `slot.chord_pcs`"* and *"respects the planned chord: yes, by assertion"*. That row
describes `theory.chord_ladder` — genuinely in `src/realizer/`, genuinely chord-derived, and used to
filter the **companion**, not to build the figure. The same split explains the table's "coordinate
systems" claim: the chord-derived ladder is MIDI-space, the figure's is position-space, and both live
in the package.

## Repro

```
tools\compose.cmd --genre prelude --home-key C --seed 1000
```

`chord_not_stated` (`checker/piece_checker_harmony.py:64`, landed `c1802e99`) reports **21 errors**,
the missing tone nearly always the seventh. Route the same spans through the VM (`realizer: vm`) and
the count does not fall, because both ladders are a diatonic triad on the planned root.

**A second, sharper repro exists and has never been run.** Because `pos_midi` applies no chromatic
alteration, a slot whose chord is *not* the diatonic triad on its root — a secondary dominant, a
borrowed quality — should make `realize_contract.py:45` **fire**, not merely emit a subset. It never
has, because the VM has only ever rendered gather spans. Routing a modulating span through the VM
either throws (confirming the ladder is key-derived, not chord-derived) or does not (falsifying this
finding outright). **Run that before writing any code.**

## Why it matters now

The whole argument for "build vm and excise figuration" (operator, 2026-08-07) is that the VM makes
the figure's shape mined rather than authored. The migration's only genre-facing deliverables are the
prelude and the invention — the dances are deferred (operator, same day) — and **the prelude is the
genre this defect was measured on**. So the campaign's headline outcome is to move the prelude onto
the VM and leave its harmony exactly as thin, with `chord_not_stated` reporting the same 21 before and
after.

The cost is also *lower* than when #0291's Q1 was ruled and abandoned. That ruling — convert all four
figure shapes rather than add a fifth — was abandoned because doing it in the legacy engine would
hand-author a chord-derived ladder, a fifth-drop rule and a shape table inside an engine being
retired. In the VM the same conversion is **one ~25-line shared module**, because three of the four
runner primitives already call it.

## What must be settled before any code (the reason this needs its own session)

**The invariant `realize_ladder` states in its own docstring is what a chord-derived ladder breaks.**
The triad *"keeps every adjacent rung a third or wider apart, so a monotonic run is a chord-tone LEAP
run (the `F.arpeggio` predicate) AND osc-clean by construction"*, enforced at
`PIECE_LEAP_MIN_SEMITONES = 3`. In diatonic positions (root 0, 3rd 2, 5th 4, 7th 6, next root 7):

```
triad      (0, 2, 4) -> 7    adjacent gaps 2, 2, 3    every gap a third or wider   OK
drop-fifth (0, 2, 6) -> 7    adjacent gaps 2, 4, 1    the seam is a SECOND         BREAKS
```

**The seam is a property of the chord, not of the coordinate system**: a MIDI-space
`chord_tone_ladder` over a `dom7` has the same 7th-to-root second, so switching ladder
implementations does not dodge it. The question is therefore not "does the spacing cap hold" but
**"what replaces the octave-wrap invariant"** — a monotonic run that steps at the octave is no longer
a chord-tone leap run, and the figure mine's own keep-gates are stated over that predicate.

Two candidates, neither decided here:

- **(a) Skip the seam rung** — the run steps 7th to the 3rd of the next octave (a fourth), never
  restating the octave root. Predicate-safe and osc-clean (a monotonic chain never repeats).
  *Cost:* the ladder stops being a modular tile, so `chord_tone_pos` stops being a pure `rung % n`
  function and the module grows a chord-shape argument.
- **(b) Give the root to the bass** — upper-voice offsets `(2, 4, 6)` (3rd, 5th, 7th) tiling to 9:
  gaps 2, 2, 3, **periodic and predicate-safe with no structural change**. Grounded in the measured
  corpus fact that the root belongs to the lower voice (the bass-root fix, 1.7% to 83.3%), and it
  composes with `chord_not_stated`, which asks only that every slot pitch class sound *somewhere* in
  the span. *Cost:* the upper voice never states the root, which moves every existing prelude, and a
  triad's rung set then differs from a seventh's.

**One ladder or two.** Fixing only `realize_ladder` leaves the legacy engine's
`FIGURATION_CHORD_TONE_LADDER = (0, 2, 4, 7, 9)` with the same defect for as long as any genre is
still on it; fixing both duplicates a musical fact across two modules (A007). A single shared ladder
is the obvious answer and should be argued explicitly rather than assumed — and it is **substrate**,
so it belongs wherever `_emit` / `_skeleton` are promoted to, not inside either engine
(`vm_migration.md` step 3).

## Read first

`workflow/findings/archive/0291-the-broken-chord-figure-discards-the-planned-chord.md`. Its Resolution
records a design worked to the point of prediction and abandoned unbuilt, kept deliberately so it is
not re-derived — including the **Q2 trap**: `_figure_tones` picks mid as the highest tone below the
peak, which on a seventh chord drops the **third**, where the corpus drops the **fifth**. That trap is
in the legacy shape table; the octave seam above is in the VM ladder. They are different traps in
different engines and both stand.

## What is NOT in dispute

#0291's measurements, which are corpus facts about Bach and not about either engine
(`planner_authority_measurements.md` §8.10): the seventh is **sounded**; the dropped tone is the
**fifth** (absent 20.8% of seventh spans against the third's 13.8%, while a triad's fifth is never
absent); and a chord-derived ladder buys the **32.6%** of sevenths reached by leap and none of the
**49.6%** walked into by step.

That last figure bounds this finding honestly: **a ladder fix is a third of the problem.** The rest is
approach, which is the `scale` primitive's and the planner's, not the ladder's.

## Acceptance

- `chord_not_stated` falls on `prelude/C/1000`, and the **residual sits inside the measured drop set**
  — not zero. The checker is stricter than Bach on four-note chords (§8.10 above), so driving it to
  zero would overshoot the corpus it was drawn from. Relaxing the checker is its own ruling.
- The modulating-span repro above is run and reported either way.
- Reject fixtures (E007): a run whose rungs come from the key rather than the chord is **rejected**;
  a run that steps at the octave seam is **rejected** by whichever predicate replaces the invariant.
- Ear-gated. It moves every existing prelude, and under E008 it is judged fresh, not against the
  render it replaces.

## Related

- **#0291** (`wontfix`, archived) — the same defect in the legacy engine. Its disposition stays; its
  Resolution table's VM row is corrected above.
- **#0292** — the VM composes an unmined genre on another slice's mine. Sibling: both are "the VM
  looks data-driven and is not".
- **`docs/Tier3_Design/vm_migration.md`** §4 — the migration architecture this sits at step 1 of, and
  which records that the excision does not substitute for this fix.

## Evidence 2026-08-14 — it is now a HARD COMPOSE FAILURE, not only a fault, and it is coupled to the quality route

The prediction here (and `vm_implementation.md` T9's predictions 2/3) that `realize_contract` fires
under alteration is CONFIRMED, and it fires as a **hard throw that kills the compose**, not a logged
`chord_not_stated` fault. Measured on the landed-through-T9 prelude (worktree off master @6e393fec, no
edits to the prelude path):

```
compose --genre prelude --home-key C --seed 3    -> FAILED
  AssertionError: broken_chord laid a non-chord tone 76 (pc 4) --
  run [76, 79, 64, 67, ...]; slot 'I' in C chord_pcs [0, 3, 7]
```

`chord_pcs [0, 3, 7]` is a **minor** tonic — the quality route (`planner.quality_source`, the chromatic
ceiling, `planner_authority.md` S10.3) drew modal mixture on the I slot, so the chord wants Eb (pc 3).
The position-space ladder + `pos_midi` apply no alteration, so the broken_chord lays E natural (pc 4),
absent from `chord_pcs`, and `realize_contract` throws. **So #0294 and the mixture/quality route are
coupled: every mixture quality the ceiling draws produces an altered chord the VM ladder cannot spell,
and the compose dies.** Prelude seeds 3, 7, 1006 all hard-fail this way; with #0296's Q3 throw it is one
of two pre-existing defects that make the device_schedule prelude non-robust across seeds (~1/3 fail).

This does not change the fix's shape — the ladder must spell chord PITCHES, not diatonic degrees — but
it raises the severity: under the quality route the defect is no longer "the seventh is silently
absent", it is "the piece does not compose".

## Resolution — 2026-08-14 (`s/vmfinish`)

**Fixed by SNAPPING the emitted MIDI to the chord's actual pitch class, not by rebuilding the ladder.**
Post-T3 the ladder was already chord-DERIVED: `register.chord_ladder_pos` reads `slot.chord_pcs` and
picks the right DEGREE (position). Its own docstring named the remaining half exactly -- "the ladder
chooses which chord DEGREE sounds, and `RealizeRoles.pos_midi` then maps that position through a pure
diatonic map of the frame key, applying no accidental." So the only error was the spelling, and the fix
is at the spelling:

- `register.chord_ladder_pos.chord_tone_pos_and_pc` returns the rung's position AND its **actual pitch
  class** (from `chord_pcs`), alongside the unchanged `chord_tone_pos` / `ladder_offsets`.
- `realizer.realize_ladder.chord_tone_midi` maps the position through `pos_midi` (the diatonic map) and
  then **snaps to the nearest MIDI carrying the chord tone's real pitch class** (`_snap_to_pc`). The
  ladder keeps its tones a third or wider apart and the alteration is at most a couple of semitones, so
  the snap lands on the intended tone's real pitch without changing WHICH chord tone sounds.
- `realize_broken_chord._note` (used by both the run and `cadence_arch`) now emits through it.

**BYTE-NEUTRAL, proven.** On a diatonic triad the diatonic pitch already carries the chord's pitch
class, so the snap is a no-op. Prelude/C/1000, prelude/C/1004 and invention/C/1000 are byte-identical
before/after. It **un-crashes the mixture/secondary-dominant seeds** that `realize_contract` was throwing
on: prelude 3/7 and invention 1001 now compose (they were the finding's own "hard compose failure"
evidence). The chromatic-skeleton probe (`chromatic.panel_render`, migrated to the VM the same day) now
renders its minor-key dominants (V/Em `chord_pcs [3,6,11]`, the raised D#) at their true pitch.

**Scope note.** The reached primitive is `broken_chord` (the VM's only runner claimed by
`vm_figure_bars`, via the pedal device + the probe). `realize_hold` and `realize_osc_axis` still map
positions through `pos_midi` directly, but they are DARK (no `vm_figure_bars` family claims them) --
`hold` would carry the same latent miss and should adopt `chord_tone_midi` when a device first claims it;
`osc_axis`'s off-axis notes are INTENTIONALLY non-chord neighbours and must NOT snap. The `assert_gaps`
octave-wrap invariant is untouched -- it was never the bug; the accidental was. E007 fixtures ship in
`chord_ladder_pos_test.py` (the pc is the altered tone, no-op on a triad) and `realize_ladder_test.py`
(the snap moves to the nearest pc, no-op when it matches).
