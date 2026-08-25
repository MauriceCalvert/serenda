"""Composed score -> the frozen writer input (notation_output.md S2).

ONE input path: the `compose()` representation -- `common.domain.Note`
objects (whole-note units throughout the tree; validated here, never
converted) plus the `FormalPlan.harmonic_grid` and `ResolvedBrief` fields.
`build_score_source` validates units, bakes the spelling (output.spelling),
splits every sound at barlines and beat boundaries into tied engravable
symbols (rhythm_split -- faithful display of an unchanged sounding surface,
S2.6), and materialises rests (rest_fill). The resolver and both backends
consume the identical result.
"""

from dataclasses import replace
from fractions import Fraction

from common.constants import NOTATION_COMPOSER
from common.domain import HarmonicGrid, Note, ResolvedBrief, Scoring
from output.bar_geometry import BarGeometry
from output.rest_fill import fill_rests
from output.rhythm_split import split_span
from output.score_types import KeyRegion, NotatedNote, ScoreHeader
from output.spelling import spell_voice
from common.constants_duration import LEGAL_GRID

# The legal note-carry grid: every onset and duration reaching the writers is a whole multiple
# of this (VALID_DURATIONS' own floor; suspension merges and cadential broadenings stay on it).
# It is the legality floor a Note may CARRY, not the grid the generator composes on -- a 1/32 is
# accepted (a stamped Bach ornament) though never constructed. Off-grid values are an upstream fault.
#
# This read ``1 / SLOTS_PER_WHOLE_NOTE`` -- the SUBJECT GENERATOR's lattice -- which was the same
# number until the demisemiquaver was reinstated (2026-08-03) and was never the same job. The
# grid is now derived from the carry vocabulary itself, so widening that vocabulary can
# never again leave this assert rejecting a duration the engine is entitled to carry.
_GRID: Fraction = LEGAL_GRID


def _validate(notes: list[Note], geometry: BarGeometry) -> None:
    assert notes, "build_score_source: the composed score has no notes"
    for n in notes:
        assert n.duration > 0 and (n.duration / _GRID).denominator == 1, (
            f"note at onset {n.onset} (voice {n.voice}): duration "
            f"{n.duration} is off the {_GRID} composition "
            f"grid -- an upstream fault, never quantised here (D008)"
        )
        assert n.onset >= 0 and (n.onset / _GRID).denominator == 1, (
            f"note at onset {n.onset} (voice {n.voice}) is off the grid"
        )
        assert n.onset + n.duration <= geometry.piece_end, (
            f"note at onset {n.onset} (voice {n.voice}) runs past the piece "
            f"end {geometry.piece_end} (R016 violated upstream)"
        )


def _split_one(
    note: Note, spelling: tuple[str, int, int], geometry: BarGeometry,
) -> list[NotatedNote]:
    """One sound -> tied beat-revealing symbols (S2.6: same sound, legible)."""
    letter, alter, octave = spelling
    pieces: list[tuple[Fraction, Fraction, int]] = []
    cursor: Fraction = note.onset
    remaining: Fraction = note.duration
    first: bool = True
    while remaining > 0:
        bar: int = geometry.bar_of(cursor)
        bar_end: Fraction = geometry.bar_start(bar) + geometry.bar_length_of(bar)
        chunk: Fraction = min(remaining, bar_end - cursor)
        for value in split_span(
            offset_in_bar=geometry.offset_in_bar(cursor), duration=chunk,
            metre=geometry.metre, attacked=first, is_rest=False,
        ):
            pieces.append((cursor, value, bar))
            cursor += value
            first = False
        remaining -= chunk
    return [
        NotatedNote(
            onset=onset, duration=value, bar=bar, voice=note.voice,
            is_rest=False, midi=note.pitch, letter=letter, alter=alter,
            octave=octave, tie_start=i < len(pieces) - 1, tie_stop=i > 0,
            degree=note.degree,
            ornament=note.ornament if i == 0 else None,
        )
        for i, (onset, value, bar) in enumerate(pieces)
    ]


def _register_stable_inner(notes: list[Note]) -> list[Note]:
    """Relabel the INNER voices (neither highest nor lowest by median register -- a
    2.5-voice fill's held dyad) so the smaller inner voice-id always carries the
    HIGHER pitch at each onset. Contrary-motion inner lines then read register-
    STABLE: the upper line homes to the RH staff, the lower to the LH, so ordinary
    staff assignment never draws a bass-staff note above a treble one (operator
    2026-07-10, "chord-notes within the two hands"). A <=2-voice piece, or one with
    fewer than two inner voices, is returned unchanged -- the keyboard corpus is
    byte-identical. Notation only: the audio renders from events, not from here."""
    by_voice: dict[int, list[int]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n.pitch)
    if len(by_voice) <= 2:
        return notes
    med: dict[int, int] = {v: sorted(m)[len(m) // 2] for v, m in by_voice.items()}
    hi: int = max(med, key=lambda v: (med[v], v))
    lo: int = min(med, key=lambda v: (med[v], -v))
    inner: list[int] = sorted(v for v in by_voice if v not in (hi, lo))
    if len(inner) < 2:
        return notes
    inner_set: set[int] = set(inner)
    by_onset: dict[Fraction, list[Note]] = {}
    out: list[Note] = [n for n in notes if n.voice not in inner_set]
    for n in notes:
        if n.voice in inner_set:
            by_onset.setdefault(n.onset, []).append(n)
    for group in by_onset.values():
        ranked: list[Note] = sorted(group, key=lambda n: -n.pitch)  # highest -> smallest id
        out.extend(replace(n, voice=target) for target, n in zip(inner, ranked))
        out.extend(ranked[len(inner):])   # 3+ inner tones at one onset: leave extras
    return out


def build_score_source(
    *,
    notes: list[Note],
    grid: HarmonicGrid,
    brief: ResolvedBrief,
    scoring: Scoring,
    total_bars: int,
    tempo_bpm: int,
    span_marks: tuple[int, ...] = (),
    anacrusis: Fraction = Fraction(0),
    composed_on: str = "",
    composer: str | None = None,
) -> tuple[tuple[NotatedNote, ...], ScoreHeader]:
    """The normalised (NotatedNote, ScoreHeader) stream both backends share.

    Pure apart from reading its arguments (A008); deterministic (A005).
    `anacrusis` is the NOTATED pickup -- zero on the current path (no genre
    composes a metric pickup that shifts the barline). `composed_on` is the run date
    (default "yy/mm/dd"), injected by the IO edge so this core stays pure
    (A008). `composer` is the credit label; None keeps the corpus default
    (`NOTATION_COMPOSER`), and the publisher passes its own ("Serenda")."""
    credit: str = NOTATION_COMPOSER if composer is None else composer
    # ENGRAVED metre (notation only, brief.engrave_metre): re-bar the whole-note compose bar onto a
    # finer engraved metre -- a solo perpetuo reads 2/4, not the cut-time the seed drew. The note
    # stream, tempo and key are unchanged; only barlines/beaming/time-signature move. Every
    # bar-indexed input (total_bars, key_regions, span_marks) scales by the integer ratio of the two
    # bar lengths, and the split geometry then re-bars the ABSOLUTE onsets automatically. None (the
    # default) = engrave in the compose metre, so every genre is byte-identical.
    eng_metre: tuple[int, int] = brief.engrave_metre or brief.metre
    ratio: Fraction = Fraction(*brief.metre) / Fraction(*eng_metre)
    assert ratio.denominator == 1 and ratio >= 1, (
        f"engrave_metre {eng_metre} must evenly subdivide the compose bar {brief.metre} "
        f"(the bar-length ratio {ratio} is not a positive integer)"
    )
    assert anacrusis == 0 or eng_metre == brief.metre, (
        "engrave_metre re-bar is not supported with a metric pickup (anacrusis > 0)"
    )
    r: int = ratio.numerator
    eng_total: int = total_bars * r
    header = ScoreHeader(
        home_key=brief.home_key, metre=eng_metre, total_bars=eng_total,
        anacrusis=anacrusis, scoring=scoring, genre=brief.genre,
        tempo_term=brief.tempo_term, tempo_bpm=tempo_bpm,
        composer=(f"{credit} {composed_on}".strip()),
        key_regions=(KeyRegion(start_bar=1, end_bar=eng_total, key=brief.home_key),),
        span_marks=tuple(m * r for m in span_marks),  # lawcheck: L028 bar index scaled by the metre ratio
        title=brief.title,
    )
    geometry = BarGeometry(metre=eng_metre, total_bars=eng_total, anacrusis=anacrusis)
    _validate(notes, geometry)
    notes = _register_stable_inner(notes)   # inner fill dyad -> register-stable voices
    ordered: list[Note] = sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
    voices: tuple[int, ...] = tuple(sorted(scoring.assignments))
    out: list[NotatedNote] = []
    for voice in voices:
        line: list[Note] = [n for n in ordered if n.voice == voice]
        if not line:
            continue
        spellings: list[tuple[str, int, int]] = spell_voice(
            midis=[n.pitch for n in line],
            degrees=[n.degree for n in line],
            local_keys=[n.local_key for n in line],
            onsets=[n.onset for n in line],
            voice=voice,
        )
        for note, spelling in zip(line, spellings):
            out.extend(_split_one(note, spelling, geometry))
    out.extend(fill_rests(notes=tuple(out), voices=voices, geometry=geometry))
    out.sort(key=lambda n: (n.onset, n.voice, n.midi))
    return tuple(out), header
