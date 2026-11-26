"""Register seating and chromatic spelling for rendered entries.

Split out of entry_renderer.py (M008 size): the compass-seating pass
(#0079) and the cross-voice chromatic spelling + Note construction
(v1_3_plan item 4). Both operate on the raw (onset, dur, degree, midi)
lines that _emit_treatment produced, keeping render_entry a thin driver.
"""

from fractions import Fraction

from common.domain import (
    HarmonicGrid,
    Note,
    Scoring,
)
from episode.render_grids import best_octave_shift_into_compass
from theory.grid_harmony import spell_lines

RawByVoice = dict[int, list[tuple[Fraction, Fraction, int, int]]]


def seat_into_compass(
    *,
    raw_by_voice: RawByVoice,
    scoring: Scoring | None,
) -> None:
    """Seat each stated line inside its voice's instrument compass (#0079): a
    transposed development/peroration entry whose planned octaves drive the
    subject off a narrow consort instrument is shifted by whole octaves into
    compass -- the contour and the degrees are preserved (L025), the placement
    moves (D010 prevent, A006). Applied to raw_by_voice so BOTH the emitted
    outer lines AND the interior voice layered against them see the corrected
    register. Gated on `scoring` (the realisation gate calls render_entry
    without it, and the keyboard's wide single-body compass yields a zero
    shift), so both stay byte-identical."""
    if scoring is None:
        return
    compass_of: dict[int, tuple[int, int]] = scoring.voice_compass()
    for voice in list(raw_by_voice):
        items = raw_by_voice[voice]
        shift: int = 12 * best_octave_shift_into_compass(
            pitches=[m for _o, _d, _g, m in items],
            compass=compass_of[voice],
        )
        if shift:
            raw_by_voice[voice] = [
                (o, d, g, m + shift) for o, d, g, m in items
            ]


def spell_to_notes(
    *,
    raw_by_voice: RawByVoice,
    harmonic_grid: HarmonicGrid | None,
    scoring: Scoring | None = None,
) -> list[Note]:
    """Chromatic spelling across ALL voices together (item 4): with a
    grid the voices agree on one mode per slot; without one (the
    pre-grid realisation gate) natural pitches stand. Returns the Notes
    built from the spelled pitches in voice order."""
    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw_by_voice.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    if harmonic_grid is not None:
        spelled_lines: list[list[int]] = spell_lines(
            lines=[
                ([m for _o, _d, _g, m in items],
                 [o for o, _d, _g, _m in items])
                for _voice, items in ordered
            ],
            grid=harmonic_grid,
        )
    else:
        spelled_lines = [
            [m for _o, _d, _g, m in items] for _voice, items in ordered
        ]
    spelled = {
        voice: [(onset, dur, deg, pitch) for (onset, dur, deg, _), pitch in zip(items, pitches, strict=True)]
        for (voice, items), pitches in zip(ordered, spelled_lines, strict=True)
    }
    seat_into_compass(raw_by_voice=spelled, scoring=scoring)
    for voice, items in spelled.items():
        for onset, dur, deg, pitch in items:
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=deg,
            ))
    return notes
