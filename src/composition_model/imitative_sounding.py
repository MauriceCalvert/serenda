"""What the imitative model's entries SOUND, before the harmonic grid spells them (#0462).

The exposition and every later entry, read through the renderers' own raw steps (`exordium_raw`,
`entry_raw`), so the harmonic planner chooses each entry window's chord from exactly the pitches the
piece will sound -- accidentals included -- and never from a second statement of them.

The PLAN's register stamps (`driver_spans.planned_stamp_pitches`: the episode bands and seams) read the development
entries WITHOUT the row's stored alterations (M3c.3 (b), output/nvoice_parts/m3/m3c3/design_v2.md S2, ruled
2026-10-02: "the episodes are planned from the entries' unaltered frame"), so an entry's spelling never re-seats the
episodes around it; the exposition sounded its alterations before M3c.3 and still does in both reads.
"""
from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair, ResolvedBrief, Scoring
from entry.entry_alteration import unaltered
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
    development_alterations: bool,
) -> tuple[SoundingNote, ...]:
    """Every note the entries sound, unspelled: the exposition's recipe and each development entry -- with the row's
    stored alterations where *development_alterations* (what the piece sounds; the harmonic planner's read), else
    on the row's bare degrees (the unaltered frame the episodes are planned from; module docstring)."""
    _, development, exposition_end = split_exposition(
        entries=entries, voice_count=brief.thematic_voices, bar_length=bar_length,
    )
    raws: list[dict[int, list[tuple[Fraction, Fraction, int, int]]]] = [
        exordium_raw(pair=pair, brief=brief, exposition_end=exposition_end, scoring=scoring),
    ]
    developed: GeneratedSubjectPair = pair if development_alterations else unaltered(pair)
    raws.extend(entry_raw(spec=e, pair=developed, bar_length=bar_length, scoring=scoring) for e in development)
    return tuple(
        SoundingNote(voice=voice, onset=onset, duration=duration, pitch=pitch)
        for raw in raws for voice, notes in raw.items() for onset, duration, _degree, pitch in notes
    )
