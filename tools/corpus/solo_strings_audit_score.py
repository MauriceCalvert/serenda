"""The independent comparator edition of one movement, read with music21 and PLAYED as the MIDI plays.

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.2). The comparator is the Bach Violin
Dataset's public-domain MusicXML (edition unnamed; operator-approved download, 2026-09-23). One file
per movement, `bwvNNNN_movK.mxl`; the file list per catalogue triple is
`tools/corpus/solo_strings_comparator.yaml`, because the dataset numbers BWV 1006's Menuet I and II as
two movements where the corpus has one.

REPEATS ARE EXPANDED, THE MIDI IS NOT FOLDED. The sources write their repeats out, so the edition is
expanded (`expandRepeats`, voltas taken in order) and read in played order; its repeat SIGNS are kept
separately (`repeat_spans`, the notated length of each repeated span in quarters, forward sign or
movement start to backward sign -- a first ending included, which is exactly the lag a written-out
repeat shows in the MIDI).

Ties are joined per pitch (a tie continuation is not a new onset, as no MIDI restrikes it); a note's
`end` is its tied end. Every ornament music21 knows (`expressions.Ornament`: trills, turns, mordents,
appoggiaturas, tremolo, Schleifer), an arpeggio mark and a grace note are carried as `ornaments` --
the comparator diff reads them to excuse a realised ornament, and nothing else.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

import music21
from music21 import expressions

_TIE_CONTINUES: tuple[str, ...] = ("stop", "continue")


@dataclass(frozen=True)
class ScoreNote:
    onset: Fraction                  # quarters from the edition's first measure, in played order
    end: Fraction
    pitch: int
    ornaments: tuple[str, ...]


@dataclass(frozen=True)
class ComparatorScore:
    files: tuple[str, ...]
    notes: tuple[ScoreNote, ...]
    pickup: Fraction                 # the first measure's length when it is short of its bar (an
                                     # upbeat), in quarters; 0 when the first measure is full
    first_bar: Fraction              # the first measure's notated bar length, quarters
    last_short: Fraction             # quarters the last measure falls short of its bar: 0 = full
    metres: tuple[str, ...]
    fifths: tuple[int, ...]
    repeat_spans: tuple[Fraction, ...]
    endings: tuple[str, ...]
    played: Fraction                 # the expanded length, quarters


def _ornament_kinds(element: music21.note.GeneralNote) -> tuple[str, ...]:
    kinds = tuple(type(e).__name__ for e in element.expressions
                  if isinstance(e, (expressions.Ornament, expressions.ArpeggioMark)))
    return kinds + (("grace",) if element.duration.isGrace else ())


def _members(element: music21.note.GeneralNote) -> list[music21.note.Note]:
    return list(element.notes) if element.isChord else [element]


def _played_notes(part: music21.stream.Part, start: Fraction) -> list[ScoreNote]:
    """Every onset of an expanded part, ties joined per pitch; `start` places the file in the movement."""
    rows: list[list] = []
    open_ties: dict[int, list] = {}
    for element in part.flatten().notes:
        onset = start + Fraction(element.offset)
        end = onset + Fraction(element.duration.quarterLength)
        kinds = _ornament_kinds(element)
        for member in _members(element):
            tie = member.tie if element.isChord else element.tie
            midi = member.pitch.midi
            if tie is not None and tie.type in _TIE_CONTINUES and midi in open_ties:
                open_ties[midi][1] = end
                continue
            row = [onset, end, midi, kinds]
            rows.append(row)
            open_ties[midi] = row
    return [ScoreNote(onset=o, end=e, pitch=p, ornaments=k) for o, e, p, k in rows]


def _repeat_spans(part: music21.stream.Part) -> tuple[list[Fraction], list[str]]:
    """Notated length of each repeated span (forward sign or start -> backward sign), and the voltas."""
    spans, endings = [], []
    start = Fraction(0)
    for measure in part.getElementsByClass("Measure"):
        left, right = measure.leftBarline, measure.rightBarline
        if isinstance(left, music21.bar.Repeat) and left.direction == "start":
            start = Fraction(measure.offset)
        if isinstance(right, music21.bar.Repeat) and right.direction == "end":
            close = Fraction(measure.offset) + Fraction(measure.duration.quarterLength)
            spans.append(close - start)
            start = close
    for bracket in part.spanners.getElementsByClass("RepeatBracket"):
        endings.append(f"{bracket.number}: m{bracket.getFirst().number}-{bracket.getLast().number}")
    return spans, endings


def _short_measure(measure: music21.stream.Measure) -> Fraction:
    """The measure's length if it is shorter than its bar (a pickup), else 0."""
    length = Fraction(measure.duration.quarterLength)
    return length if length < Fraction(measure.barDuration.quarterLength) else Fraction(0)


def read_comparator(paths: list[str], labels: list[str]) -> ComparatorScore:
    """One movement of the edition, from one or more files played in order."""
    notes, spans, endings, metres, fifths = [], [], [], [], []
    start = Fraction(0)
    first, last = None, None
    for path in paths:
        score = music21.converter.parse(path)
        assert len(score.parts) == 1, f"{path}: {len(score.parts)} parts; a solo-string edition has one"
        part = score.parts[0]
        measures = list(part.getElementsByClass("Measure"))
        first = measures[0] if first is None else first
        last = measures[-1]
        metres += [f"m{m.number} {m.timeSignature.ratioString}"
                   + (f" ({m.timeSignature.symbol})" if m.timeSignature.symbol else "")
                   for m in measures if m.timeSignature is not None]
        fifths += [m.keySignature.sharps for m in measures if m.keySignature is not None]
        file_spans, file_endings = _repeat_spans(part)
        spans += file_spans
        endings += file_endings
        expanded = score.expandRepeats().parts[0]
        notes += _played_notes(expanded, start)
        start += Fraction(expanded.flatten().highestTime)
    bar = Fraction(first.barDuration.quarterLength)
    return ComparatorScore(
        files=tuple(labels), notes=tuple(sorted(notes, key=lambda n: (n.onset, n.pitch))),
        pickup=_short_measure(first), first_bar=bar,
        last_short=max(Fraction(0), Fraction(last.barDuration.quarterLength)
                       - Fraction(last.duration.quarterLength)),
        metres=tuple(metres), fifths=tuple(fifths), repeat_spans=tuple(spans),
        endings=tuple(endings), played=start)
