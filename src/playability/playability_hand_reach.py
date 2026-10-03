"""HAND REACH on the surface: every moment a keyboard body's two hands cannot hold (lane C, 2026-10-03).

A body that states a `hand_span` (one player holding more than one part per hand: `keyboard_3`, `keyboard_4_hands`) is
judged moment by moment: at every onset of its parts, the pitches they sound together must be holdable by the body's
hands at that span (`playability_body_reach.body_can_hold` at `body_reach(instrument, hand_span)` -- each hand within
its span, its note count and its own range, every assignment of notes to hands tried, so an inner voice takes whichever
hand reaches it, exactly where it reaches). One reading, three readers: the woven veto refuses a block whose surface
has such a moment (`weave.weave_veto`, plan-hard in the search), the close's seat ranks its octaves by it
(`cadence.final_seat.seats_in_order`), and the checker files it as a `hand_reach` WARNING on the final surface
(`checker.piece_checker_hand_reach`), adding the moments one key is struck for two parts.

Measured basis for the four-part keyboard's span (`keyboard_4_hands.yaml`): J. S. Bach's 19 four-voice WTC fugues need
at most an octave in the larger hand at 99% of their onset moments.
"""
import dataclasses
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note, Scoring
from playability.playability_body_reach import body_can_hold, body_reach
from playability.playability_reach_model import InstrumentReach


@dataclass(frozen=True)
class ReachBody:
    """One hand-spanned body: its parts' voice indices and its hands' reach at the stated span."""
    name: str
    voices: tuple[int, ...]
    reach: InstrumentReach


def reach_bodies(scoring: Scoring) -> tuple[ReachBody, ...]:
    """Every body of *scoring*'s formation that states a hand_span, with its instrument's hands at that span (empty
    when the formation states none, or there is no formation)."""
    formation = scoring.formation
    if formation is None:
        return ()
    out: list[ReachBody] = []
    for body in formation.bodies:
        if body.hand_span is None:
            continue
        voices: tuple[int, ...] = tuple(i for i, part in enumerate(formation.parts) if part.body == body.name)
        stems: set[str] = {scoring.assignments[v].stem for v in voices}
        assert len(stems) == 1, (
            f"body {body.name!r} of formation {formation.name!r} is one player, but its parts ride {sorted(stems)}: a "
            f"hand-spanned body plays one instrument -- bind every part of it to that instrument in the consort")
        out.append(ReachBody(name=body.name, voices=voices,
                             reach=_whole_compass(body_reach(instrument=stems.pop(), hand_span=body.hand_span))))
    return tuple(out)


def _whole_compass(reach: InstrumentReach) -> InstrumentReach:
    """*reach* with every hand given the instrument's whole compass: on one player's body a hand's declared range is a
    PLANNING split, not a limit (either hand reaches any key) -- with it the predicate refuses J. S. Bach in 18 of the
    19 four-voice WTC fugues, at the span alone 12 of 19 (the one-round critique, 2026-10-03)."""
    lo: int = min(a.lo for a in reach.actuators)
    hi: int = max(a.hi for a in reach.actuators)
    return dataclasses.replace(reach, actuators=tuple(dataclasses.replace(a, lo=lo, hi=hi) for a in reach.actuators))


def reach_faults(*, notes: list[Note], bodies: tuple[ReachBody, ...], one_key: bool = False,
                 ) -> tuple[tuple[Fraction, str, tuple[int, ...]], ...]:
    """(onset, body, pitches) for every onset of a hand-spanned body's parts at which the pitches its parts sound
    together cannot be held by its two hands (empty == playable); with *one_key* (the checker's reading), also every
    onset one key is struck for two parts (`_one_key_twice`). The woven veto reads the hands only: as a hard veto the
    one-key rule left no minor fugue4 composable (lane C 2026-10-03, one attempt at that wall, recorded)."""
    hits: list[tuple[Fraction, str, tuple[int, ...]]] = []
    for body in bodies:
        own: list[Note] = [n for n in notes if n.voice in body.voices]
        for at in sorted({n.onset for n in own}):
            pitches: tuple[int, ...] = tuple(sorted(n.pitch for n in own if n.onset <= at < n.onset + n.duration))
            if (one_key and _one_key_twice(own=own, at=at)) or not body_can_hold(pitches, body.reach):
                hits.append((at, body.name, pitches))
    return tuple(hits)


def _one_key_twice(*, own: list[Note], at: Fraction) -> bool:
    """One key asked to sound for two parts at *at*: a pitch struck while another note of the body sounds it, or struck
    by two parts together. One player's keyboard has one key per pitch (Bob, 2026-10-03, piece CB: "one part holds a
    note while another strikes the same key ... on one keyboard that can't be done")."""
    struck: list[Note] = [n for n in own if n.onset == at]
    return any(m is not n and m.pitch == n.pitch and m.onset <= at < m.onset + m.duration
               for n in struck for m in own)


def lines_unheld(*, lines: tuple, order: tuple[int, ...], scoring: Scoring) -> Callable[[tuple[int, ...]], int] | None:
    """For a close's lines ((onset, duration, MIDI) per note, top first, seated on the parts *order*): a count of the
    moments the scoring's hand-spanned body cannot hold, given every line's transpose (the close's seat rank,
    cadence.final_seat.seats_in_order); None where no body states a hand_span, so every other close ranks as before."""
    bodies: tuple[ReachBody, ...] = reach_bodies(scoring)
    if not bodies:
        return None

    def count(transposes: tuple[int, ...]) -> int:
        notes: list[Note] = [Note(pitch=midi + t, onset=Fraction(onset), duration=Fraction(dur), voice=voice, degree=1)
                             for line, voice, t in zip(lines, order, transposes) for onset, dur, midi in line]
        return len(reach_faults(notes=notes, bodies=bodies))
    return count
