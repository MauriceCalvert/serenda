---
id: 74
slug: playability-compass-clamps-each-voice-to-its-instrument-range
severity: medium
scope: driver
rules: [A006, L017, D010]
blocked_by: []
disposition: implemented
---

# Playability, compass clamp: gate each voice on its own instrument's range

## Origin

Instrument-library expansion + `docs/Tier2_Architecture/playability.md` §7,
this session (2026-06-23). The data now carries an effortless `range` per
instrument (the recorders, flute, violin, viol, organ, cello, oboe,
bassoon), but the live range gate ignores all of it except the
hardwired harpsichord.

## Current behaviour (the defect)

Two coupled shortcuts in `src/driver.py`:

1. **Scoring is hardwired to the harpsichord** (`harpsichord_scoring`,
   driver.py:95). No other instrument file is ever loaded by the
   pipeline, so the eight new compasses are inert data.
2. **The range gate collapses to a union band.** The driver builds one
   piece-wide band `[min(sounding_low), max(sounding_high)]` across all
   assignments and applies it to *every* voice (driver.py:564-568); the
   checker faults a note only if it leaves that union (piece_checker
   `_check_ranges`).

On a single keyboard the union band is correct — every pitch in it is a
real key, and a hand straying into the other's register is performance
practice (S001). But the moment a voice is scored to a distinct
instrument, the union is a hole: in a recorder or viol *consort* the
band widens to `[lowest_low, highest_high]`, so a soprano-recorder voice
handed a bass-register pitch passes the gate. Unplayable, uncaught.

## Requirement

Gate each voice on the **range of the instrument actually scored to it**
— the effortless compass authored in `data/instruments/*.yaml`. Voices
sharing one instrument (a keyboard's two hands) share that instrument's
full compass (the union is the correct degenerate case there); voices on
distinct instruments each get their own. This is the *lightweight* slice
of playability: a compass clamp, nothing about reach geometry, polyphony,
or leaps (that is #0075).

This presupposes a **scoring source** — the brief (or a scoring file)
naming an instrument per voice — since the driver currently knows only
the harpsichord. Wiring that selection through `data/instruments` (A006:
the gate reaches the instrument through the model, not a hardcode; L017:
the instrument file is the single source of the range) is part of this
finding.

## Repro

`playability.md` §7. `driver.py:564-568` (union band); `harpsichord_scoring`
hardwired. Any non-keyboard scoring would expose the consort-collapse
hole — but none can be expressed today, which is itself the defect.

## Acceptance

Per-voice range derived from the scored instrument; the consort-collapse
hole closed. Falsifiable fixture the validator must reject: two voices on
two different-range instruments, a note legal in voice A's compass but
outside voice B's, assigned to B → a `range` fault. A keyboard piece must
still NOT fault on ordinary hand redistribution (the union case survives).

Related: #0075 (full playability — reach/polyphony/leaps), playability.md
§5 (range = effortless compass), §10 (standing gaps).

## Resolution

The scoring source already existed (Phase 1: `scoring_from_forces` loads
one instrument per voice; the checker's `_check_ranges` is already
per-voice). The defect was purely the driver collapsing every voice to
one piece-wide union band. Closed at the model:

- `Instrument.body` (`common/domain.py`) carries the physical-instrument
  identity: two bindings with the same body are the same physical
  instrument. `harpsichord_scoring` sets both hands to body
  `"harpsichord"`; `_monophonic_instrument` sets each consort voice's
  body to its own name.
- `Scoring.voice_compass()` groups voices by body, unions within each
  body, and gives each voice its body's compass (A006 — through the
  model). The driver gate (`driver.py`) now calls it instead of building
  the global union.

A keyboard is one body, so both hands get the same union compass the old
code produced — the 2-voice corpus is byte-identical (and the `.note`
never consumed `voice_ranges` anyway: the clamp feeds only the fault
dashboard, not the composition). A consort gets N tight gates, closing
the collapse hole.

Falsifiable fixture `tests/playability_compass_test.py`: a soprano
recorder [72,95] / bass recorder [53,76] consort — pitch 55 on the
soprano voice (legal in the union [53,95], a fifth below the soprano
floor) now raises a `range` fault, and the test pins that the *old union*
band leaves it silent (so a regression to the union stops discriminating
and fails the test). The keyboard case asserts the hands share one body
and a right-hand line dipping into left-hand register stays clean.

Verified by compose: keyboard `invention_C_42` unchanged (1 error, the
pre-existing voice_crossing); consort `sinfonia_C_42` now reports 35
`range` faults — all voices below their recorder's floor, the breaches
the union masked. Those are the *generator-prevention* side (D010),
filed as **#0079**; #0074 is the detector and is satisfied. Doc drift
fixed in `playability.md` §7 (the union code block and the "only
harpsichord is loaded" claim, stale since Phase 1) and the new
`voice_instrument_model.md` §5.
