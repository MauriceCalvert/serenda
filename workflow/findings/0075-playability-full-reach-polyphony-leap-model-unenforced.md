---
id: 75
slug: playability-full-reach-polyphony-leap-model-unenforced
severity: low
scope: checker
rules: [A003, A006, D010, D011]
blocked_by: [74]
disposition: open
---

# Playability, full model: the reach / polyphony / leap schema is inert

## Origin

`docs/Tier2_Architecture/playability.md` §7 and §10, this session
(2026-06-23). The instrument schema is richer than the engine consumes;
everything past the bare `range` is declared intent with no consumer.

## Current behaviour (the defect)

A grep for `finger_reach`, `combinable`, `max_position`, `max_gap`,
`max_simultaneous`, and the reach methods (`strings`/`span`/`monophonic`)
finds no consumer in `src/`. So none of this is enforced:

- **The entire `reach` block** — string/fret geometry, keyboard span,
  the `combinable` double/multi-stop map, `max_position`, `max_gap`. No
  reachability is evaluated. An unplayable double-stop or out-of-position
  stop on the viol/cello/violin would ship.
- **`max_simultaneous`** — polyphony per actuator is never checked.
  Nothing stops a `monophonic` recorder being handed a chord, or a viol a
  four-note stop.
- **`actuators[].max_leap`** — never read. (The enforced leap ceiling is
  `InstrumentProfile.max_leap`, resolved from the brief/affect, a separate
  path; the per-instrument actuator value is dead. The two share a name —
  do not conflate.)
- **No schema validator.** Nothing in `tests/` enumerates
  `data/instruments/` or rejects a malformed file (a missing `range`, a
  `strings` map with a duplicate key, a `combinable` pair naming an
  unknown string).

## Requirement

A playability evaluator that, given a passage (or a chord) and an
instrument, decides reachability from the reach model — `combinable` +
`max_simultaneous` for string/keyboard chords, `span` for a keyboard
hand, per-actuator `max_leap`, string position via `max_position` /
`finger_reach`. Plus a falsifiable schema validator for the instrument
YAMLs. Each currently-inert field gets a consumer (A003: the reach rules
are data that must be read) reached through the instrument model (A006),
voice-agnostically (D011), with the guard detecting and the generator
preventing (D010).

## Why low priority

The reach geometry and polyphony cap only bite a *polyphonic* instrument
emitting a chord — and the engine writes one monophonic line per voice,
so there is nothing to fail on today. And nothing is performed on a real
instrument. This is recorded so the gap between schema and engine is not
silent, not because it blocks anything now.

## Relationship to #0074

The compass clamp (#0074) is the `range` slice of this full model; do it
first (it carries the real near-term value). This finding extends that
gate with the reach/polyphony/leap dimensions and the schema validator.

## Acceptance

Every inert field has a consumer, each shipped with a fixture it must
reject: an unreachable double-stop on the viol, a chord on a monophonic
recorder, a `span` breach on a keyboard hand, a per-actuator leap breach,
and a malformed instrument file. A validator that has never failed proves
nothing (CLAUDE.md testing rule).

Related: #0074, playability.md §7 (implementation status), §10 (gaps).
