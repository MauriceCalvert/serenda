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
from playability.playability_body_reach import body_can_hold


def struck_held(r: ChordalRequest, *, k: int, step: Step) -> int:
    """The attacks after strike *k* on a key another part is sounding at that moment: the bass line and every upper
    part's notes from the strike, all one player's."""
    s = r.strikes[k]
    parts: list[Notes] = [_bass(r, k=k, attacking=True)]
    parts += [strike_notes(r, k=k, i=i, step=step) for i in range(len(step.heads))]
    return sum(1 for a, line in enumerate(parts) for o, _d, m in line if o > s.onset
               and any(on <= o < on + d and p == m for b, other in enumerate(parts) if b != a for on, d, p in other))


def strike_holds(r: ChordalRequest, *, k: int, step: Step) -> bool:
    """Whether the hands hold every onset of strike *k*'s notes -- the bass's and every upper part's from the strike --
    not only the struck chord: the 24-seed measurement (plan_execute.md S7.2) found ten bodies dead where every set held
    as struck and the top's line then moved out of the hand holding it with an inner part."""
    s = r.strikes[k]
    parts: list[Notes] = [_bass(r, k=k, attacking=False)]
    parts += [strike_notes(r, k=k, i=i, step=step) for i in range(len(step.heads))]
    onsets = sorted({max(o, s.onset) for line in parts for o, _d, _m in line})
    return all(body_can_hold(tuple(sorted(m for line in parts for o, d, m in line if o <= t < o + d)), r.body.reach)
               for t in onsets)


def _bass(r: ChordalRequest, *, k: int, attacking: bool) -> Notes:
    """The bass's notes ATTACKING inside strike *k* (*attacking*), or SOUNDING in it -- memoised on the request: both
    readers filtered the whole bass line at every strike they read (a capriccio_work profile: 29 million Ticks
    additions, half its time)."""
    key: tuple[int, bool] = (k, attacking)
    if key not in r.bass_spans:
        s = r.strikes[k]
        end = s.onset + s.duration
        r.bass_spans[key] = [(o, d, m) for o, d, m in r.bass_notes
                             if (s.onset <= o < end if attacking else o < end and s.onset < o + d)]
    return r.bass_spans[key]
