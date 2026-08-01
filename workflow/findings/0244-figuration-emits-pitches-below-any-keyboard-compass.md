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
