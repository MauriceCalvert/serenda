"""What the imitative model's entries SOUND, before the harmonic grid spells them (#0462).

The exposition and every later entry, read through the renderers' own raw steps (`exordium_raw`,
`entry_raw`), so the harmonic planner chooses each entry window's chord from exactly the pitches the
piece will sound -- accidentals included -- and never from a second statement of them.
"""

from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair, ResolvedBrief, Scoring
from entry.entry_renderer import entry_raw
from exordium.exordium_span import exordium_raw
from planner.harmonic_planner_sounding import SoundingNote


def split_exposition(
    *, entries: list[EntrySpec], voice_count: int, bar_length: Fraction,
) -> tuple[list[EntrySpec], list[EntrySpec], Fraction]:
    """The exposition entries (the first *voice_count* by bar, rendered together by the exordium), the
    development entries after them, and the exposition's end."""
    by_bar: list[EntrySpec] = sorted(entries, key=lambda e: e.bar)
    exposition: list[EntrySpec] = by_bar[:voice_count]
    end: Fraction = (exposition[-1].bar - 1 + exposition[-1].entry_bars) * bar_length
    return exposition, by_bar[voice_count:], end


def entries_sounding(
    *,
    entries: list[EntrySpec],
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    scoring: Scoring,
    bar_length: Fraction,
) -> tuple[SoundingNote, ...]:
    """Every note the entries sound, unspelled: the exposition's recipe and each development entry."""
    _, development, exposition_end = split_exposition(
        entries=entries, voice_count=brief.voice_count, bar_length=bar_length,
    )
    raws: list[dict[int, list[tuple[Fraction, Fraction, int, int]]]] = [
        exordium_raw(pair=pair, brief=brief, exposition_end=exposition_end, scoring=scoring),
    ]
    raws.extend(entry_raw(spec=e, pair=pair, bar_length=bar_length, scoring=scoring) for e in development)
    return tuple(
        SoundingNote(voice=voice, onset=onset, duration=duration, pitch=pitch)
        for raw in raws for voice, notes in raw.items() for onset, duration, _degree, pitch in notes
    )
