"""One MusicXML <measure> with exact cursor arithmetic (S5.3, S5.6).

One moving cursor per part: each engraving voice is written across the bar,
then `<backup>` returns EXACTLY the distance advanced (asserted, and never
past the measure start) before the next voice. Chord members do not advance.
The measure-duration invariant uses each bar's ACTUAL length (anacrusis,
full, or short-final).
"""

from fractions import Fraction
from xml.etree.ElementTree import Element, SubElement

from output.bar_geometry import BarGeometry
from output.key_notation import key_to_fifths, mode_of
from output.layout_types import LayoutTag
from output.mx_note import build_note
from output.mx_support import DIVISIONS_PER_QUARTER, clef_element, duration_to_divisions, sub
from output.pitch_letters import staff_step
from output.score_types import NotatedNote, ScoreHeader
from output.staff_geometry import middle_step
from theory.tempo_notation import metronome_per_minute, metronome_unit


def attributes_element(
    *, header: ScoreHeader, key: str, staves: int,
    clefs: dict[int, str] | None, divisions: bool,
) -> Element:
    """<attributes> in schema order: divisions, key, time, staves, clef*."""
    el: Element = Element("attributes")
    if divisions:
        sub(el, "divisions", str(DIVISIONS_PER_QUARTER))
    key_el: Element = SubElement(el, "key")
    sub(key_el, "fifths", str(key_to_fifths(key)))
    sub(key_el, "mode", mode_of(key))
    if divisions:
        num, den = header.metre
        attrs: dict[str, str] = {}
        if (num, den) == (4, 4):
            attrs["symbol"] = "common"
        if (num, den) == (2, 2):
            attrs["symbol"] = "cut"
        time_el: Element = SubElement(el, "time", attrs)
        sub(time_el, "beats", str(num))
        sub(time_el, "beat-type", str(den))
        if staves > 1:
            sub(el, "staves", str(staves))
        for number, clef in (clefs or {}).items():
            clef_element(el, clef, number if staves > 1 else None, cue=False)
    return el


def _rest_display_step(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    bar_indices: list[int], i: int, shared: bool,
) -> int | None:
    """Shared-staff rests sit in their voice's half, near its notes (S3.9)."""
    if not shared:
        return None
    n, t = notes[i], tags[i]
    middle: int = middle_step("treble" if t.staff_index == 1 else "bass")
    own: list[int] = [
        staff_step(notes[j].letter, notes[j].octave)
        for j in bar_indices
        if notes[j].voice == n.voice and not notes[j].is_rest
        and tags[j].staff_index == t.staff_index
    ]
    # Not a rank read (nvoice_parts.md S10.6 item 91, A28): on a grand staff `voice_number` is staff_assign's native
    # order on the note's staff, upper REGISTER first (by each voice's highest pitch), so 1 and 3 are the higher line
    # of their staff by what it sounds, whatever the part; a single staff (`staff_clef.solo_assignment`) numbers its
    # voices in part order, the one order it has.
    upper: bool = t.voice_number in (1, 3)
    anchor: int = (sorted(own)[len(own) // 2] if own else middle)
    lo, hi = (middle + 2, middle + 5) if upper else (middle - 5, middle - 2)
    return max(lo, min(hi, anchor))


def voice_run(
    *,
    measure: Element,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    bar_indices: list[int],
    voice: int,
    geometry: BarGeometry,
    bar: int,
    grand_staff: bool,
    shared_staves: set[int],
    degree_lyric: bool,
    hide_rests: frozenset[int] = frozenset(),
) -> int:
    """Write one generator voice across the bar; returns divisions advanced.
    *hide_rests* (single_staff) names rest indices to print invisibly -- a
    tacet companion's filler silence (staff_layout.hidden_rest_indices)."""
    bar_len: Fraction = geometry.bar_length_of(bar)
    advanced: int = 0
    covered: Fraction = Fraction(0)
    for i in bar_indices:
        n, t = notes[i], tags[i]
        if n.voice != voice:
            continue
        if t.clef_here is not None:
            attrs: Element = SubElement(measure, "attributes")
            clef_element(
                attrs, t.clef_here, t.staff_index if grand_staff else None,
                cue=True,
            )
        whole_bar: bool = n.is_rest and n.duration == bar_len
        measure.append(build_note(
            note=n, tag=t, grand_staff=grand_staff,
            whole_bar_rest=whole_bar,
            rest_display_step=_rest_display_step(
                notes, tags, bar_indices, i,
                shared=n.is_rest and t.staff_index in shared_staves,
            ) if n.is_rest and not whole_bar else None,
            degree_lyric=degree_lyric,
            invisible=i in hide_rests,
        ))
        if not t.chord_member:
            advanced += duration_to_divisions(n.duration)
            covered += n.duration
    assert covered == bar_len, (
        f"measure {bar} voice {voice}: covered {covered}, bar length "
        f"{bar_len} -- rest_fill guarantees exact coverage"
    )
    return advanced


def backup(measure: Element, divisions: int, cursor: int) -> None:
    assert 0 < divisions <= cursor, (
        f"<backup> of {divisions} past the measure start (cursor {cursor}) -- "
        f"negative time is a hard MuseScore bug"
    )
    el: Element = SubElement(measure, "backup")
    sub(el, "duration", str(divisions))


def barline_element(measure: Element, style: str) -> None:
    el: Element = SubElement(measure, "barline", {"location": "right"})
    sub(el, "bar-style", style)


def tempo_direction(header: ScoreHeader, grand_staff: bool) -> Element:
    """S5.10: the beat unit follows the metre. The page always carries a
    tempo (operator ruling 2026-07-03): word + metronome when the affect
    names a term, the metronome mark alone when it does not (the WORD is
    never fabricated, #0065)."""
    el: Element = Element("direction", {"placement": "above"})
    if header.tempo_term is not None:
        dt: Element = SubElement(el, "direction-type")
        sub(dt, "words", header.tempo_term)
    dt2: Element = SubElement(el, "direction-type")
    metro: Element = SubElement(dt2, "metronome")
    unit, dots = metronome_unit(header.metre)
    sub(metro, "beat-unit", unit)
    for _ in range(dots):
        SubElement(metro, "beat-unit-dot")
    sub(metro, "per-minute", str(metronome_per_minute(header.metre, header.tempo_bpm)))
    # <direction> content model is (direction-type+, ..., staff?, sound?): the staff
    # MUST precede the sound, else a validator reads the trailing <staff> as out of
    # scope ("Element staff is not defined in this scope").
    if grand_staff:
        sub(el, "staff", "1")
    sub(el, "sound", tempo=str(header.tempo_bpm))
    return el
