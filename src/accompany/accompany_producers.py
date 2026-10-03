# Degree convention: 1-based. Duration convention: whole-note units.

"""The two producers of an accompanying part, one per `constants_formation.ACCOMPANY_KINDS` value
(docs/Tier3_Design/trio_continuo.md S3): each states its Voicing and its grid; `accompany_line` solves it.

ORDER. The support is composed FIRST, against the leads, and the walk second, against the leads and the support: the
walk is the line that moves between the beats, so it is the one whose every 8th must be checked against the support
held over it (Bob 2026-10-03, the viol's passing 8ths rubbing a semitone against the bass recorder's held crotchets
when the support was solved over a finished walk and saw it only on the beats).

REGISTER. The walking bass anchors on its part's DRAWN home (`PartHomes`: the formation's `bound`, Bach's trio-bass
compass position, which the close seats on too). The support has no Bach target (its only corpus layer is BWV 1039's
editorial realisation, trio_continuo.md S1), so it is anchored where the ruling puts it: midway between the bass's
home and the lower lead's median.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants_formation import ACCOMPANY_WALK
from common.domain import HarmonicGrid, Note
from common.domain_part_homes import PartHomes
from weave.weave_note import Placed

from accompany.accompany_frame import KeyArea, median_pitch, placed, seat_at
from accompany.accompany_grids import support_grid, walk_grid
from accompany.accompany_line import Voicing, solve_line


@dataclass(frozen=True)
class Context:
    """What every producer reads: the piece so far (the core's notes, the close stamped past *body_end*), the leads
    as fixed lines, the parts already produced, the key areas, the grid, the metre, the compasses, the parts' drawn
    homes and which part each producer composes."""
    notes: list[Note]
    leads: list[Placed]
    produced: dict[int, list[Placed]]
    areas: tuple[KeyArea, ...]
    grid: HarmonicGrid
    metre: tuple[int, int]
    body_end: Fraction
    compass: dict[int, tuple[int, int]]
    homes: PartHomes
    kinds: dict[int, str]


def _clamped(midi: int, band: tuple[int, int]) -> int:
    return min(max(midi, band[0]), band[1])


def _close_midi(ctx: Context, v: Voicing) -> int:
    """Where the line lands at the body's end: the first note the stamped close gives its part there, else its seat."""
    at: list[int] = [n.pitch for n in ctx.notes if n.voice == v.part and n.onset == ctx.body_end]
    return at[0] if at else seat_at(grid=ctx.grid, onset=ctx.body_end, third=v.third, near=v.anchor, band=v.band)


def _lower_lead_median(ctx: Context) -> int:
    return min(median_pitch([p for p in ctx.leads if p.voice == voice]) for voice in {p.voice for p in ctx.leads})


def _bass_home(ctx: Context) -> int:
    """The walking bass's drawn home; refused when its formation draws it none (the walk is anchored nowhere else)."""
    walks: list[int] = [part for part, kind in ctx.kinds.items() if kind == ACCOMPANY_WALK]
    assert len(walks) == 1, f"the accompaniment is voiced over ONE walking bass; the formation names {walks}"
    return ctx.homes.centre(walks[0])


def _fixed(ctx: Context) -> list[Placed]:
    """The leads and every part produced so far, its stamped close included."""
    produced: list[Placed] = [p for line in ctx.produced.values() for p in line]
    closes: list[Placed] = placed([n for n in ctx.notes if n.voice in ctx.produced and n.onset >= ctx.body_end])
    return ctx.leads + produced + closes


def support(ctx: Context, part: int) -> list[Placed]:
    """The support under the leads, midway between the bass's home and the lower lead: one hard chord tone per beat."""
    band = ctx.compass[part]
    v = Voicing(part=part, prov="accompany.support", band=band, below=frozenset(), third=True, common_tones=True,
                anchor=_clamped((_bass_home(ctx) + _lower_lead_median(ctx)) // 2, band))
    lead_onsets: list[Fraction] = sorted({p.onset for p in ctx.leads})
    beat: Fraction = Fraction(1, ctx.metre[1])
    return solve_line(fixed=_fixed(ctx), areas=ctx.areas, v=v, grid=ctx.grid, metre=ctx.metre,
                      grid_of=lambda area: support_grid(area=area, beat=beat, lead_onsets=lead_onsets),
                      close_midi=_close_midi(ctx, v))


def walk(ctx: Context, part: int) -> list[Placed]:
    """The walking bass under the leads and the support, on its drawn home."""
    band = ctx.compass[part]
    v = Voicing(part=part, prov="accompany.walk", band=band, below=frozenset(), third=False,
                anchor=_clamped(_bass_home(ctx), band))
    beat: Fraction = Fraction(1, ctx.metre[1])
    return solve_line(fixed=_fixed(ctx), areas=ctx.areas, v=v, grid=ctx.grid, metre=ctx.metre,
                      grid_of=lambda area: walk_grid(area=area, grid=ctx.grid, beat=beat),
                      close_midi=_close_midi(ctx, v))
