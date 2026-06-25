---
id: 75
slug: playability-full-reach-polyphony-leap-model-unenforced
severity: low
scope: checker
rules: [A003, A006, D010, D011]
blocked_by: [74]
disposition: implemented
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

## Partial delivery (Phase 2b, 2026-06-23)

The Phase-3-enabling slice landed in `src/forces/playability.py`:

- **The vertical veto** — `vertical_veto` / `body_can_hold`: given a
  vertical grouped by physical body, brute-force whether the body's
  actuators can hold it (keyboard span + range + `max_simultaneous`,
  monophonic polyphony). This is the Forces-conditioned hook the chordal
  solve (Phase 3c) calls. Consumes `range`, `span`, `max_simultaneous`.
- **The schema validator** — `validate_instrument_data`: rejects a
  malformed/missing range, a `span` method with no span, a monophonic
  actuator claiming polyphony, a duplicate actuator name, a `combinable`
  pair naming an unknown string. Runs over the whole shipped library in
  `tests/forces_playability_test.py` (and rejects five malformed
  fixtures).

Fixtures shipped (the ones this finding named): a chord on a monophonic
recorder → veto; a `span` breach on a keyboard hand → veto; a malformed
instrument file → schema reject.

## Residual (still open, low priority)

Not consumed, and not needed for keyboard chordal texture (Phase 3):

- **The viol/violin string-reach *geometry*** — `combinable` as a
  reachability map, `max_position`, `finger_reach`, `max_gap`. The veto
  treats a `strings` actuator by `max_simultaneous` only; the fret
  geometry stays recorded-but-unenforced (no chordal string texture
  exists). The validator does check its *shape*. Owed fixture: an
  unreachable double-stop on the viol.
- **`actuators[].max_leap`** — still unread; the enforced leap ceiling is
  `InstrumentProfile.max_leap` (brief/affect). Wiring the per-actuator
  value raises a "which wins" design question (do not conflate — §10);
  deferred until a texture needs it. Owed fixture: a per-actuator leap
  breach.

## Acceptance

Every inert field has a consumer, each shipped with a fixture it must
reject: an unreachable double-stop on the viol, a chord on a monophonic
recorder, a `span` breach on a keyboard hand, a per-actuator leap breach,
and a malformed instrument file. A validator that has never failed proves
nothing (CLAUDE.md testing rule). **The recorder/keyboard/malformed three
are delivered (Phase 2b); the viol double-stop and per-actuator leap are
the residual above.**

Related: #0074, playability.md §7 (implementation status), §10 (gaps),
voice_instrument_model.md §5.

## Resolution

Implemented 2026-06-25 on `drain-0075-playability-residual`. The two
residual consumers are built in `src/forces/playability.py`; both are
voice-agnostic (D011), reach the instrument through the data model (A003 /
A006), and ship with the falsifiable fixtures they must reject
(`tests/forces_playability_test.py`). Byte-identical to the composed
corpus: no `src/` engine module imports `forces.playability`, so the live
pipeline never fires these checks — the engraved-`.note` guard passes
unchanged (`byte_identity_guard_test.py`, `-k "not sinfonia"`: 5 passed).

**1. String-reach geometry consumer (`multistop_reachable`).** A
double/multi-stop is reachable iff every sounding pitch is stoppable on a
*distinct* string within `max_position` / `finger_reach` (`StringGeometry.
stoppable_on`: a stopped pitch is `open + position_shift + finger_offset`,
`0 <= position_shift <= max_position`, `finger_offset in finger_reach`),
and the chosen strings form a **contiguous `combinable` run** within
`max_gap` (ordered by string index, each consecutive pair combinable and
gap <= max_gap — so the viol's three-string chord D2-G2-C3 is legal even
though the outer pair is not, while a wide non-adjacent pair is not). The
geometry is loaded onto `ActuatorReach.geometry` and feeds through
`can_hold` -> `body_can_hold` -> `vertical_veto`. Owed fixture, REJECTED:
an unreachable double-stop on the viol — two distinct pitches (39, 41)
that lie in the D2 string's band alone, so they can only be stopped on the
same string and the bow cannot sound both (`check_viol_unreachable_double_
stop_is_rejected`, plus the wide-non-combinable and body-level
`vertical_veto` variants).

**2. Per-actuator `max_leap` consumer (`leap_veto` /
`effective_leap_ceiling`).** The "which wins" question of §10 is resolved
**both bind**: the per-instrument PHYSICAL ceiling (`actuators[].max_leap`)
and the brief/affect STYLISTIC ceiling (`InstrumentProfile.max_leap`) come
from independent sources and neither subsumes the other, so the effective
ceiling is the stricter (`min`). Confirmed against §10, which only warns
"must not assume the profile value already covers it" and decrees no
precedence — `min` is the canonical reading consistent with that warning
(a leap may exceed neither). §10 is updated to record the resolution. The
per-actuator value is loaded onto `ActuatorReach.max_leap` (it was dropped
before). Owed fixture, REJECTED: a per-actuator leap breach — a
14-semitone leap on the viol bow exceeds the physical ceiling (12) even
when the stylistic ceiling (24) would allow it (`check_per_actuator_leap_
breach_is_rejected`), with the dual (`check_stylistic_leap_breach_is_
rejected_even_within_physical`) proving the stylistic side binds too.

**Schema shape checks added** (a consumer must answer for its data): the
validator now rejects a missing/non-positive per-actuator `max_leap`, a
missing/negative `max_position`, a `finger_reach` that is empty or omits
`0`, a non-positive `max_gap`, and a `combinable` pair naming the same
string twice — each with its own rejecting fixture.

Test result: `forces_playability_test.py` 29 passed (was 13). The
pre-existing toy fixtures were brought up to the stricter schema (they now
carry `max_leap` and the geometry fields). `workflow/tools/validate.py`:
clean.
