"""A movement's rows -> its metre and its voices, timed and spelled (pure; part of the
countersubject-figure mine, see `extract_countersubject`).

TIME is whole notes from the bar-1 downbeat, `(onset_tick - origin_tick) / (4 ppq)`. A note sounds
from its onset to onset + Duration: the DB's Duration is the inter-onset interval, or a notated value
shorter than it where the gate shows a rest follows, so it carries rests. Where `durationDoubt = 1`
that interval is truncated under a held gate, and the sounding end is the later of it and the release.

PITCH is transposed by the shift in (-6, 6] that takes the movement's key label to C major / A minor,
and spelled with sharps: diatonic position = octave * 7 + letter (C C# D D# E F F# G G# A A# B). The
label is `tMovement.key` where stated, else the catalogue `tWork.work_key`, parsed by the corpus's own
`decorate_key.parse_key`. A label offering one key under two spellings ('E-flat minor / D-sharp
minor', BWV 853) names one key; alternatives naming two different keys refuse. A WRONG label is used as
it stands (BWV 873: C-sharp major for a C-sharp minor fugue) -- a catalogue defect, fixed at source.

The BEAT is 3/den in a compound metre (numerator divisible by 3 and above 3: 6/8, 9/8, 12/8, 6/16,
9/16, 12/16 and 6/4) and 1/den otherwise. `theory.metre.is_compound_metre` is deliberately not reused:
it admits only /8 and /16, so it would beat BWV 859's 6/4 on crotchets.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.device.countersubject_types import (
    OCTAVE_SEMITONES, CsMovementRow, CsNote, CsNoteRow,
)
from common.constants import DIATONIC_DEGREE_COUNT
from corpus.tools.canonical.decorate_key import parse_key
from corpus.tools.subject_extract import TARGET_PC

_QUARTERS_PER_WHOLE: int = 4
# tNote.Duration is a double holding a tick fraction or a notated fraction; this recovers it exactly.
_DURATION_DENOMINATOR: int = 10_000
_LETTER_OF_PC: tuple[int, ...] = (0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6)
_COMPOUND_GROUP: int = 3
_ALTERNATIVES: str = " / "


def _key_shift(*, label: str | None, where: str) -> int:
    """Semitones taking `label` to C major / A minor, in (-6, 6]."""
    assert label is not None, f"{where}: neither tMovement.key nor tWork.work_key names a key"
    keys: set[tuple[int, str] | None] = {parse_key(half) for half in label.split(_ALTERNATIVES)}
    key: tuple[int, str] | None = next(iter(keys))
    assert len(keys) == 1 and key is not None, (
        f"{where}: key label {label!r} is not one '<tonic> major|minor' key (alternatives must spell "
        f"the same key) -- fix the catalogue key at source")
    raw: int = (TARGET_PC[key[1]] - key[0]) % OCTAVE_SEMITONES
    return raw - OCTAVE_SEMITONES if raw > OCTAVE_SEMITONES // 2 else raw


def metre_of(row: CsMovementRow) -> tuple[tuple[int, int], Fraction, int]:
    """(metre, beat, beats per bar). One metre per movement is asserted, never assumed."""
    assert row.metre_changes == 0, (
        f"{row.label} has a mid-movement metre change: the beat grid assumes one metre per movement")
    assert row.time_num is not None and row.time_den is not None, f"{row.label} states no metre"
    assert row.time_num > 1, (
        f"{row.label}: {row.time_num}/{row.time_den} is an anacrusis marker, never a metre")
    compound: bool = row.time_num % _COMPOUND_GROUP == 0 and row.time_num > _COMPOUND_GROUP
    group: int = _COMPOUND_GROUP if compound else 1
    return (row.time_num, row.time_den), Fraction(group, row.time_den), row.time_num // group


def _note(n: CsNoteRow, *, row: CsMovementRow, whole: int, shift: int) -> CsNote:
    """One row timed from the bar-1 downbeat and spelled in C major / A minor."""
    assert n.duration is not None, f"{row.label}: a note has no Duration -- the quantise pass did not run"
    assert n.duration_doubt in (0, 1), f"{row.label}: durationDoubt {n.duration_doubt!r} is not 0 or 1"
    onset: Fraction = Fraction(n.onset_tick - row.origin_tick, whole)
    end: Fraction = onset + Fraction(n.duration).limit_denominator(_DURATION_DENOMINATOR)
    if n.duration_doubt == 1:
        assert n.release_tick is not None, f"{row.label}: a doubted note has no release_tick"
        end = max(end, Fraction(n.release_tick - row.origin_tick, whole))
    p: int = n.midi + shift
    return CsNote(onset=onset, end=end, midi=n.midi,
                  pos=p // OCTAVE_SEMITONES * DIATONIC_DEGREE_COUNT + _LETTER_OF_PC[p % OCTAVE_SEMITONES])


def streams_of(row: CsMovementRow, notes: list[CsNoteRow]) -> dict[int, list[CsNote]]:
    """Each sounding actuator's notes keyed by its MIDI ordinal, in (onset, pitch) order and, for one
    pitch struck twice at one onset (BWV 886 bar 48: a doubted re-strike beside a quaver), the
    longer-sounding first -- so the line keeps it whatever order the rows arrived in."""
    shift: int = _key_shift(label=row.key_label, where=row.label)
    whole: int = _QUARTERS_PER_WHOLE * row.ppq
    streams: dict[int, list[CsNote]] = {}
    for n in notes:
        streams.setdefault(n.ordinal, []).append(_note(n, row=row, whole=whole, shift=shift))
    return {o: sorted(s, key=lambda c: (c.onset, c.midi, -c.end)) for o, s in sorted(streams.items())}
