# Degree convention: 1-based. Duration convention: whole-note units.

"""One accompanying line solved key area by key area (`accompany_frame`), each area by the shared free-line solve
(`canon.canon_free_line`) in its own key frame (docs/Tier3_Design/trio_continuo.md S3).

A producer states only what is its own -- its `Voicing` (part, register anchor, compass, which fixed lines lie under
it, root or third seats) and its `AreaGrid` builder (when it attacks, which attacks pull to a seat, which chord tones
are hard, which attacks sound) -- and this module chains the areas. The first opens on its first harmony's seat; each
closes toward the next area's first seat (the last toward *close_midi*) with a SOFT knot (`FreeLine.soft_close`: a seat
chosen without the fixed lines can force a repeat or a perfect into it, measured 2026-10-03 on 5 of 16 seeds), which
it does not sound; the next area opens, pinned, on the pitch that knot actually took, so the joins agree.
"""
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from canon.canon_free_line import FreeGrid, FreeLine, solve_free_line, unraised_compass
from canon.canon_free_neighbours import nearest_pos
from common.domain import HarmonicGrid
from register.skeleton import key_pos_midi
from theory.grid_harmony import slot_at
from weave.weave_note import Placed

from accompany.accompany_repeat import ornament_repeat_gate
from accompany.accompany_frame import KeyArea, clear_seat, false_relations, seat_at

_DEGREES_PER_OCTAVE: int = 7


@dataclass(frozen=True)
class Voicing:
    """Who the line is: its part, trace label, register anchor (MIDI), compass, the fixed parts under it, and whether
    its seats are the chord's third (the support) or its root (the walking bass)."""
    part: int
    prov: str
    anchor: int
    band: tuple[int, int]
    below: frozenset[int]
    third: bool
    common_tones: bool = False   # a repeated pitch is a held common tone (a chordal support), never on a walking line
    # Judge the false relation over each note's whole SLOT, not only while the other notes sound with it: the
    # cantus variation's walk under a tune that raises a degree mid-slot (Scarborough's B natural over V), where a
    # B-flat a beat away is the clash Bob named. False judges only while the other notes sound.
    slot_relations: bool = False
    compass: tuple[int, int] | None = None


@dataclass(frozen=True)
class AreaGrid:
    """One area's attacks over [area.start, area.end): onsets, durations, a seat pull per onset (True: pull toward the
    seat of the harmony sounding there), a hard chord tone per onset, and whether the onset SOUNDS (False: a rest the
    line is voice-led through but never plays)."""
    onsets: tuple[Fraction, ...]
    durations: tuple[Fraction, ...]
    pulls: tuple[bool, ...]
    hard: tuple[bool, ...]
    sounds: tuple[bool, ...]
    # Per onset, further degrees the line pays for sounding there (priced by the solver, never filtered: operator
    # ruling 2026-10-07), set by the grid's CALLER (the cantus variation's walk:
    # a note tied over a beat must be a tone of that beat's chord, and a beat under a tune's passing note must be
    # consonant with it; Bob 2026-10-05). None for the whole grid is every grid before it.
    avoid: tuple[frozenset[int], ...] | None = None


def _avoids(*, over: list[Placed], g: AreaGrid, v: Voicing, area: KeyArea, grid: HarmonicGrid) -> list[frozenset[int]]:
    """Per onset, the degrees a false relation prices: over the note's own span, or over its whole slot."""
    return [false_relations(over=over, onset=o, end=o + d, key=area.key, grid=grid) if not v.slot_relations else
            false_relations(over=over, onset=slot_at(grid=grid, onset=o).start, end=slot_at(grid=grid, onset=o).end,
                            key=area.key, grid=grid) for o, d in zip(g.onsets, g.durations)]


def _base0(*, key: str, anchor: int, compass: tuple[int, int] | None) -> int:
    """Use the nearest playable tonic as level zero in the area's pitch coordinates."""
    pm = key_pos_midi(key)
    positions = range(12 * _DEGREES_PER_OCTAVE)
    available = [p for p in positions if compass is None or compass[0] <= pm(p) <= compass[1]]
    assert available, f"No notes in {key} fit the accompaniment compass {compass}."
    tonics = [p for p in available if p % _DEGREES_PER_OCTAVE == 0]  # lawcheck: L028 diatonic pitch class
    return min(tonics or available, key=lambda p: (abs(pm(p) - anchor), p))


def _beat_pairs(onsets: tuple[Fraction, ...], beat: Fraction) -> tuple[bool, ...]:
    """Per onset: a beat whose previous beat is the onset two back -- where a line moving in 8ths can double a fixed
    line on two consecutive beats with a passing note between, which consecutive-onset parallels never see (Bob
    2026-10-03, the bass recorder doubling the viol on the beat). A line attacking once per beat has none."""
    return tuple(i >= 2 and o % beat == 0 and onsets[i - 2] == o - beat for i, o in enumerate(onsets))


def _area(*, fixed: list[Placed], area: KeyArea, g: AreaGrid, v: Voicing, grid: HarmonicGrid,
          metre: tuple[int, int], open_midi: int, close_midi: int, knot_end: Fraction | None,
          ornament_history: list[Placed] | None) -> tuple[list[Placed], int]:
    """The line over one area, its closing knot (at area.end, not sounded) dropped with its rests; and the pitch that
    knot took, where the next area opens. The knot's window pays for the false relations over the next area's first
    attack, [area.end, *knot_end*) (None: the last area, closing toward the stamped close), so it avoids them wherever
    it can.

    A raise is declared by its slot (`raised_natural_pcs`) and `false_relations` reads the slot at area.end, so this
    frame's degrees are judged as `spell_line` will spell the knot there."""
    pm = key_pos_midi(area.key)
    compass = unraised_compass(compass=v.compass, grid=grid, onsets=g.onsets + (area.end,))
    base0 = _base0(key=area.key, anchor=v.anchor, compass=compass)

    def pl(midi: int) -> int:
        return nearest_pos(pm=pm, midi=midi) - base0

    seats: list[int | None] = [seat_at(grid=grid, onset=o, third=v.third, near=v.anchor, band=v.band) if pull
                               else None for o, pull in zip(g.onsets, g.pulls)]
    end: Fraction = area.end if knot_end is None else knot_end
    over: list[Placed] = [p for p in fixed if area.start <= p.onset + p.duration and p.onset < end]
    knot_avoid: frozenset[int] = frozenset() if knot_end is None else false_relations(
        over=over, onset=area.end, end=knot_end, key=area.key, grid=grid)
    free = FreeGrid(onsets=g.onsets + (area.end,), durations=g.durations + (g.durations[-1],),
                    figures=tuple(None if m is None else pl(m) for m in seats) + (pl(close_midi),),
                    hard=g.hard + (False,),
                    avoid=tuple(a | b for a, b in zip(_avoids(over=over, g=g, v=v, area=area, grid=grid),
                                                      g.avoid or (frozenset(),) * len(g.onsets))) + (knot_avoid,),
                    beats=_beat_pairs(g.onsets + (area.end,), Fraction(1, metre[1])))
    line = FreeLine(voice=v.part, prov=v.prov, key=area.key, base0=base0, below=v.below, local_key=area.key,
                    open_pl=pl(open_midi), close_pl=pl(close_midi), soft_close=True, common_tones=v.common_tones,
                    no_loops=True, compass=compass)
    gate = None if ornament_history is None else ornament_repeat_gate(
        history=ornament_history, onsets=free.onsets, sounds=g.sounds,
        midi=lambda level: pm(base0 + level), grid=grid, metre=metre)
    solved: list[Placed] = solve_free_line(fixed=fixed, free=free, line=line, grid=grid, metre=metre, history_gate=gate)
    return [p for p, sounds in zip(solved[:-1], g.sounds) if sounds], solved[-1].pitch


def solve_line(*, fixed: list[Placed], areas: tuple[KeyArea, ...], grid_of: Callable[[KeyArea], AreaGrid],
               v: Voicing, grid: HarmonicGrid, metre: tuple[int, int], close_midi: int,
               ornament_history: list[Placed] | None = None) -> list[Placed]:
    """The accompanying line over every area, chained through the seams (module docstring)."""
    out: list[Placed] = []
    grids: list[AreaGrid] = [grid_of(area) for area in areas]
    for area, g in zip(areas, grids):
        assert g.onsets and g.onsets[0] == area.start, (
            f"{v.prov}: the key area {area.key} [{area.start}, {area.end}) opens with no attack on its first onset; "
            f"an area's line is pinned there (its opening seat)")
    # Each area's opening seat, clear of the lines over its first attack (the first is pinned there; every later one
    # is the seat the previous area's soft knot is pulled to).
    seats: list[int] = [clear_seat(grid=grid, onset=a.start, end=a.start + g.durations[0], over=fixed, key=a.key,
                                   third=v.third, near=v.anchor, band=v.band) for a, g in zip(areas, grids)]
    opening: int = seats[0]
    for i, (area, g) in enumerate(zip(areas, grids)):
        last: bool = i == len(areas) - 1
        notes, opening = _area(fixed=fixed, area=area, g=g, v=v, grid=grid, metre=metre, open_midi=opening,
                               close_midi=close_midi if last else seats[i + 1],
                               knot_end=None if last else area.end + grids[i + 1].durations[0],
                               ornament_history=None if ornament_history is None else ornament_history + out)
        out += notes
    return out
