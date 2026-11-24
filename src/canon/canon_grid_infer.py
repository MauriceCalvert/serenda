# Degree convention: 1-based. Duration convention: whole-note units.

"""The INFERRED harmonic grid (canon_engine.md R-5, spec S3.2) -- the harmony the strict pair
already states, read off it and written down so the free voices, the checker and the close all read
the same thing.

Every canon preset declared `harmonic_grid: ground` and every canon genre a four-degree ground the
pair does not follow: a REPORT the piece contradicts. The free bass then solved against a private
surrogate (one goal degree per journey phase), which is why `canon_engine.md` 11.9 could call the
bass a pump -- it was harmonising a plan nothing else in the piece agreed with.

The unit is the BEAT, because that is the unit the corpus implies harmony at: 82-94% of Bach's
canonic pair's ON-BEAT notes are chord tones of a single triad, while at the bar the same pair
sounds all seven degrees in 40% of its bars (canon_engine.md 11.9). A bar-wide reading would
therefore find nearly nothing and a beat-wide one finds the real chord.

The pair is asked for NOTHING: no cost, no veto, no target. The inference is a reading of what it
sounds, so the strict solve is untouched and stays byte-identical (design section 4 Stage B).

The grid uses the home key for single-key canons. A routed canon infers each slot in the key planned for that station.
"""

from fractions import Fraction

from common.domain import CadenceSpec, HarmonicGrid, Note
from planner.harmonic_planner_cadence import _cadence_bar_protos
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import resolve_protos
from theory.harmony_infer import implied_root
from theory.metre import bar_length, is_compound_metre
from weave.weave_note import Placed, to_notes

_COMPOUND_SUBUNITS: int = 3      # a compound beat is a DOTTED note: three of the denominator's


def inferred_unit_length(*, name: str, metre: tuple[int, int]) -> Fraction:
    """The window a `canon.inferred_unit` names, in whole notes: the metre's own beat (dotted in a
    compound metre, where the notated denominator is a sub-unit and not the beat), a half bar, or a
    whole bar. Refuses an unknown name with the legal set (L021)."""
    bar: Fraction = bar_length(metre=metre)
    if name == "beat":
        beat: Fraction = Fraction(1, metre[1])
        return beat * _COMPOUND_SUBUNITS if is_compound_metre(metre=metre) else beat
    if name == "half_bar":
        return bar / 2
    assert name == "bar", (
        f"canon inferred_unit must be 'beat', 'half_bar' or 'bar', got {name!r}; fix the preset")
    return bar


def _body_protos(
    *, notes: list[Note], key: str, unit: Fraction, beat: Fraction, body_end: Fraction,
    stations: tuple[tuple[Fraction, str], ...] = (),
    cadential_stations: bool = False,
) -> list[Proto]:
    """One proto per window of the body, its root the triad the pair implies there. A window in
    which NEITHER voice sounds inherits the previous root -- the harmony has not changed, the
    voices have simply stopped; the first window always carries the leader's own opening."""
    out: list[Proto] = []
    steps: int = int(body_end / unit)  # lawcheck: L028 a time span over a time window -- how many windows tile the body, a same-unit coordinate conversion
    previous: int | None = None
    last_key: str = key
    arrivals = dict(stations[1:]) if cadential_stations else {}
    for k in range(steps):
        lo: Fraction = k * unit
        hi: Fraction = lo + unit
        local_key = next((station_key for start, station_key in reversed(stations) if start <= lo), key)
        if local_key != last_key:
            previous = 1
            last_key = local_key
        sounding = [n for n in notes if n.onset < hi and n.onset + n.duration > lo]
        root: int = (
            implied_root(notes=sounding, window=(lo, hi), key=local_key, previous_root=previous,
                         beat=beat)
            if sounding else _inherited(previous=previous, lo=lo))
        arrival = arrivals.get(hi)
        if arrival is not None:
            local_key, root = arrival, 5
        elif lo in arrivals:
            root = 1
        out.append(Proto(start=lo, end=hi, local_key=local_key, root_degree=root, force_dominant=arrival is not None,
                         secondary_target=None, numeral_override=None, is_dominant_prep=False))
        previous = root
    return out


def _inherited(*, previous: int | None, lo: Fraction) -> int:
    assert previous is not None, (
        f"the canon's first inferred window at {lo} carries no sounding note, so there is nothing "
        f"to infer and nothing to inherit; the leader states the subject from the body's first "
        f"instant, so an empty opening window means the solved pair is wrong")
    return previous


def close_protos(
    *, cadences: list[CadenceSpec], body_end: Fraction, total: Fraction, metre: tuple[int, int],
) -> list[Proto]:
    """The appended close's protos, from the cadence planner's own builder: the close is composed
    outside the canon (`close_append`), so its harmony is the cadence's, never an inference. The
    builder takes the METRE because a stamped close's slots follow its template, which is keyed by
    metre (#0393)."""
    bl: Fraction = bar_length(metre=metre)
    out: list[Proto] = []
    for bar in range(int(body_end / bl) + 1, int(total / bl) + 1):  # lawcheck: L028 a time span over a bar length -- the bar index a time falls in, a same-unit coordinate conversion
        owners = [c for c in cadences if c.bar - c.bars < bar <= c.bar]
        assert len(owners) == 1, (
            f"appended close bar {bar} is owned by {len(owners)} cadence(s) {owners}; the close "
            f"engine appends exactly the final cadence past the body (close_append)")
        out.extend(_cadence_bar_protos(bar=bar, cadence=owners[0], metre=metre))
    return out


def infer_grid(
    *, placed: list[Placed], key: str, unit: Fraction, metre: tuple[int, int],
    body_end: Fraction, cadences: list[CadenceSpec], total: Fraction,
    stations: tuple[tuple[Fraction, str], ...] = (),
    cadential_stations: bool = False,
) -> HarmonicGrid:
    """The grid the pair implies over the body, in the planned station keys, and the appended close's own
    cadence harmony after it."""
    notes: list[Note] = to_notes(placed, key)
    protos: list[Proto] = _body_protos(
        notes=notes, key=key, unit=unit, beat=Fraction(1, metre[1]), body_end=body_end, stations=stations,
        cadential_stations=cadential_stations)
    protos += close_protos(cadences=cadences, body_end=body_end, total=total, metre=metre)
    grid = HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))
    assert grid.slots[0].start == 0 and grid.slots[-1].end == total and all(
        a.end == b.start for a, b in zip(grid.slots, grid.slots[1:])), (
        f"the inferred grid must tile [0, {total}) contiguously; it runs "
        f"{grid.slots[0].start}..{grid.slots[-1].end} over {len(grid.slots)} slots")
    return grid
