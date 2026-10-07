# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Interior cadences on the woven path: the plan's interior cadence STAMPS as fixed blocks of the weave's search.

A woven genre that plans interior cadences (`continuous_flow: false` with `carry_interior_cadence: true`, the
invention's own ruling: "the motor should THIN, not HALT", #0490's running comma) has each interior stamp rendered
once by the cadence stage's own sound (`driver_weave_attempt.interior_stamps`), at bars the entry plan already keeps clear.
The weave places it as a fixed block: the search marches INTO the stamp, seats each of the stamp's parts at the octave
nearest that part's own previous pitch (`_SHIFTS`; Bob: the bass "climbs into each inner cadence and leaves it
bottomless", AP, AQ), and fills the cadence's chord in every part the stamp leaves free
(`weave_stamp_chord.chord_support`: each bass note of the clausula carries its triad in the stamp's key, V then I, the
supports taking the tones it lacks, never the leading tone in two parts at once; Bob heard a free support's stray tone turn i into "C/E ... not a cadence", AO). The woven body carries the
placed stamp; the cadence stage then stamps only the final (`driver`).

Bach's trio sonatas carry an interior PAC every ~12 bars (0.57 per 10 bars, 1-9 a movement), his organ trios every
~8 (0.72): output/nvoice_parts/t2/design_interior_cadence.md.
"""
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product

from common.domain import HarmonicGrid, Note
from common.domain_presence import PresenceRest
from weave.weave_alteration import sounded
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weave_presence import silenced
from weave.weave_stamp_chord import STAMP_ROLE, chord_support, thirdless_arrival
from weave.weave_station_key import station_complex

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


def stamp_candidates(*, cx: WeaveComplex, stamp: WovenStamp, cursor: Fraction, last: dict[int, int],
                     grid: HarmonicGrid | None) -> Iterator[tuple[list[Placed], tuple]]:
    """The stamp at each octave seat (`_seatings`) with its chord filled in every part it leaves free -- none when the
    block before it ran into the cadence's bars (an ordinary dead end: the search backtracks). A seating whose
    resolution, as heard, sounds no third of the tonic is not offered (his R7, 2026-10-05: a PAC's I keeps its third;
    `weave_stamp_chord.thirdless_arrival`) -- the support's leading tone may then drop to the third, as Bach's trio
    sonatas do at interior PACs: BWV 1079 Allegro bar 45, B4 to E-flat4 in C minor
    (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S18)."""
    if cursor > stamp.start:
        return
    at: WeaveComplex = station_complex(cx=cx, grid=grid, onset=stamp.start)
    for seat, notes in enumerate(_seatings(stamp, last)):
        block: list[Placed] = list(notes)
        for voice in (v for v in at.parts.order if v not in {p.voice for p in notes}):
            block += chord_support(cx=at, block=block, voice=voice, key=stamp.key, prev=last.get(voice))
        heard: list[Placed] = as_heard(block, grid=grid, rests=cx.rests)
        if thirdless_arrival(key=stamp.key, stamp_notes=notes, end=stamp.end, heard=heard) is None:
            yield block, ("stamp", stamp.bar, seat)


def as_heard(block: Sequence[Placed], *, grid: HarmonicGrid | None, rests: tuple[PresenceRest, ...]) -> list[Placed]:
    """*block* as the plan sounds it: every woven note SOUNDED (the raises its slots warrant, ``weave_alteration``) and
    SILENCED in its planned rests (``weave_presence``) -- a stamp's own notes untouched, as the cadence renders them."""
    stamped: list[Placed] = [p for p in block if p.role == STAMP_ROLE]
    woven: list[Placed] = [p for p in block if p.role != STAMP_ROLE]
    return stamped + silenced(block=sounded(block=woven, grid=grid), rests=rests)
