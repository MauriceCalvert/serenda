"""Ritornello PAD-plateau anti-drone tests (finding #0158, E004/E007).

The PAD plateau motor used to recite ONE chord tone in octave alternation for a
whole harmonic plateau -- a literal (pitch,duration) loop of an octave dyad that
droned for two or three bars (the literal_repeat x16/x24 ruts). #0158 arpeggiates
the recite across the triad so no cell survives three literal copies; the audible
symptom -- a hard literal loop SPANNING three or more bars -- is now absent from
the body. The predicate is falsifiable: a synthetic three-bar octave drone must
still be flagged (E007).
"""

from fractions import Fraction

import grammar.figures.ritornello.figure_registry  # noqa: F401 (registers the figures)
from checker.repetition import find_loops
from common.domain import CadenceSpec, Note
from grammar.render_dispatch import render_segment
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.figures.ritornello.plan_builder import plan_movement

_HOME = "G"
_SEED = 42
_METRE = (4, 4)
_S16 = Fraction(1, 16)
_MULTIBAR = 3  # a drone is a hard loop spanning at least this many bars


def _body_by_voice() -> dict[int, list[Note]]:
    """Render the ritornello body (A + B segments; A' is a pure shifted replay
    of A, so a drone in A would show here) grouped by voice."""
    plan = plan_movement(seed=_SEED, home_key=_HOME, requested=None)
    final = CadenceSpec(bar=plan.total_bars + 2, cadence_type="PAC",  # appended past the body
                        local_key=plan.home_key, suspension=None, bars=2,
                        octaves={})
    grid = build_grid(plan=plan, final_cadence=final)
    notes: list[Note] = []
    for seg in plan.a_segments + plan.b_segments:
        notes.extend(render_segment(seg=seg, grid=grid))
    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    return by_voice


def check_no_multibar_drone_survives() -> None:
    """No voice carries a literal (pitch,duration) hard loop spanning >= 3 bars
    -- the multi-bar PAD octave drone is gone (#0158)."""
    loops = find_loops(by_voice=_body_by_voice(), metre=_METRE, hard=True)
    droning = [w for w in loops if w.end_bar - w.start_bar + 1 >= _MULTIBAR]
    assert not droning, (
        "a multi-bar literal drone survives in the ritornello body: "
        + "; ".join(w.detail for w in droning)
    )


def check_drone_predicate_has_teeth() -> None:
    """A synthetic three-bar octave drone (D5<->D4 every sixteenth) MUST be
    flagged as a multi-bar hard loop -- otherwise the check above proves
    nothing (E007)."""
    drone: list[Note] = [
        Note(pitch=74 if i % 2 == 0 else 62, onset=i * _S16, duration=_S16,
             voice=0, degree=1)
        for i in range(3 * 16)  # three 4/4 bars of sixteenths
    ]
    loops = find_loops(by_voice={0: drone}, metre=_METRE, hard=True)
    assert any(w.end_bar - w.start_bar + 1 >= _MULTIBAR for w in loops), (
        "the drone predicate did not flag a literal three-bar octave drone "
        "-- check_no_multibar_drone_survives is toothless (E007)"
    )
