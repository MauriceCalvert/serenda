"""Can ONE player's two hands hold a retrieved final (docs/Tier3_Design/toccata.md S6g.1)?

A close seated as one body (the `keyboard_voices` row) keeps the drawn final's own spacing, and a final reduced to
three or four voices from a richer Bach texture can spread wider than two hands: Gm/1005's close asked a right hand
for A4-E-flat6 (Bob's BLOCKER). So the draw refuses such a final, where it can still walk to another, by the one reach
predicate the checker's `hand_reach` and the weave read (`playability_body_reach.body_can_hold`): at every onset,
the pitches sounding together must be holdable by *reach*'s hands. A whole-octave shift moves every pitch alike, so
the answer holds at any seat (*reach* is the body's whole-compass model, `playability_hand_reach.reach_bodies`). A key
one part holds is no key another part can strike (`_struck_held`): spans alone read it as two notes.
"""
from __future__ import annotations

from playability.playability_body_reach import body_can_hold
from playability.playability_reach_model import InstrumentReach


def holdable(*, lines: tuple, reach: InstrumentReach) -> bool:
    """Whether every onset of *lines* ((onset, duration, midi) per note, top line first) sounds a chord *reach*'s
    hands can hold, and no part strikes a key another part is still holding (module docstring)."""
    notes = [note for line in lines for note in line]
    return not _struck_held(lines) and all(body_can_hold(tuple(sorted(m for o, d, m in notes if o <= t < o + d)), reach)
                                           for t in sorted({o for o, _d, _m in notes}))


def _struck_held(lines: tuple) -> bool:
    """Whether a part ATTACKS a key another part is sounding from before it (toccata.md S6cc: capriccio D/1010 b40, the
    top's run struck F#4 while the alto held it -- [45, 52, 66, 66], which `body_can_hold` reads as two notes a hand
    spans; one player's two parts on one key is no chord, the chordal body's own rule, `planner.chordal_keys`). A
    unison struck together is one key, and passes."""
    for a, line in enumerate(lines):
        for o, _d, m in line:
            if any(on < o < on + d and p == m for b, other in enumerate(lines) if b != a for on, d, p in other):
                return True
    return False
