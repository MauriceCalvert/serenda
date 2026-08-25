"""Emit each harmonic slot's ROOT-STATEMENT commitment -- the per-slot ``RootPin``.

The canonical route to making ``chord_not_stated`` impossible by construction
(docs/Tier3_Design/root_pin.md): the plan commits to a pitch AT AN ONSET, not merely to a
``root_pc`` pitch class the realizer may or may not sound. This module owns the COMMITMENT
step -- one pin per slot, naming the voice that states the root, the onset it anchors on, and
the root pitch class.

Policy (corpus + the bare-octave law):
  * The root is stated by the register-LOW voice (``VoiceLayout.bass``). Over 504 strict-2-voice
    movements / 23,470 windows Bach omits the root 0.00%, and the low voice is the bare-octave-safe
    carrier -- a bass root never doubles an upper chord tone at the octave, so pinning it there is
    always consonant. A bass-led figure already opens on the root; an upper-led figure leaves the
    root to the low companion, which this pin makes an obligation rather than a hope.
  * The anchor onset is the slot's own start -- the point a figuration restarts each chord on.

Stage 1 (this module) is ADDITIVE: the pins are computed and validated but not yet consumed, so a
piece composes byte-identically. The register solve honours them at Stage 2; ``check_chord_stated``
becomes a throwing hygiene assert at Stage 5.
"""
from __future__ import annotations

from common import voice_layout
from common.domain import HarmonicGrid, RootPin, Scoring


def plan_root_pins(*, grid: HarmonicGrid, scoring: Scoring) -> tuple[RootPin, ...]:
    """One ``RootPin`` per slot: the register-low voice states the slot root at the slot onset.

    Deterministic and pure -- integer/Fraction arithmetic over the grid and the scoring, no draw
    (A005). The low voice is fixed once for the piece from the seated layout; the per-slot pin then
    carries that voice, the slot's own onset, and its root pitch class.
    """
    assert grid.slots, (
        "a HarmonicGrid covers the whole piece, so it seats at least one slot; got none -- the "
        "caller handed an empty grid, which is a planner bug upstream"
    )
    bass: int = voice_layout.from_scoring(scoring=scoring).bass
    pins: list[RootPin] = []
    for slot in grid.slots:
        assert slot.root_pc in slot.chord_pcs, (
            f"slot at {slot.start} names root_pc {slot.root_pc} not among its own chord_pcs "
            f"{sorted(slot.chord_pcs)} -- the root must be a chord tone. Fix the planner that "
            f"built the slot (harmonic_planner_resolve); never pin a root the chord does not sound"
        )
        pins.append(RootPin(voice=bass, onset=slot.start, root_pc=slot.root_pc))
    return tuple(pins)
