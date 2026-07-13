"""The 846 held inner voice for the arpeggio family -- a 2.5-voice fill (operator
2026-07-08 "2.5 voices"; 2026-07-11 "cell first").

A bare two-voice arpeggio (figure over walking bass) lacks the BWV 846 richness: its
implied inner voices. This adds ONE real inner voice (voice 2) -- a single SUSTAINED
chord tone per bar, seated in the tenor between the walking bass and the figure's lowest
tone, voice-led (nearest the previous inner note) and moving bar to bar as the harmony
changes. It is a proper monophonic voice (D008 kept -- NOT an intra-voice overlap), so
the engraver's 2.5-voice stemmer (output/stem_assign) renders it as a held inner line
under the running figure, exactly the 846 texture.

Voice-leading is the whole problem, so each candidate is vetoed by the checker's OWN
D013 authority (``find_pair_parallels``, across rests) against the figure (voice 0) and
the walk (voice 1): a tone that would parallel steps to another chord tone, or omits
(rests that bar -- the textbook incomplete chord) if none clears. The colour THIRD is
tried first, then the fifth and root. Deterministic (A005).
"""

from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.domain import Note
from figuration.figuration_arpeggio_voicing import RawNote
from theory.harmony_scale import degree_pc
from theory.harmony import parse_key

# The 3-voice arpeggio layout: figure = voice 0 (high), the held inner FILL = voice 1
# (mid), the walking bass = voice 2 (low, harpsichord_scoring seats the bass at the
# highest index). The engraver relabels the staves by register (output/score_source).
INNER_FILL_VOICE: int = 1
_BASS_VOICE: int = 2
# A minimum tenor window (semitones) between the bass and the figure floor; below this
# there is no room for an inner voice and the bar rests (an honest incomplete chord).
_MIN_WINDOW: int = 3


def _triad_degrees(root_degree: int) -> tuple[int, int, int]:
    """The root, third and fifth scale-degrees (1-based, mod 7) of the chord."""
    return (root_degree,
            ((root_degree - 1 + 2) % 7) + 1,
            ((root_degree - 1 + 4) % 7) + 1)


def _seat_between(pc: int, anchor: int, floor: int, ceil: int) -> int | None:
    """The MIDI of pitch class ``pc`` nearest ``anchor`` that lies in [floor, ceil], or
    None if the class has no octave in the tenor window."""
    if floor > ceil:
        return None
    base: int = floor - (floor % 12) + pc
    candidates: list[int] = [m for m in (base - 12, base, base + 12, base + 24)
                             if floor <= m <= ceil]
    return min(candidates, key=lambda m: abs(m - anchor)) if candidates else None


def _notes(raw: list[RawNote], voice: int) -> list[Note]:
    """The checker's Notes for a raw (onset, dur, natural-midi, degree) stream."""
    return [Note(pitch=m, onset=o, duration=d, voice=voice, degree=0)
            for o, d, m, _deg in raw]


def _choose_inner_tone(
    *, root_degree: int, key_pc: int, mode: str, anchor: int, floor: int, ceil: int,
    bar_start: Fraction, bar_length: Fraction, fill: list[RawNote],
    fig_notes: list[Note], walk_notes: list[Note],
) -> tuple[int, int] | None:
    """One bar's tenor chord tone as (midi, scale-degree): the colour THIRD first, then the
    fifth and root; nearest the previous inner note, inside the [floor, ceil] window, and
    vetoed by the checker's OWN D013 authority against the figure and walk. None if none
    clears (the bar rests -- the textbook incomplete chord)."""
    root, third, fifth = _triad_degrees(root_degree)
    for degree in (third, fifth, root):
        midi: int | None = _seat_between(
            degree_pc(key_pc, mode, degree), anchor, floor, ceil)
        if midi is None:
            continue
        candidate: Note = Note(pitch=midi, onset=bar_start, duration=bar_length,
                               voice=INNER_FILL_VOICE, degree=degree)
        seq: list[Note] = _notes(fill, voice=INNER_FILL_VOICE) + [candidate]
        if find_pair_parallels(fig_notes, seq, 0, INNER_FILL_VOICE):
            continue
        if find_pair_parallels(walk_notes, seq, _BASS_VOICE, INNER_FILL_VOICE):
            continue
        return (midi, degree)
    return None


def arpeggio_inner_fill(
    fig_raw: list[RawNote],
    walk_raw: list[RawNote],
    progression: tuple[int, ...],
    start_bar: int,
    frame_key: str,
    bar_length: Fraction,
) -> list[RawNote]:
    """The held inner voice (voice 2): one sustained chord tone per bar, tenor-seated,
    voice-led and parallel-vetoed against the figure and walk. Returns raw notes for
    spell_and_emit; a bar with no clean, in-window chord tone is omitted (rests)."""
    key_pc, mode = parse_key(key=frame_key)
    fig_notes: list[Note] = _notes(fig_raw, voice=0)
    walk_notes: list[Note] = _notes(walk_raw, voice=_BASS_VOICE)
    fill: list[RawNote] = []
    prev_midi: int | None = None
    for i, root_degree in enumerate(progression):
        bar_start: Fraction = (start_bar - 1 + i) * bar_length
        bar_end: Fraction = bar_start + bar_length
        fig_bar: list[int] = [m for o, _d, m, _g in fig_raw if bar_start <= o < bar_end]
        walk_bar: list[int] = [m for o, _d, m, _g in walk_raw if bar_start <= o < bar_end]
        if not fig_bar or not walk_bar:
            continue
        floor: int = max(walk_bar) + 1        # strictly above the bass
        ceil: int = min(fig_bar) - 1          # strictly below the figure's lowest tone
        if ceil - floor + 1 < _MIN_WINDOW:
            continue
        anchor: int = prev_midi if prev_midi is not None else (floor + ceil) // 2
        chosen: tuple[int, int] | None = _choose_inner_tone(
            root_degree=root_degree, key_pc=key_pc, mode=mode, anchor=anchor, floor=floor,
            ceil=ceil, bar_start=bar_start, bar_length=bar_length, fill=fill,
            fig_notes=fig_notes, walk_notes=walk_notes)
        if chosen is not None:
            fill.append((bar_start, bar_length, chosen[0], chosen[1]))
            prev_midi = chosen[0]
    return fill
