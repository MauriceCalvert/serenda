"""The Instrumentation-conditioned playability seam (#0075, voice_instrument_model.md S5).

Four jobs, all reaching the instrument through the data model (A006, A003):

1. **The vertical veto.** Given a vertical -- the pitches sounding at one
   offset, grouped by the *physical instrument* (body) carrying them --
   decide whether that body's actuators can hold it: a keyboard's two
   hands within their span and range, a monophonic instrument's single
   breath. For a consort this is vacuous (one monophonic line per
   instrument); for a keyboard it is the two-hands / hand-span veto that
   chordal texture (Phase 3) must obey. The engine writes one monophonic
   line per voice today, so nothing triggers it yet -- it is built here,
   once, as the seam Phase 3c wires through the solve.

2. **The string-reach geometry consumer** (#0075 residual). Given a
   double / multi-stop on a *bowed string* actuator, decide whether the
   bow can physically reach it: every sounding pitch must be stoppable on
   a distinct string within `max_position` and `finger_reach`, the
   chosen strings must be combinable (a `combinable` pair / chain) within
   `max_gap`, and the count must not exceed `max_simultaneous`. This is
   what distinguishes a viol from a violin (playability.md S4.3); it was
   recorded-but-inert before this -- the veto treated a `strings` actuator
   by `max_simultaneous` alone.

3. **The per-actuator leap veto** (#0075 residual). The instrument file's
   `actuators[].max_leap` is the *physical* leap ceiling -- what the body
   can reach between two consecutive notes. It is distinct from
   `IntervalVocabulary.max_leap_semitones`, the *stylistic* ceiling from
   the affect (domain.py, playability.md S10). The two come from
   different sources and neither subsumes the other, so BOTH bind: the
   effective ceiling is the stricter (min) of the physical and the
   stylistic -- a leap may exceed neither (playability.md S10, this reading
   confirmed against S10's "must not assume the profile value already
   covers it").

4. **The schema validator.** A falsifiable check over an instrument YAML:
   it rejects a missing/malformed range, a monophonic actuator that
   claims polyphony, a `span` method with no span, a non-positive
   per-actuator `max_leap`, a `strings` map with a duplicate key, a
   malformed `max_position` / `finger_reach` / `max_gap`, and a
   `combinable` pair naming an unknown string. The instrument library was
   authored unchecked (playability.md S10); this is the consumer that
   makes the data answerable for itself.

Everything past `range` was inert before this module (playability.md S7);
jobs 2 and 3 retire the last of that inert surface.
"""
from __future__ import annotations

# This module is a facade (M008 size split): the implementation lives in
# cohesive sibling modules in this package; the public names are re-imported
# here so every external caller resolves them from playability.playability unchanged.
from playability.playability_leap_veto import effective_leap_ceiling, leap_veto
from playability.playability_natural_brass import harmonic_veto, natural_harmonics
from playability.playability_reach_model import (
    VALID_REACH_METHODS,
    ActuatorReach,
    InstrumentReach,
)
from playability.playability_schema_loader import (
    load_instrument_reach,
    validate_instrument_data,
)
from playability.playability_string_geometry import (
    StringGeometry,
    multistop_reachable,
)
from playability.playability_vertical_veto import (
    body_can_hold,
    reach_for_bodies,
    tightest_voice_compass,
    vertical_veto,
    voice_compasses,
)
