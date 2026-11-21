"""An exact planned ground is the only repetition exception exercised here."""

from dataclasses import replace
from fractions import Fraction

import pytest

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece as _check_piece
from common.domain_ground import PlannedGround
from common.domain_note import Note

_BAR = Fraction(3, 4)
_PITCHES = (50, 48, 46, 45)
_GROUND = PlannedGround(voice=1, start=_BAR, period=len(_PITCHES) * _BAR, cycles=4,
                        motif=tuple((index * _BAR, _BAR, pitch) for index, pitch in enumerate(_PITCHES)))


def _notes(*, voice: int, shift: Fraction = Fraction(0)) -> list[Note]:
    return [Note(pitch=pitch, onset=onset + shift, duration=duration, voice=voice, degree=1)
            for onset, duration, pitch in _GROUND.events()]


def _errors(notes: list[Note], ground: PlannedGround | None) -> set[tuple[str, tuple[int, ...]]]:
    return {(fault.kind, fault.voices) for fault in _check_piece(
        notes=sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch)), metre=(3, 4),
        voice_ranges={0: (0, 127), 1: (0, 127)}, pairs=PAIR_DEFAULT, ground=ground
    ) if fault.severity == "error"}


def check_verified_ground_exempts_only_its_reserved_voice_and_window() -> None:
    pedal = _notes(voice=_GROUND.voice)
    assert _errors(pedal, None) == {("literal_repeat", (1,))}
    assert _errors(pedal, _GROUND) == set()
    assert ("literal_repeat", (0,)) in _errors(pedal + _notes(voice=0), _GROUND)
    outside = _notes(voice=1, shift=_GROUND.end - _GROUND.start)
    assert _errors(pedal + outside, _GROUND) == {("literal_repeat", (1,))}


@pytest.mark.parametrize("change", ["pitch", "duration", "onset", "missing", "extra", "boundary", "ornament"])
def check_inexact_ground_fails_closed(change: str) -> None:
    pedal = _notes(voice=_GROUND.voice)
    first = pedal[0]
    quaver = Fraction(1, 8)
    edits = {
        "pitch": [replace(first, pitch=first.pitch + 1)],
        "duration": [replace(first, duration=first.duration - quaver)],
        "onset": [replace(first, onset=first.onset + quaver, duration=first.duration - quaver)],
        "missing": [],
        "extra": [first, replace(first, pitch=first.pitch + 1, grip=True)],
        "boundary": [replace(first, onset=first.onset - quaver)],
        "ornament": [replace(first, ornament="trill")],
    }
    assert ("ground_mismatch", (1,)) in _errors(edits[change] + pedal[1:], _GROUND)
