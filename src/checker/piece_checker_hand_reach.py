"""`hand_reach`: a moment one player's two hands cannot hold, read on the final surface (lane C, 2026-10-03).

The same reading the woven veto refuses blocks by (`playability.playability_hand_reach.reach_faults`, plan-hard in the
search), filed on the composed piece so a path the veto does not see -- the final cadence, the interior stamps -- is
reported too. A WARNING, never a gate: the body's stated span (12 on `keyboard_4_hands`) is J. S. Bach's p99, and he
exceeds it in 12 of his 19 four-voice WTC fugues (0.36% of their moments), so an error tier would refuse him; the
search keeps the composed surface inside the span by construction. It also reports a key struck for two parts (one
part striking a key another holds, or two striking it together), which the search does not refuse (as a hard veto it
left no minor fugue4 composable). Empty for every formation stating no hand_span.
"""
from common.domain import Note
from playability.playability_hand_reach import ReachBody, reach_faults

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_render import at

KIND: str = "hand_reach"
SEVERITY: str = "warning"


def hand_reach_faults(*, notes: list[Note], metre: tuple[int, int], bodies: tuple[ReachBody, ...]) -> list[PieceFault]:
    """One `hand_reach` warning per moment a hand-spanned body's two hands cannot hold (module docstring)."""
    return [PieceFault(kind=KIND, onset=onset, severity=SEVERITY,
                       voices=tuple(sorted({n.voice for n in notes if n.voice in _voices(bodies, body)
                                            and n.onset <= onset < n.onset + n.duration})),
                       detail=(f"at {at(onset=onset, metre=metre)} the {body} body sounds {list(pitches)}, which its two "
                               f"hands cannot hold at their span (playability_hand_reach)"))
            for onset, body, pitches in reach_faults(notes=notes, bodies=bodies, one_key=True)]


def _voices(bodies: tuple[ReachBody, ...], name: str) -> tuple[int, ...]:
    return next(b.voices for b in bodies if b.name == name)
