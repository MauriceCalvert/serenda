"""Shared rest gap-fill (notation_output.md S2.6, S3.9).

A rest adds no sound; it makes an already-present silence legible. Per bar
per voice, uncovered spans become rest `NotatedNote`s split to beat-revealing
rest values (rhythm_split, stricter rest tables); a fully silent bar becomes
ONE whole-bar rest (the writers render it as the centred whole-rest glyph).
Runs in `score_source` BEFORE the resolver so both backends consume identical
rests (A007) -- never inside a backend.
"""

from fractions import Fraction

from output.bar_geometry import BarGeometry
from output.rhythm_split import split_span
from output.score_types import NotatedNote


def _voice_cover(notes: list[NotatedNote]) -> list[tuple[Fraction, Fraction]]:
    """Merged sounding intervals of one voice; rejects partial overlaps."""
    spans: list[tuple[Fraction, Fraction]] = sorted(
        {(n.onset, n.onset + n.duration) for n in notes}
    )
    out: list[tuple[Fraction, Fraction]] = []
    for start, end in spans:
        if out and start < out[-1][1]:
            assert (start, end) == out[-1] or start >= out[-1][1], (
                f"voice {notes[0].voice}: sounding spans overlap at {start} -- "
                f"same-voice notes must abut or coincide exactly (a chord); "
                f"fix the generator"
            )
        if out and start == out[-1][1]:
            out[-1] = (out[-1][0], end)
        else:
            out.append((start, end))
    return out


def _bar_gaps(
    cover: list[tuple[Fraction, Fraction]],
    bar_start: Fraction,
    bar_end: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Uncovered spans of [bar_start, bar_end)."""
    gaps: list[tuple[Fraction, Fraction]] = []
    cursor: Fraction = bar_start
    for start, end in cover:
        if end <= bar_start or start >= bar_end:
            continue
        if start > cursor:
            gaps.append((cursor, min(start, bar_end)))
        cursor = max(cursor, min(end, bar_end))
    if cursor < bar_end:
        gaps.append((cursor, bar_end))
    return gaps


def _rest(onset: Fraction, duration: Fraction, bar: int, voice: int) -> NotatedNote:
    return NotatedNote(
        onset=onset, duration=duration, bar=bar, voice=voice, is_rest=True,
        midi=-1, letter="", alter=0, octave=0, tie_start=False, tie_stop=False,
    )


def fill_rests(
    *,
    notes: tuple[NotatedNote, ...],
    voices: tuple[int, ...],
    geometry: BarGeometry,
) -> tuple[NotatedNote, ...]:
    """Rest `NotatedNote`s covering every silence of every scored voice."""
    by_voice: dict[int, list[NotatedNote]] = {v: [] for v in voices}
    for n in notes:
        assert n.voice in by_voice, (
            f"note at onset {n.onset} carries unscored voice {n.voice}; "
            f"scored voices are {sorted(voices)}"
        )
        by_voice[n.voice].append(n)
    rests: list[NotatedNote] = []
    for voice in voices:
        cover = _voice_cover(by_voice[voice]) if by_voice[voice] else []
        for bar in range(geometry.first_bar, geometry.total_bars + 1):
            bar_start: Fraction = geometry.bar_start(bar)
            bar_end: Fraction = bar_start + geometry.bar_length_of(bar)
            for gap_start, gap_end in _bar_gaps(cover, bar_start, bar_end):
                if (gap_start, gap_end) == (bar_start, bar_end):
                    rests.append(_rest(gap_start, gap_end - gap_start, bar, voice))
                    continue  # whole-bar rest: one centred glyph (S3.9)
                cursor: Fraction = gap_start
                for piece in split_span(
                    offset_in_bar=geometry.offset_in_bar(gap_start),
                    duration=gap_end - gap_start,
                    metre=geometry.metre, attacked=False, is_rest=True,
                ):
                    rests.append(_rest(cursor, piece, bar, voice))
                    cursor += piece
    return tuple(rests)
