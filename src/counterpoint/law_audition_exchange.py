"""Consonance in the actual diatonic exchanges of a frozen subject."""
from functools import lru_cache

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain_model_parts import PITCH_CLASSES
from counterpoint.certify import DCP_DISTANCES
from counterpoint.counterpoint_spelling import POS_SCAN_HI, POS_SCAN_LO
from counterpoint.frame import MODE_OCTAVE, MODE_TENTH, MODE_TRIPLE, MODE_TWELFTH, VOICE_COUNTERSUBJECT
from counterpoint.law_audition_counterpoint import consonant_cells
from counterpoint.law_freeze import Seat
from counterpoint.model_grid import GridModel
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

_OCTAVE, _TENTH, _TWELFTH = DCP_DISTANCES
_BY_MODE: dict[str, tuple[int, ...]] = {
    MODE_OCTAVE: (_OCTAVE,), MODE_TENTH: (_TENTH,), MODE_TWELFTH: (_TWELFTH,), MODE_TRIPLE: DCP_DISTANCES,
}


def _consonant_after_exchange(lower: int, upper: int) -> bool:
    return (upper - lower) % PITCH_CLASSES in PIECE_CONSONANT_SEMITONE_CLASSES  # lawcheck: L028 pitch-class fold


@lru_cache(maxsize=None)
def _natural_positions(*, key: str, distance: int, subject_pitch: int) -> tuple[tuple[int], ...]:
    root, mode = parse_key(key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return tuple((pos,) for pos in range(POS_SCAN_LO, POS_SCAN_HI + 1)
                 if _consonant_after_exchange(subject_pitch, diatonic_pos_to_midi(pos + distance, root, scale)))


def _add_exchange(gm: GridModel, distance: int, subjects: tuple[int, ...], keep: frozenset[int]) -> None:
    voice = VOICE_COUNTERSUBJECT
    if distance == _OCTAVE:
        lo, hi = gm.frame.voice_ranges[voice]
        for cell, pitch in enumerate(subjects):
            if cell not in keep:
                continue
            # Octave exchange preserves the countersubject's chromatic spelling.
            allowed = [(p,) for p in range(lo, hi + 1) if _consonant_after_exchange(pitch, p)]
            gm.model.add_allowed_assignments([gm.midi[voice][cell]], allowed)
        return
    for cell, pitch in enumerate(subjects):
        if cell not in keep:
            continue
        # At a tenth or twelfth the shifted degree is natural, as in derived_notes.
        table = _natural_positions(key=gm.frame.key, distance=distance, subject_pitch=pitch)
        gm.model.add_allowed_assignments([gm.pos[voice][cell]], table)


def add_audition_exchanges(gm: GridModel, *, subject: Seat) -> None:
    distances = gm.frame.clean_exchanges or _BY_MODE.get(gm.frame.invertibility, ())
    if not distances:
        return
    assert len(subject.cell_midis) == gm.n_cells, "frozen subject pitches must cover the exchange grid"
    keep = consonant_cells(cells=gm.n_cells, unit=gm.geom.unit, metre=gm.frame.metre)
    for distance in distances:
        _add_exchange(gm, distance, subject.cell_midis, keep)
