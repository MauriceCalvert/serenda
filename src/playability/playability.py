"""The Instrumentation-conditioned playability seam (#0075, voice_instrument_model.md S5).

Three jobs, all reaching the instrument through the data model (A006, A003):

1. **The vertical veto.** Given a vertical -- the pitches sounding at one
   offset, grouped by the *physical instrument* (body) carrying them --
   decide whether that body's actuators can hold it: a keyboard's two
   hands within their span and range, a monophonic instrument's single
   breath. For a consort this is vacuous (one monophonic line per
   instrument); for a keyboard it is the two-hands / hand-span check
   chordal texture must obey. It is live: a hand-spanned body is judged by
   `playability_hand_reach` (the woven veto, the close's seat rank, the
   checker's `hand_reach`), and since G3d (2026-10-09) every part riding
   one hand of `keyboard_2` by `playability_part_reach` -- each chord the
   part strikes (a scarlatti grip, the duetto's Device D double) must fit
   that hand (`ActuatorReach.can_hold`), reported as `hand_reach`.

2. **The string-reach geometry consumer** (#0075 residual). Given a
   double / multi-stop on a *bowed string* actuator, decide whether the
   bow can physically reach it: every sounding pitch must be stoppable on
   a distinct string within `max_position` and `finger_reach`, the
   chosen strings must be combinable (a `combinable` pair / chain) within
   `max_gap`, and the count must not exceed `max_simultaneous`. This is
   what distinguishes a viol from a violin (playability.md S4.3); it was
   recorded-but-inert before this -- the veto treated a `strings` actuator
   by `max_simultaneous` alone.

3. **The schema validator.** A falsifiable check over an instrument YAML:
   it rejects a missing/malformed range, a monophonic actuator that
   claims polyphony, a `span` method with no span, a `strings` map with a
   duplicate key, a malformed `max_position` / `finger_reach` / `max_gap`,
   and a `combinable` pair naming an unknown string. The instrument library
   was authored unchecked (playability.md S10); this is the consumer that
   makes the data answerable for itself.

Everything past `range` was inert before this module (playability.md S7);
jobs 2 and 3 retire the last of that inert surface.
"""
from __future__ import annotations

# This module is a facade (M008 size split): the implementation lives in
# cohesive sibling modules in this package; the public names are re-imported
# here so every external caller resolves them from playability.playability unchanged.
from playability.playability_natural_brass import harmonic_veto, natural_harmonics
from playability.playability_reach_model import (
    VALID_REACH_METHODS,
    ActuatorReach,
    InstrumentReach,
)
from playability.playability_schema_loader import (
    load_instrument_data,
    load_instrument_reach,
    validate_instrument_data,
)
from playability.playability_string_geometry import (
    StringGeometry,
    multistop_reachable,
)
from playability.playability_body_reach import (
    body_can_hold,
    voice_compasses,
)
