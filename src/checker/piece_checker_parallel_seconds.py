"""PARALLEL SECONDS -- two voices attacking together twice in a row, a second (or its inversion and compounds, a
seventh) apart both times, both moving the same way: the two lines grind in step, a smear the ear hears as one line
rubbing against itself. Bob's BLOCKERs, blind: capriccio D/1010's fugue b58 (A4-G4 against G4-F#4) and C/1002's fugue
b46 (two players stepping down together in seconds in the top register); toccata.md S6cc.

Measured on Bach before it was written (canonical.db, the 19 four-voice WTC fugues, the same rule): median 0 per 100
notes, 13 of the 19 none, the most 0.68 (BWV 862); the D/1010 fugue 0.79. A WARNING (D012): a cost in every
generator's search through `checker.fault_cost`, never a veto -- Bach writes it, rarely. Scoped out of a verbatim
retrieved cadence gesture, as every sibling check is.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import Note

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_harmony import _in_spans
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import _split_by_voice

# A second or a seventh, any compound, as an interval class: the grind in step.
_SECOND_CLASSES: frozenset[int] = frozenset({1, 2, 10, 11})
_PITCH_CLASSES: int = 12
KIND: str = "parallel_seconds"


def parallel_seconds(notes: list[Note],
                     retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = ()) -> list[PieceFault]:
    """Every pair of consecutive common attacks of two voices a second or seventh apart both times, both voices moving
    the same way (module docstring), reported at the second attack."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    voices: list[int] = sorted(by_voice)
    faults: list[PieceFault] = []
    for i, va in enumerate(voices):
        for vb in voices[i + 1:]:
            faults.extend(_pair_faults(va=va, vb=vb, a=by_voice[va], b=by_voice[vb], retrieved_spans=retrieved_spans))
    return faults


def _pair_faults(*, va: int, vb: int, a: list[Note], b: list[Note],
                 retrieved_spans: tuple[tuple[Fraction, Fraction], ...]) -> list[PieceFault]:
    at_a: dict[Fraction, int] = {n.onset: n.pitch for n in a}
    at_b: dict[Fraction, int] = {n.onset: n.pitch for n in b}
    common: list[Fraction] = sorted(set(at_a) & set(at_b))
    faults: list[PieceFault] = []
    for t0, t1 in zip(common, common[1:]):
        x0, y0, x1, y1 = at_a[t0], at_b[t0], at_a[t1], at_b[t1]
        if _in_spans(t1, retrieved_spans) or (x1 - x0) * (y1 - y0) <= 0:
            continue
        if abs(x0 - y0) % _PITCH_CLASSES in _SECOND_CLASSES and abs(x1 - y1) % _PITCH_CLASSES in _SECOND_CLASSES:  # lawcheck: L028 ic
            faults.append(PieceFault(
                kind=KIND, onset=t1, voices=(va, vb),
                detail=(f"{midi(x0)}/{midi(y0)} -> {midi(x1)}/{midi(y1)}: two voices move together a second (or "
                        f"seventh) apart into another (Bach: median 0 per 100 notes in the four-voice WTC fugues)"),
            ))
    return faults
