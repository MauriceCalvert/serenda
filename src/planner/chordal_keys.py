"""A KEY CANNOT BE STRUCK WHILE IT IS HELD (toccata.md S6l.14): playability, so HARD (way_of_working.md, Out of the
rut: generators are hard on checker ERRORS and playability).

Bob's BLOCKER on Gm/1005 b20: the top's 32nd run struck E5 twice while track 1 held it, the other hand busy, so the
player must drop the held note and the part vanishes. As a cost (S6l.9) the collision grew rarer but could still win
a trade-off; one player's two parts on one key is no preference.

The parts' notes are the lines' own (`planner.chordal_lines.strike_notes`): a suspension's RESOLUTION attacks a beat
after the strike, and a detached cell's notes fall silent at its cut (S6l.15, Bob on C/1000 b9 and b23: a 4-3 and a
9-8 resolving onto the key the other inner part had struck and still held).
"""
from __future__ import annotations

from planner.chordal_figure import Notes
from planner.chordal_heads import ChordalRequest, Step
from planner.chordal_lines import strike_notes


def struck_held(r: ChordalRequest, *, k: int, step: Step) -> int:
    """The attacks after strike *k* on a key another part is sounding at that moment: the bass line and every upper
    part's notes from the strike, all one player's."""
    s = r.strikes[k]
    parts: list[Notes] = [[(o, d, m) for o, d, m in r.bass_notes if s.onset <= o < s.onset + s.duration]]
    parts += [strike_notes(r, k=k, i=i, step=step) for i in range(len(step.heads))]
    return sum(1 for a, line in enumerate(parts) for o, _d, m in line if o > s.onset
               and any(on <= o < on + d and p == m for b, other in enumerate(parts) if b != a for on, d, p in other))
