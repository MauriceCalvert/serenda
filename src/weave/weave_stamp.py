# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Interior cadences on the woven path: the plan's interior cadence STAMPS as fixed blocks of the weave's search.

A woven genre that plans interior cadences (`continuous_flow: false` with `carry_interior_cadence: true`, the
invention's own ruling: "the motor should THIN, not HALT", #0490's running comma) has each interior stamp rendered
once by the cadence stage's own sound (`driver_weave.interior_stamps`), at bars the entry plan already keeps clear.
The weave places it as a fixed block: the search marches INTO the stamp, seats each of the stamp's parts at the octave
nearest that part's own previous pitch (`_SHIFTS`; Bob: the bass "climbs into each inner cadence and leaves it
bottomless", AP, AQ), and fills the cadence's chord in every part the stamp leaves free (`_chord_support`: each bass
note of the clausula carries its triad in the stamp's key, V then I, the supports taking the tones it lacks; Bob heard
a free support's stray tone turn i into "C/E ... not a cadence", AO). The woven body carries the placed stamp; the
cadence stage then stamps only the final (`driver`).

Bach's trio sonatas carry an interior PAC every ~12 bars (0.57 per 10 bars, 1-9 a movement), his organ trios every
~8 (0.72): output/nvoice_parts/t2/design_interior_cadence.md.
"""
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product

from common.constants import FULL_MIDI_RANGE
from common.domain import HarmonicGrid, Note
from common.domain_presence import PresenceRest
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_HARMONIC_ST, parse_key
from weave.weave_alteration import sounded
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_presence import silenced
from weave.weave_station_key import station_complex

STAMP_ROLE: str = "stamp"   # the role a stamp's own notes carry (read by weave_rest_pass)
_SHIFTS: tuple[int, ...] = (0, -12, 12, -24, 24)   # a stamp part's octave seats (two either way), planned first


@dataclass(frozen=True)
class WovenStamp:
    """One planned interior cadence: its resolution bar, its key, its span [start, end) and its rendered notes."""
    bar: int
    key: str
    start: Fraction
    end: Fraction
    notes: tuple[Placed, ...]

    @property
    def prov(self) -> str:
        return f"stamp.b{self.bar}"


def woven_stamp(*, bar: int, bars: int, notes: Sequence[Note], metre: tuple[int, int], key: str) -> WovenStamp:
    """The stamp of the cadence resolving at 1-based *bar* over *bars* bars, from its rendered *notes*."""
    bar_len: Fraction = Fraction(metre[0], metre[1])
    start, end = (bar - bars) * bar_len, bar * bar_len
    assert notes and all(start <= n.onset and n.onset + n.duration <= end for n in notes), (
        f"the interior cadence at bar {bar} renders notes outside its bars [{start}, {end})")
    return WovenStamp(bar=bar, key=key, start=start, end=end, notes=tuple(
        Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=n.voice, degree=n.degree, role=STAMP_ROLE,
               prov=f"stamp.b{bar}", local_key=key) for n in notes))


def stamp_spans(stamps: Sequence[WovenStamp]) -> tuple[tuple[Fraction, Fraction], ...]:
    """Each stamp's [start, end): the interior cadences, where the weave's gates read every hard kind."""
    return tuple((s.start, s.end) for s in stamps)


def pending_stamp(stamps: Sequence[WovenStamp], prefix: Sequence[Placed], before: Fraction) -> WovenStamp | None:
    """The first stamp the surface has not placed yet that starts before *before* (the next station's onset)."""
    placed: set[str] = {p.prov for p in prefix if p.role == STAMP_ROLE}
    return next((s for s in stamps if s.prov not in placed and s.start < before), None)


def _seatings(stamp: WovenStamp, last: dict[int, int]) -> list[tuple[Placed, ...]]:
    """The stamp's notes at every octave seat of its parts that keeps them in their order, nearest each part's previous
    pitch first (the planned seat first on a tie)."""
    parts: list[int] = sorted({p.voice for p in stamp.notes})
    first: dict[int, int] = {v: min((p for p in stamp.notes if p.voice == v), key=lambda p: p.onset).pitch for v in parts}
    out: list[tuple[int, int, tuple[Placed, ...]]] = []
    for order, shifts in enumerate(product(_SHIFTS, repeat=len(parts))):
        by: dict[int, int] = dict(zip(parts, shifts))
        notes = tuple(replace(p, pitch=p.pitch + by[p.voice]) for p in stamp.notes)
        lows = [min(p.pitch for p in notes if p.voice == v) for v in parts]
        highs = [max(p.pitch for p in notes if p.voice == v) for v in parts]
        if all(lows[i] > highs[i + 1] for i in range(len(parts) - 1)):
            cost: int = sum(abs(first[v] + by[v] - last[v]) for v in parts if v in last)
            out.append((cost, order, notes))
    return [notes for _cost, _order, notes in sorted(out, key=lambda t: (t[0], t[1]))]


def _scale(key: str) -> list[int]:
    """The pitch classes of *key*'s scale, degree 1 first (the harmonic minor: its V keeps the leading tone)."""
    root_pc, mode = parse_key(key=key)
    steps: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_HARMONIC_ST
    return [(root_pc + st) % 12 for st in steps]  # lawcheck: L028 pitch-class arithmetic, one unit


def _triad(key: str, bass: int) -> list[int]:
    """The pitch classes of the triad on *bass*'s degree in *key*, root first."""
    pcs: list[int] = _scale(key)
    i: int = min(range(7), key=lambda j: (bass - pcs[j]) % 12)  # lawcheck: L028 pitch-class arithmetic, one unit
    return [pcs[(i + k) % 7] for k in (0, 2, 4)]  # lawcheck: L028 diatonic degree wrap, an identity


def _chord_support(*, cx: WeaveComplex, block: list[Placed], voice: int, key: str, prev: int | None) -> list[Placed]:
    """The free *voice*'s support under the stamp in *block*: over each note of its lowest part (the clausula's bass),
    a held tone of that note's TRIAD (`_triad`: the leading tone of V included) in its lane, never a unison with a
    sounding part, the chord's third first and then any tone it lacks, nearest *prev*, gate-clean -- a rest where none
    is (Bob: a dominant with "no D# at all ... hollow and modal, not a cadence", AR)."""
    bass_voice: int = max({p.voice for p in block if p.role == STAMP_ROLE}, key=cx.parts.order.index)
    scale: list[int] = _scale(key)
    out: list[Placed] = []
    for b in sorted((p for p in block if p.voice == bass_voice and p.role == STAMP_ROLE), key=lambda p: p.onset):
        sounding = [p for p in block + out if p.voice != voice and p.onset <= b.onset < p.off]
        above = [p.pitch for p in sounding if cx.parts.above(p.voice, voice)]
        below = [p.pitch for p in sounding if cx.parts.above(voice, p.voice)]
        chord: list[int] = _triad(key, b.pitch)
        have: set[int] = {p.pitch % 12 for p in sounding}  # lawcheck: L028 pitch class, one unit
        lane = dwell_lane(band=cx.bands[voice], apex=None if cx.apex is None else cx.apex[voice],
                          upper=min(above, default=cx.bands[voice][1]), lower=max(below, default=cx.bands[voice][0]))
        struck: set[int] = {p.pitch for p in sounding}
        pitches = sorted((m for m in range(lane[0], lane[1] + 1) if m % 12 in chord and m not in struck),  # lawcheck: L028 pc
                         key=lambda m: (m % 12 != chord[1] or chord[1] in have, m % 12 in have,  # lawcheck: L028 pc
                                        abs(m - prev) if prev is not None else 0))
        compass = dict.fromkeys({p.voice for p in block} | {voice}, FULL_MIDI_RANGE)
        for m in pitches:
            note = Placed(pitch=m, onset=b.onset, duration=b.duration, voice=voice,
                          degree=scale.index(m % 12) + 1, role="dwell", prov=f"stamp/{voice}", local_key=key)  # lawcheck: L028 pc
            if not gate_faults(notes=to_notes(surface_sorted(block + out + [note]), key), metre=cx.metre,
                               compass=compass):
                out.append(note)
                prev = m
                break
    return out


def stamp_candidates(*, cx: WeaveComplex, stamp: WovenStamp, cursor: Fraction, last: dict[int, int],
                     grid: HarmonicGrid | None) -> Iterator[tuple[list[Placed], tuple]]:
    """The stamp at each octave seat (`_seatings`) with its chord filled in every part it leaves free -- none when the
    block before it ran into the cadence's bars (an ordinary dead end: the search backtracks)."""
    if cursor > stamp.start:
        return
    at: WeaveComplex = station_complex(cx=cx, grid=grid, onset=stamp.start)
    for seat, notes in enumerate(_seatings(stamp, last)):
        block: list[Placed] = list(notes)
        for voice in (v for v in at.parts.order if v not in {p.voice for p in notes}):
            block += _chord_support(cx=at, block=block, voice=voice, key=stamp.key, prev=last.get(voice))
        yield block, ("stamp", stamp.bar, seat)


def as_heard(block: Sequence[Placed], *, grid: HarmonicGrid | None, rests: tuple[PresenceRest, ...]) -> list[Placed]:
    """*block* as the plan sounds it: every woven note SOUNDED (the raises its slots warrant, ``weave_alteration``) and
    SILENCED in its planned rests (``weave_presence``) -- a stamp's own notes untouched, as the cadence renders them."""
    stamped: list[Placed] = [p for p in block if p.role == STAMP_ROLE]
    woven: list[Placed] = [p for p in block if p.role != STAMP_ROLE]
    return stamped + silenced(block=sounded(block=woven, grid=grid), rests=rests)
