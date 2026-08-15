---
id: 0244
slug: figuration-emits-pitches-below-any-keyboard-compass
severity: high
disposition: superseded
scope: src/realizer/spun_gesture.py, src/realizer/spun_seat.py, src/common/range_guard.py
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

## 2026-08-01 -- the span-centred target is BUILT, MEASURED and REFUSED BY THE EAR

The operator's ruling was built exactly as written: `_span_centre_lift` in
`figuration_spun_seat` seated the chord root half the cell's net diatonic reach above the
register target, so the target named the SPAN's centre rather than the root's height. Half a
diatonic step of net reach is 12/14 of a semitone, rounded to the nearest, antisymmetric in
the reach; on the reported cell (`up` 0, `down` 7) that is a lift of 6 semitones.

A second cut followed it, because the seat alone does not reach the notes: `rotation_anchors`
ranks its chord-tone anchors by nearness to the seated root and takes three, so whenever the
register ABOVE the root is full it opens statements a diatonic fifth and seventh BELOW it,
each carrying the cell's whole down-reach. Preferring the anchors whose statement stays inside
the voice's planned band -- an ORDERING, never a filter, thinning to two rather than starving
-- is what actually moved the reported notes.

**The numbers were good.** Over 36 pieces (`prelude_fortspinnung` + `wtc_prelude`, six keys,
three seeds, mechanical):

| | master | span-centred seat | + rotation band |
|---|---|---|---|
| running v1 notes below `planning_low` (41) | 220 | 142 | **8** |
| running v0 notes above `planning_high` (84) | 26 | 21 | **17** |
| lowest v1 pitch anywhere | 29 | 29 | **33** |
| hard faults | 23 | 23 | **23** |

On this finding's own repro (movement 1564, Cm, seed 42, 32 bars, `spun_dialogue`) the four
semiquavers at MIDI 32/34 became **none below 36**, and the lower voice's range went 32..62 ->
39..62. No follow-on faults, no crashes, 36/36 composing.

**And the blind ear rejected it, twice, in the same terms.** Bob, given unlabelled A/B pairs
and told only that the readings differ in where the lines sit:

> the section has no foundation ... nothing sounds below A2 ... the running figure has moved
> down only about a seventh from where the right hand was playing it, and overlaps the
> register it just left. The exchange barely reads as an exchange.

and, on the piece where he did prefer the raised reading (for an unrelated fault in the
alternative), the same complaint unprompted:

> the left-hand floor is A2 and never goes lower ... the exchange is precisely the section in
> which the subject has arrived in the bass; that is the one place the bass register is
> non-negotiable.

He named the opening's own bass -- B1 (35), D2, E2, F2 (41) -- as the foundation the raised
reading throws away. **That is below this finding's proposed planning floor**, and it is the
register he says the transferred subject must state. In his second pass the diagnosis is
explicit: the carrier swap is invertible counterpoint, and it must invert at the DOUBLE
octave so the figure's lowest note per bar is the real harmonic bass. Seated a span-centre
above its target it inverts at the seventh, lands in the tenor, and every sonority in the
section is rootless.

Reverted. Both cuts. The seat and the rotation are back at master.

### What this settles, and what it leaves

* **The planning floor is refused for the spun bass, by BOTH routes.** Substituting
  `planning_low()` in the reservation was refused on measurement (an unprepared dissonance);
  reaching the same height through the TARGET composes cleanly and is refused on the ear. A
  running bass figure lives in the bass. `_fig_seat_window`'s docstring said the opposite --
  it described the reverted experiment as if it had shipped -- and now records both refusals.
* **The four notes are a DRIFT, not a height.** This finding's own trace says so: E♭2/C2 at
  bar 15, B♭1/D2 at bar 17, A♭1/C2 at bar 19 -- the seat follows the chord root down the
  falling-fifths circle and never re-octaves. Nothing that sets one height for the whole span
  can fix a drift; raising the height just moves the drift up and costs the bass function.
* **The remaining mechanism is [#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md)'s
  fix-direction item 2, still unbuilt: a planner-stamped per-bar register trajectory.** The
  accessor is wired (`fig_register_target`, absolute-bar indexed, continuous across span
  boundaries) and NOTHING stamps one, so it returns the module constant every time. A
  trajectory can say "this span opens in the bass and re-octaves at bar 17" -- which is the
  only shape that answers a drift without moving the span's home.

### One thing DID land, and the ear asked for it

Blind, on the master reading, Bob found the mirror defect one voice up: over a bass-led figure
the slow line had only to clear the figure's bar-extreme by a semitone (L004), so it sat a
tone or a semitone above thirty-two re-articulations a bar -- "the two parts stop being two
things", "a shape you can see and cannot hear". `figuration_spun_seat._BASS_LED_SUPPORT_LIFT`
already declares the intent ("clear of the low figure -- not hugging just above it"), but the
seat only AIMS and the note is chosen in `figuration_spun_support`, which never asked.

A minor sixth of clearance is now a ranking term there, below consonance and never a filter.
The interval is the ear's own boundary read off the A/B: 1, 2 and 5 semitones rejected, 8
accepted without comment. An octave was tried first and refused on the same evidence -- it
lifts lines that were already clear, breaking a descending sequence at its seam and spending
the piece's ceiling mid-episode. 6 of 36 pieces move, all bass-led spans, hard faults
unchanged at 23, and the piece whose descent Bob preferred is byte-identical.

## 2026-08-02 -- the trajectory is BUILT and this finding's own repro is UNCHANGED

[#0229](0229-spun-seat-ignores-the-planned-register-trajectory.md)'s last route -- the planner-
stamped per-bar register trajectory this finding said was "the only shape that answers a drift
without moving the span's home" -- is built and shipped. Run against this finding's repro
(movement 1564, Cm, seed 42, 32 bars, `spun_dialogue`) it changes nothing:

```
bar 17  A#1  midi 34  1/16   bar 19  A#1 34 / G#1 32 / A#1 34
lower voice range 32..62
```

Byte-identical to the reported reading. Across the wider sweep the same mechanism does move the
population -- running notes below MIDI 41 go 84 -> 63 over 36 pieces and the lowest running note
31 -> 33 -- but not these four notes, and the reason is measurable rather than mysterious.

### Why a trajectory cannot answer this drift after all

The drift this finding traced is a descent of about five semitones below the bass figure's home
as the seat follows the chord root down the falling-fifths circle. **That excursion is INSIDE any
leash wide enough to offer a choice at all.** The trajectory's rule is "take the octave nearest
the previous bar's, among those within the leash of home", so where the drift stays inside the
leash, continuity actively PRESERVES it -- correctly, by its own contract. The only rule that
would pull those bars back up is "take the octave nearest home", which is the argmin already
shipped.

The measurement behind that (874 spun bars, 36 pieces, the engine's own seat window): two seats
fall inside the +-7 leash on 15.2% of bars, exactly one on 66.7%, and none on 18.1% where the
compass decides outright. There is not enough freedom in the octave grid to re-octave a
five-semitone drift, because five semitones is not an octave.

Which is the same wall from the other side: this finding's own note that the four notes are "a
DRIFT, not a height" is right, and the drift is a WITHIN-OCTAVE motion. A register target owns
only the octave. Measured over the same sweep, our within-octave residual is 3.31 semitones a bar
against Bach's 2.25, and the seat's median per-bar move is 5.00 semitones at every leash setting
AND under a globally optimal, unleashed octave choice -- because 5 semitones is the falling-fifths
root motion itself.

**So this finding now joins #0229 in pointing at [#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md):**
the register is the HARMONIC PLAN's root motion. Our roots move by a fifth on 66% of bars
against Bach's 19% (`vHarmony`, one root per bar), and a root-anchored figure's per-bar register
move IS that motion folded into the octave -- which predicts both sides' measured register with
no free parameters. The falling-fifths circle this finding traced under bar 19 is therefore not
the seat following the harmony down; it is the harmony itself, and it is not reachable from a
register target.

Stays **open**, now with its last proposed mechanism built and measured rather than pending. Note
for whoever takes it next: Bob named this piece's own opening bass -- B1 (35), D2, E2, F2 -- as
the foundation the raised reading threw away, and Bach's WTC preludes put 165 running notes below
MIDI 41 with a lowest of 35. A running baroque bass genuinely visits this register. The complaint
is that these four notes CAMP there at speed, which is a question about the line's shape, not
about a floor.

## Resolution — SUPERSEDED by #0265 (2026-08-14)

Closed `superseded`. This finding proved its own premise false in stages: there is no L003
compass defect (MIDI 32 = G♯1 is a real key on the declared `[29, 65]` harpsichord left hand,
so `assert_in_range` at `src/realizer/spun_gesture.py` correctly does not fire), and every
register cure — the planning floor, the span-centred target, the per-bar trajectory — was
BUILT, MEASURED, and REFUSED (by the ear or as byte-identical). The finding's own final trace
lands the residual cause squarely on the **harmonic plan's fifth-heavy root motion** (roots
move by a fifth on 66% of bars vs Bach's 19%): the four low semiquavers are a within-octave
DRIFT down the falling-fifths circle, not a height a register target can answer.

That cause is [#0265](0265-register-gap-is-the-harmonic-plans-root-motion-not-the-figures-anchor.md),
which is itself now **implemented** — the descending-fifths cursor was excised by the
harmonic-grammar campaign and emitted fifth motion fell from 0.657 to 0.166 (on Bach's
marginals). The register drift this finding chased is resolved at its source there.

**Fixture carried forward to #0265:** movement 1564, Cm, seed 42, 32 bars, `spun_dialogue`,
bars 17/19 at MIDI 32/34 — the reject case for the root-motion rate. Note the repro command
in this finding (`tools/analysis/pin_prelude_cli.py`) no longer exists; any re-check runs
through the VM `device_schedule` route.

Scope paths corrected to their post-migration homes (`figuration/figuration_spun_*.py` →
`realizer/spun_*.py`); `range_guard.py` unchanged. No code work remains — the compass framing
was refused and the residual is closed elsewhere.
