---
id: 74
slug: playability-compass-clamps-each-voice-to-its-instrument-range
severity: medium
scope: driver
rules: [A006, L017, D010]
blocked_by: []
disposition: open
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
