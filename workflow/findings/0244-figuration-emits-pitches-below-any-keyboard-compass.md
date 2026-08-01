---
id: 0244
slug: figuration-emits-pitches-below-any-keyboard-compass
severity: high
disposition: open
scope: src/figuration/figuration_spun_gesture.py, src/figuration/figuration_spun_seat.py, src/common/range_guard.py
rules: [L003, E007]
blocked_by: []
---

# The spun bass walks off the keyboard: four running semiquavers at MIDI 32-34, and the born-in-compass guard did not fire

L003 is not a soft rule. Compass is "a **hard physical bound at realisation**: an
out-of-compass pitch is excluded outright (R014 Tier 1, born-in-compass)". A pitch below
the lowest key is not a near miss -- it is unplayable.

## Repro

```
python tools/analysis/pin_prelude_cli.py --corpus <canonical.db> --movement 1564 \
    --key Cm --seed 42 --bars 32 --family spun_dialogue --out out.note
```

Four notes in the lower voice sit below C2 (MIDI 36), each a **semiquaver in running
figuration** -- not a held pedal:

| bar | pitch | MIDI | duration |
|---|---|---|---|
| 17 | A♯1 | 34 | 1/16 |
| 19 | A♯1 | 34 | 1/16 |
| 19 | G♯1 | 32 | 1/16 |
| 19 | A♯1 | 34 | 1/16 |

A five-octave harpsichord bottoms out at C2 (MIDI 36) and a four-octave one at F2. These
are below both, and below any baroque pedalboard, played at speed.

Found by ear, blind, by three independent evaluators reading only the notes: *"walks off
the instrument... below the bottom of any baroque manual or pedalboard ever built"*, and
*"precisely the note a short octave lacks"*. Two of the three flagged it without prompting.

## Why it happens (traced, not guessed)

The bars are exactly the carrier-swap region. `spec.lead_role` moves the running figure
from the upper voice to the lower at bar 15 (`figuration_spun_gesture`'s shared register-role
frame, finding #0072), and the pinned cell -- whose reach is a diatonic **-5** at its head
-- is then seated in the bass. The cell is transposed bodily downward with the harmony:
E♭2/C2 at bar 15, B♭1/D2 at bar 17, A♭1/C2 at bar 19. Each step down the falling-fifth
grid takes the figure's lowest note lower, and nothing clamps it.

The module docstring claims the net exists: *"the born-in-compass seat reserves the cell's
reach both ways and the single-exit range guard is the net"*. On this input it reserved the
reach and still emitted MIDI 32, so either the seat's reservation does not cover the
sequenced transposition, or the range guard's bound is not the instrument's compass. Which
of the two is the open question this finding carries; the four notes above are the fixture
either answer must reject.

## Why no checker caught it

`check_piece` reports `physical_leap` but the emitted pitches themselves passed. A law
described as "a hard physical bound at realisation" with a guard that admits MIDI 32 is a
law with no falsifiable checker at the point that matters (E007). The reject fixture this
wants is the run above: a composed piece whose lowest figuration note is below the
consort's stated compass must fail, and must fail at realisation rather than in review.

## Not the same as #0229

#0229 is the spun seat ignoring the planned register *trajectory* -- notes in the wrong
part of a legal compass. This is notes outside the compass entirely. A fix for #0229 that
merely re-seats within the current bounds would leave these four notes exactly where they
are.

## Re-diagnosed 2026-08-01 -- the premise is WRONG, the defect is real, and it is one layer up

Reproduced exactly on the rebuilt corpus (movement 1564 kept its id): four semiquavers in the
lower voice at MIDI 34 / 34 / 32 / 34, bars 17 and 19. The notes are as reported. The
explanation is not.

### The guard did not fail. It answered correctly.

`data/instruments/harpsichord.yaml` declares `left_hand: range: [29, 65]`. **MIDI 29 is F1**,
and 29..89 across the two actuators is the standard five-octave **FF-f'''** French harpsichord.
So G-sharp 1 = 32 is a real key on the declared instrument, `Instrument.in_range` is true, and
`assert_in_range` -- which the spun path does call, at `figuration_spun_gesture:147` and
`figuration_spun_thread:110` -- is right not to fire.

This finding's premise, "a five-octave harpsichord bottoms out at C2 (MIDI 36)", holds for a
C-compass instrument and not for this one. Of the two branches its open question offers, the
answer is therefore the SECOND -- "the range guard's bound is not the instrument's compass" --
except that it IS the instrument's compass, and the compass simply reaches lower than the
finding assumed. **There is no L003 violation here and no missing compass checker.** Anything
built on the compass framing would have been built on sand.

The blind evaluators were not wrong about the music, only about the instrument: three of them
independently heard those notes as too low, and they are.

### The real defect: the seat budgets against the HARD floor where every sibling uses the PLANNING floor

`figuration_spun_seat._fig_seat_window` reserves the cell's down-reach from
`fig_inst.sounding_low` -- the physical bottom key. `Instrument.planning_low()` exists for
exactly this and returns `tessitura_low` where the instrument declares one; the harpsichord's
left hand declares **41**.

That floor is an OPERATOR RULING already recorded in the data, and its comment states this
finding's complaint in advance:

> Planning floor (#v1_5 OD-C ruled F2): the v1.4 tessitura ceiling made wide lines overflow
> DOWNWARD, and **the bass camped at the bottom keys (operator, fifth listening)**. Lines visit
> below F2, they do not live there.

Four running semiquavers at 32-34 is camping, not visiting.

And this is an A007 fork of exactly the shape [#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md)
documents one storey up. `planning_low()` is read by `periodic`, `periodic_arioso`,
`episode_planner_register`, `render_knots_build`, `render_repetition_lines` and
`exordium_span_register` -- and not by the spun seat, which is the same family that alone
ignores `fig_register_target`. The spun seat does not plan its register; it clamps it.

### Why the fix is not a substitution, and why it is ear-gated

Reading `planning_low()` instead of `sounding_low` is one token, and it is wrong to ship as
one token. The reservation is `sounding_low + 2 * (down + cushion)`: two semitones per
DIATONIC step, where a step averages 12/7 = 1.71. For this cell (`down` = 7) it reserves 18
semitones to cover a 12-semitone descent -- six semitones of slack that are harmless on a floor
of 29 and are not on a floor of 41, where the raised seat becomes 59 (B3) against a bass figure
whose target is 52. The bass figure would move up roughly an octave.

So the change moves notes across every spun bass span, and it belongs with #0229 rather than
before it: both are "the spun seat's register is decided by a clamp instead of by a plan", seen
from the floor and from the trajectory. Fixing one without the other re-runs the migration
#0229 already measured and reverted.

### What this finding should now carry

* **Not** a compass checker. The compass is satisfied; a checker there would pass on this
  input and prove nothing (E007).
* The falsifiable property is the PLANNING floor: no *running* figuration note may sit below
  its voice's `planning_low()`, with these four notes as the fixture it must reject. That
  checker cannot be written honestly until the seat is changed to respect the floor, or it
  simply fails on master by design.
* The operator decision it now needs is a single one, shared with #0229: **should the spun seat
  budget against the planning floor and a planned trajectory, at the cost of moving every spun
  bass span up?** That is the ear's call, and #0229 already records that the last attempt at
  the trajectory half migrated faults rather than removing them.

Left OPEN deliberately. The mechanism is now understood and the finding is no longer pointed at
the wrong layer, which is worth more than a compass guard that could never have fired.

## 2026-08-01 -- the planning-floor fix is REFUSED on measurement


The A007 fork closes. figuration_spun_seat._bar_bases read roles.fig_target
directly -- a module constant -- so every bar of every piece was seated at ONE
fixed height with no memory of where the previous bar went. Its four sibling
families (arpeggio, chromatic, bariolage, scalar) all read
figuration_span_frame.fig_register_target; the spun family alone kept a private
answer.

It reads the shared accessor now, and does so where the renderer actually seats
(through voice_base_pos over _fig_seat_window) -- which #0229 measured as the only
one of three arrangements where the plan is authoritative rather than silently
overruled. Continuity ACROSS span boundaries comes free: register_targets is
indexed by ABSOLUTE bar over the whole piece, which is the thing _thread_bar_octave
was trying to fake.

Byte-identical today. With no trajectory stamped, fig_register_target returns
roles.fig_target, so this is the wiring and not the behaviour change. 341
figuration/spun/prelude checks green.

--- #0244's floor: BUILT, MEASURED, REVERTED

Substituting planning_low() for sounding_low in the seat's reservation is the
other half of the re-diagnosis, and it does not survive contact.

The harpsichord's left hand is [29, 65] with tessitura_low 41. Reserving from 41
raises the seat floor to 59 against a bass figure whose target is 52, pushes every
spun bass span up about an octave, and immediately spawns an unprepared
strong-beat dissonance -- way_of_working's FIRST HARD STOP, the coupled-space
signal. Predicted in the #0244 re-diagnosis ("it is not a one-token substitution")
and confirmed on the first run.

Reverted, and the reason is recorded in the code rather than in a commit nobody
will read: the reservation is not where the tessitura belongs. That budget exists
so the cell cannot fall off the KEYBOARD, which is a physical bound. Where the
line LIVES is the target's business.

And the target is the real question. Traced: the seat places the chord root at its
floor (~47) rather than near its 52 target, because voice_base_pos picks the
octave NEAREST the target and 47 is nearer than the next one up; the cell then
reaches ~15 semitones below the root, which lands at 32. Every step is correct by
its own contract. What is wrong is that the target names a height for the ROOT
while the thing that has to sit in the singing band is the cell's whole SPAN.

That is #0229's open question stated precisely, and it is now the only thing
standing between both findings and a fix: what should a spun bass figure's target
mean, and what should it be? It needs the ear, because every answer moves every
spun bass span.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>

## OPERATOR RULING 2026-08-01 -- the target names the cell's SPAN, not its root

**Build the span-centred target.** The register target says where the cell's whole SPAN sits;
the root is seated roughly half the cell's reach above it, rather than being placed nearest the
target itself.

This is the answer to the root cause traced on 2026-08-01: `voice_base_pos` seats the chord
ROOT nearest the target (52), the cell then reaches about 15 semitones below it, and the bottom
lands at 32. Every step is correct by its own contract -- what is wrong is that the target
governs the root while the thing that must sit in the singing band is the span.

Explicitly NOT the two alternatives, and the reasons are measured:

* raising `FIGURATION_LOWER_TARGET_MIDI` moves every bass figure equally regardless of its
  cell's reach, which is the blunt version of the same idea;
* substituting `planning_low()` in `_fig_seat_window` was BUILT and REVERTED -- it lifts the
  seat floor to 59 against a target of 52 and spawns an unprepared strong-beat dissonance.
  The reservation is a physical bound and is not where the tessitura belongs.

Already landed and available to build on: the spun seat now reads the shared per-bar
`fig_register_target` (the A007 fork with its four sibling families is closed), so a trajectory
is read the moment a planner stamps one, continuous across span boundaries by construction.

Ear-gated: it moves every spun bass span. Land it, then audition.
