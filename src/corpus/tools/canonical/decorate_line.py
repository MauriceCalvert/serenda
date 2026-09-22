"""Per-note melodic + metric + home-key-degree decoration (`tNoteDeco`).

Ported from the retired `analysis/decoration/line.py`. Two changes, both forced by the
canonical schema: lines are grouped by the `(track, channel)` STREAM rather than by the
excised voice, and every note now carries `mel_doubt`.

Within each actuator's stream (ordered by offset): `mel_interval` = directed semitones to
the next same-stream note, `contour` up/down/same, `leap_or_step` (step iff |interval| <= 2).
`beat_strength`/`on_beat` from the note's position within its bar and the metre in effect
there. `degree`/`inflection`/`pitch_class` are relative to the catalogue HOME key (local
key is Tier 2). Pure + deterministic.

`mel_doubt` is emitted BESIDE the melodic fields rather than replacing them (operator
ruling 2026-07-30: decorate everything, flag the doubt). The withholding happens at the
read edge, where a consumer must pick a policy -- see `decorate_read`.
"""
from __future__ import annotations

from common.constants import LEAP_OR_STEP_SEMITONES

from dataclasses import dataclass
from fractions import Fraction

from corpus.tools.canonical.decorate_music import beat_strength, degree
from corpus.tools.canonical.decorate_rows import DecoRow, by_stream, melodic_doubt
from corpus.tools.canonical.quantise_rebar import MetreMap, segment_at

# The cut is named once in common.constants (L017): this writer BAKES it into
# tNoteDeco.leap_or_step, and the #0404 screen must classify a candidate cell exactly as
# this classified Bach.
_STEP: int = LEAP_OR_STEP_SEMITONES
# Offsets are stored REAL, so the metre lookup needs them back as exact rationals. The
# canonical grids are 192nds and 480ths of a whole note, both well inside this bound.
_GRID = 960


@dataclass(frozen=True)
class NoteDeco:
    note_id:       int
    actuator:      int
    mel_interval:  int | None
    leap_or_step:  str | None
    contour:       str | None
    mel_doubt:     int
    beat_strength: float | None   # None where the corpus refused a metre for this note
    on_beat:       int | None
    degree:        int | None     # None where the catalogue states no unambiguous key
    inflection:    int | None
    pitch_class:   int


def decorate_line(notes: list[DecoRow], home: tuple[int, str] | None,
                  metre: MetreMap) -> list[NoteDeco]:
    """One `NoteDeco` per note, from the movement's own metre map (`movement_metre`) and
    catalogue home key (`decorate_key.home_key`).

    Two layers are WITHHELD rather than invented where the corpus does not state them,
    and they are withheld independently -- a movement can lose one and keep the other:

      * METRIC (`beat_strength`, `on_beat`) when the source's metre is untrustworthy, so
        the corpus stored `beat` NULL. Weight comes from that stored beat, which is why a
        bar resting through its downbeat is now measured from the true bar line (#0214).
      * DEGREE (`degree`, `inflection`) when `home` is None -- the catalogue states no
        unambiguous major/minor key. A guessed tonic mislabels every degree in the
        movement, which is worse than an honest absence.

    Melodic decoration never depends on either and is always emitted.
    """
    out: list[NoteDeco] = []
    for stream_notes in by_stream(notes).values():
        for i, n in enumerate(stream_notes):
            nxt = stream_notes[i + 1] if i + 1 < len(stream_notes) else None
            mel = (nxt.midi - n.midi) if nxt is not None else None
            deg, infl = degree(n.midi, *home) if home is not None else (None, None)
            strength, on_beat = _metric(n, metre)
            out.append(NoteDeco(
                note_id=n.note_id, actuator=n.actuator, mel_interval=mel,
                leap_or_step=_leap_or_step(mel), contour=_contour(mel),
                mel_doubt=melodic_doubt(n, nxt),
                beat_strength=strength, on_beat=on_beat,
                degree=deg, inflection=infl, pitch_class=n.midi % 12))
    return out


def _metric(n: DecoRow, metre: MetreMap) -> tuple[float | None, int | None]:
    """(beat_strength, on_beat) from the stored beat, or (None, None) when the corpus
    refused a metre for this note. `beat` is 1-based in denominator units, so the position
    within the bar in whole notes is `(beat - 1) / den`."""
    if n.beat is None or not metre.usable:
        return None, None
    segment = segment_at(offset=Fraction(n.offset).limit_denominator(_GRID), metre=metre)
    pos = (n.beat - 1.0) / segment.den
    return (beat_strength(pos, segment.num, segment.den),
            int(abs(n.beat - round(n.beat)) < 1e-6))


def _leap_or_step(mel: int | None) -> str | None:
    if mel is None:
        return None
    return "step" if abs(mel) <= _STEP else "leap"


def _contour(mel: int | None) -> str | None:
    if mel is None:
        return None
    return "up" if mel > 0 else "down" if mel < 0 else "same"
