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
D013 authority (``find_pair_parallels``, across rests) against the figure and the walk:
a tone that would parallel steps to another chord tone, or omits (rests that bar -- the
textbook incomplete chord) if none clears. The colour THIRD is tried first, then the
fifth and root. Deterministic (A005).

Which voice INDEX carries the figure, the fill and the walk is NOT decided here: the
caller resolves it once from the canonical ``common.voice_layout`` (figure on the top
seat, fill on the free inner seat, walk on the register bass) and passes the three
indices in (#0156). The engraver relabels the staves by register anyway
(output/score_source), so these indices are seats, not the sounding truth.
"""

from fractions import Fraction

from common.domain import Note
from figuration.figuration_arpeggio_voicing import RawNote
from figuration.inner_fill_core import FillUnit, realise_inner_fill
from theory.harmony_scale import degree_pc
from theory.harmony import parse_key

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


def _sounding_bars(
    *, fig_raw: list[RawNote], walk_raw: list[RawNote], progression: tuple[int, ...],
    start_bar: int, bar_length: Fraction,
) -> tuple[list[FillUnit], list[tuple[int, int]]]:
    """The bars a held inner voice CAN sound in, with each bar's tenor window
    [floor, ceil] -- strictly above the walk's highest note and strictly below the
    figure's lowest. A bar with no figure or no walk, or a window too narrow to
    hold a voice, is dropped here: the shared core never decides what is skippable."""
    units: list[FillUnit] = []
    windows: list[tuple[int, int]] = []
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
        units.append(FillUnit(onset=bar_start, span=bar_length, degree=root_degree))
        windows.append((floor, ceil))
    return units, windows


def arpeggio_inner_fill(
    fig_raw: list[RawNote],
    walk_raw: list[RawNote],
    progression: tuple[int, ...],
    start_bar: int,
    frame_key: str,
    bar_length: Fraction,
    fig_voice: int,
    fill_voice: int,
    walk_voice: int,
) -> list[RawNote]:
    """The held inner voice: one sustained chord tone per bar, tenor-seated, voice-led
    and parallel-vetoed against the figure and walk. The three voice INDICES come from
    the caller's canonical layout (#0156). Returns raw notes for spell_and_emit; a bar
    with no clean, in-window chord tone is omitted (rests).

    The loop itself is the SHARED ``inner_fill_core`` (A007); this function supplies
    only what is arpeggio-specific -- the colour THIRD first, and a WINDOWED seat that
    voice-leads from the previous inner note."""
    key_pc, mode = parse_key(key=frame_key)
    fixed: tuple[list[Note], list[Note]] = (
        _notes(fig_raw, voice=fig_voice), _notes(walk_raw, voice=walk_voice))
    units, windows = _sounding_bars(
        fig_raw=fig_raw, walk_raw=walk_raw, progression=progression,
        start_bar=start_bar, bar_length=bar_length)

    def _degrees(*, unit: FillUnit, index: int, voice: int) -> tuple[int, ...]:
        root, third, fifth = _triad_degrees(unit.degree)
        return (third, fifth, root)

    def _seat(*, unit: FillUnit, index: int, degree: int,
              prev_midi: int | None) -> int | None:
        floor, ceil = windows[index]
        anchor: int = prev_midi if prev_midi is not None else (floor + ceil) // 2
        return _seat_between(degree_pc(key_pc, mode, degree), anchor, floor, ceil)

    def _veto(*, voice: int, emitted: dict[int, list[Note]]) -> tuple[list[Note], ...]:
        return fixed

    return [(p.onset, p.span, p.midi, p.degree) for p in realise_inner_fill(
        units=units, fill_voices=(fill_voice,), degrees_for=_degrees,
        seat=_seat, veto_against=_veto)]
