# Degree convention: 1-based (tonic=1, leading tone=7)

"""Triple (three-voice) invertible-counterpoint capabilities + seating (design S8).

The 2-voice demo shows the double-counterpoint EXCHANGES and strettos of one pair; the
triple shows the COMBINATIONS of three mutually-invertible lines -- the vertical
re-orderings (permutations) of S / CS1 / CS2 that stay clean. This module measures the
capability (each pair's invertibility profile, and which of the six orderings certify
clean) and seats one ordering for the renderer -- both the .mid demo (subject_demo) and
the lean .yaml (subject_dcp_output) read it, so the demonstration and the recorded
verdict never disagree (one source, as the 2-voice profile is).
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import permutations

from common.constants import PAIR_GATE_HARD_KINDS
from common.domain import GeneratedSubjectPair, Note
from counterpoint.certify import InvertibilityProfile, invertibility_profile
from midi.subject_demo_seat import CS_ANCHOR_OCT, SUBJECT_ANCHOR_OCT, seat_section
from theory.harmony_realise import realise_statement_voices

# Line indices within the triple and their render velocities (subject loudest, the two
# countersubjects at the softer inner/bass level -- matching subject_writer_shared).
_LINE_VELS: dict[int, int] = {0: 72, 1: 58, 2: 50}
PAIR_NAMES: dict[tuple[int, int], str] = {
    (0, 1): "S x CS1", (0, 2): "S x CS2", (1, 2): "CS1 x CS2"}
_VOICE_NAMES: tuple[str, ...] = ("S", "CS1", "CS2")
# Descending seat octaves for the three register positions (top, middle, bottom); a wide
# line is octave-cleared above its neighbour by seat_section, so these are only the start.
_POS_OCT: tuple[int, ...] = (SUBJECT_ANCHOR_OCT + 1, SUBJECT_ANCHOR_OCT, CS_ANCHOR_OCT)
_UNBOUNDED: dict[int, tuple[int, int]] = {0: (0, 127), 1: (0, 127), 2: (0, 127)}


@dataclass(frozen=True)
class TripleCaps:
    """The measured triple: each pair's invertibility profile, and every vertical
    ordering (top-first line indices) whose realised three-voice texture is clean."""
    profiles: dict[tuple[int, int], InvertibilityProfile]
    clean_orders: tuple[tuple[int, ...], ...]


def _lines(pair: GeneratedSubjectPair) -> list[tuple[list[int], list[Fraction], list[int]]]:
    assert pair.cs2_degrees is not None and pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
    return [
        (list(pair.subject_degrees), list(pair.subject_durations), list(pair.subject_pitch_levels)),
        (list(pair.cs1_degrees), list(pair.cs1_durations), list(pair.cs1_pitch_levels)),
        (list(pair.cs2_degrees), list(pair.cs2_durations), list(pair.cs2_pitch_levels)),
    ]


def _pair_profile(pair: GeneratedSubjectPair, hi: int, lo: int) -> InvertibilityProfile:
    """The invertibility profile of the (*hi*, *lo*) line pair, via the 2-voice certifier
    with the two lines cast into the subject/CS1 roles it reads."""
    ln = _lines(pair)
    up, dn = ln[hi], ln[lo]
    cast = replace(
        pair,
        subject_degrees=up[0], subject_durations=up[1], subject_pitch_levels=up[2],
        cs1_degrees=dn[0], cs1_durations=dn[1], cs1_pitch_levels=dn[2],
    )
    return invertibility_profile(cast)


def seated_order(
    pair: GeneratedSubjectPair, order: tuple[int, ...], key: str, metre: tuple[int, int],
) -> list[tuple[Fraction, Fraction, int, int, int]]:
    """One ordering seated: *order* is the line indices top-to-bottom. Returns raw demo
    events (onset, duration, midi, CHANNEL=line index, velocity) so a line keeps its own
    track/velocity in every combination; seat_section octave-clears the stack."""
    ln = _lines(pair)
    voices = [(ln[o][0], ln[o][1], ln[o][2], _POS_OCT[pos]) for pos, o in enumerate(order)]
    notes = realise_statement_voices(voices=voices, key=key, metre=metre)
    raw = [(n.onset, n.duration, n.pitch, order[n.voice], _LINE_VELS[order[n.voice]]) for n in notes]
    _clef, shift = seat_section(raw)
    return [(o, d, p + shift[c], c, v) for (o, d, p, c, v) in raw]


def _order_clean(pair: GeneratedSubjectPair, order: tuple[int, ...], key: str, metre: tuple[int, int]) -> bool:
    """True if the three lines seated in *order* carry no hard fault -- judged, like the
    pair certifier, by the real check_piece. voice = REGISTER position (0 = top) so the
    crossing check reads the stack correctly."""
    from checker.piece_checker import check_piece
    seated = seated_order(pair=pair, order=order, key=key, metre=metre)
    pos_by_line: dict[int, int] = {line: pos for pos, line in enumerate(order)}
    notes = [Note(pitch=p, onset=o, duration=d, voice=pos_by_line[c], degree=1)
             for (o, d, p, c, _v) in seated]
    faults = check_piece(notes=notes, metre=metre, voice_ranges=_UNBOUNDED)
    return not [f for f in faults if f.kind in PAIR_GATE_HARD_KINDS]


def triple_capabilities(pair: GeneratedSubjectPair, key: str, metre: tuple[int, int]) -> TripleCaps:
    """Measure the triple: each pair's invertibility profile and the clean vertical
    orderings (the home order (0,1,2) first when clean, then the rest)."""
    profiles = {(hi, lo): _pair_profile(pair, hi, lo) for (hi, lo) in ((0, 1), (0, 2), (1, 2))}
    orders = [(0, 1, 2)] + [p for p in permutations((0, 1, 2)) if p != (0, 1, 2)]
    clean = tuple(o for o in orders if _order_clean(pair, o, key, metre))
    return TripleCaps(profiles=profiles, clean_orders=clean)


def order_label(order: tuple[int, ...]) -> str:
    """A human label for an ordering, top-to-bottom (e.g. 'CS2 / S / CS1')."""
    return " / ".join(_VOICE_NAMES[o] for o in order)
