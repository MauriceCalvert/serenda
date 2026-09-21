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

Build state, stated plainly (#0381, re-verified 2026-09-21). Stage 1 -- this module -- landed and
is ADDITIVE: the pins are computed and validated but not consumed, so a piece composes
byte-identically. Stage 2 then landed the EFFECT WITHOUT THE OBJECT: the spun families re-derive
the same commitment inline as a positional ``state_root`` sort key
(``realizer.spun_support._ranked_support_positions``, passed by ``spun_support``,
``spun_suspension`` and ``spun_leapbass``; ``spun_peer`` spells the same decision a fourth way as
``is_downbeat and fig_is_upper``). So ``plan_root_pins`` has no production caller and the decision
has FIVE homes (L017) -- four in the executor and this dead one -- which is why #0381 is open, under
the operator's 2026-09-15 "wire it, do not retire it" ruling. Stage 5 (``check_chord_stated`` flipping to a throw) is ABANDONED and
``chord_not_stated`` stays a warning.

The wire must run PLANNER -> plan object -> realizer: A009 forbids the executor importing the
planner, so the realizer can never call into this module, and consolidating the other way is
illegal rather than merely undone. The onset rule is the open question -- pinning every slot start
(this module's policy) is NOT what the families do, so wiring as built moves notes and needs the
ear; ``prelude_voices.md`` S1.0 instead carries the per-family onset rule as planner data, which is
note-identical. See #0381 for the two options and what each costs.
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
