# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Placement: realise a weave line into pitched, timed ``Placed`` notes (design nvoice_weave_realizer).

The placement primitive, the analogue of the prototype's ``realize``: it seats a (possibly
transposed) line at a chosen octave and onset, with optional cadential ficta and a temporal
subset (a breath that rests notes off the ends, leaving silence). Pitch is the L025
``diatonic_pos_to_midi`` path (natural minor; ficta is a post-hoc +/-1 colour, the corpus
alteration pattern), so a level-0 placement is byte-identical to ``realise_statement_voices``.
``seat_octave_for`` is the deterministic register search (the prototype's ``seat_line``).
"""
from fractions import Fraction

from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_pace import paced_notes
from weave.weave_note import Placed

Band = tuple[int, int]

# The seat search spans keyboard octaves (pos = octave*7 + ...): 0..10 covers MIDI 0..127.
_SEAT_OCTAVES: tuple[int, ...] = tuple(range(0, 11))


def _scale(key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def realized_midis(line: WeaveLine, key: str, seat_octave: int, level: int) -> list[int]:
    """The MIDI pitches of the whole line at ``(seat_octave, level)`` -- the seat search reads
    this without minting notes."""
    root_pc, scale = _scale(key)
    base: int = seat_octave * 7 + (line.degrees[0] - 1) + level
    return [diatonic_pos_to_midi(pos=base + pl, root_pc=root_pc, scale=scale)
            for pl in line.pitch_levels]


def realize_line(
    *, line: WeaveLine, key: str, seat_octave: int, level: int, voice: int,
    onset: Fraction, role: str, prov: str, pace: Fraction | None,
    ficta: dict[int, int] | None = None, drop_head: int = 0, drop_tail: int = 0,
) -> list[Placed]:
    """Seat ``line`` transposed ``level`` steps with its pl=0 reference in ``seat_octave``, at
    absolute ``onset`` in ``voice``. ``drop_head``/``drop_tail`` rest that many notes off the
    ends (their time stays silent). ``ficta[i]`` adds +/-1 semitone to kept note ``i``. ``pace`` is
    the part's (``WeaveComplex.pace``; REQUIRED, so no call site can omit it silently): the line is
    sounded on its pace grid (``paced_notes``); an absorbed note does not sound, so its ficta has
    nothing to colour."""
    root_pc, scale = _scale(key)
    base: int = seat_octave * 7 + (line.degrees[0] - 1) + level
    out: list[Placed] = []
    for i, local, length in paced_notes(line=line, pace=pace, drop_head=drop_head, drop_tail=drop_tail):
        pos: int = base + line.pitch_levels[i]
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        out.append(Placed(
            pitch=midi + (ficta or {}).get(i, 0), onset=onset + local,
            duration=length, voice=voice, degree=(pos % 7) + 1,
            role=role, prov=f"{prov}.n{i}", local_key=key, ficta=(ficta or {}).get(i, 0)))
    return out


def seatable(*, line: WeaveLine, key: str, level: int, band: Band) -> bool:
    """True iff ``line`` transposed ``level`` steps fits ``band`` at some seat octave -- the
    non-asserting probe behind ``seat_octave_for`` (which asserts). The realizer screens a
    station's seating with this and refuses a genuinely unseatable draw (a wide line in a narrow
    consort compass) rather than crashing on the seat."""
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        if band[0] <= min(midis) and max(midis) <= band[1]:
            return True
    return False


def seat_octave_for(*, line: WeaveLine, key: str, level: int, band: Band, centre: int) -> int:
    """The in-band seat octave whose realised median MIDI is nearest ``centre`` (deterministic,
    lowest octave wins a tie). ``band`` is the soft seating window; the hard compass is the
    gate's. Asserts a seat exists."""
    best: tuple[int, int] | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        if min(midis) < band[0] or max(midis) > band[1]:
            continue
        median: int = sorted(midis)[len(midis) // 2]
        score: int = abs(median - centre)
        if best is None or score < best[0]:
            best = (score, octave)
    assert best is not None, f"no seat for {line.name}@{level:+d} in band {band} ({key})"
    return best[1]


def seat_to_apex(*, line: WeaveLine, key: str, level: int, compass: Band, apex: int) -> int:
    """Seat within the hard ``compass`` with the line's TOP as high as fits UNDER the ``apex`` -- the
    register fix: least excursion above the apex, then as high as fits, so a skewed high-headed line
    stays inside the register instead of poking to the ceiling. Asserts a compass seat exists."""
    best: tuple[tuple[int, int], int] | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        top, bot = max(midis), min(midis)
        if bot < compass[0] or top > compass[1]:
            continue
        score: tuple[int, int] = (max(0, top - apex), -octave)   # least excursion above apex, then high
        if best is None or score < best[0]:
            best = (score, octave)
    assert best is not None, f"no compass seat for {line.name}@{level:+d} in {compass} ({key})"
    return best[1]


def min_apex_excursion(*, line: WeaveLine, key: str, level: int, compass: Band, apex: int) -> int:
    """The SMALLEST top-excursion above ``apex`` any compass-valid octave of ``line`` achieves --
    ``0`` if the line fits entirely under the apex somewhere, positive if it pierces the apex in every
    octave. The perforation check reads this (a line's best case against the arch), NOT the deployment
    seat (which trades a small overshoot for register balance). Asserts the line fits the compass."""
    best: int | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        top, bot = max(midis), min(midis)
        if bot < compass[0] or top > compass[1]:
            continue
        excursion: int = max(0, top - apex)
        best = excursion if best is None else min(best, excursion)
    assert best is not None, f"no compass seat for {line.name}@{level:+d} in {compass} ({key})"
    return best


# A home-apex part's line JOINS its own previous note when an octave of it starts within a major sixth of that note
# (W-6): Bach's lines meet their next figure by step or a small leap, never by a seventh at a block seam.
_JOIN_MAX: int = 9


def home_seat(*, line: WeaveLine, key: str, level: int, compass: Band, centre: int, prev: int | None) -> int:
    """The in-compass seat octave of a HOME-APEX part's line (W-5, W-6): among the octaves whose first note lies within
    ``_JOIN_MAX`` of the part's own last pitch *prev*, the one whose median is nearest the home *centre*; with no such
    octave (or no *prev*), the octave nearest the home. Deterministic: the lowest octave wins a tie."""
    best: tuple[tuple[bool, int], int] | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        if min(midis) < compass[0] or max(midis) > compass[1]:
            continue
        score: tuple[bool, int] = (prev is None or abs(midis[0] - prev) > _JOIN_MAX,   # joins its last pitch first
                                   abs(sorted(midis)[len(midis) // 2] - centre))
        if best is None or score < best[0]:
            best = (score, octave)
    assert best is not None, f"no compass seat for {line.name}@{level:+d} in {compass} ({key})"
    return best[1]


def seat(*, cx: WeaveComplex, line: WeaveLine, voice: int, level: int, prev: int | None = None) -> int:
    """The register-plan seat for ``line`` in part ``voice``: to the arc APEX when the
    complex carries one (weaver deployment), else nearest the tessitura centre (the tables' unbounded
    certification and the episode primitive). A part with a HOME APEX (formation `apex_above`, fugue4 W-5) seats
    nearest its drawn home within its compass instead, as its episode cells do: each part keeps its own octave, and
    a line that would overshoot the home apex by a step is never dropped an octave into the bass's mud; given the
    part's own last pitch *prev*, it first prefers an octave that JOINS it (``home_seat``, W-6)."""
    if cx.apex is not None and voice in cx.home_apex:
        return home_seat(line=line, key=cx.key, level=level, compass=cx.compass[voice], centre=cx.centres[voice],
                         prev=prev)
    if cx.apex is not None:
        return seat_to_apex(line=line, key=cx.key, level=level, compass=cx.compass[voice],
                            apex=cx.apex[voice])
    return seat_octave_for(line=line, key=cx.key, level=level, band=cx.bands[voice],
                           centre=cx.centres[voice])


def can_seat(*, cx: WeaveComplex, line: WeaveLine, voice: int, level: int) -> bool:
    """Whether ``line`` seats in ``voice`` -- inside the hard compass (apex path) or the soft band."""
    band: Band = cx.compass[voice] if cx.apex is not None else cx.bands[voice]
    return seatable(line=line, key=cx.key, level=level, band=band)
