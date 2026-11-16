# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Episodes: a certified sequence model marched by step, two voices weaving over a dwell.

An episode is where the texture travels. A sequence model is a pair of half-bar cells (a top and
a bottom, drawn from the complex) that stays counterpoint-clean over ``copies`` diatonic copies
when the seat is held and the transposition level steps by ``direction`` each copy -- so the whole
figure marches (descending toward a relaxation, ascending toward an arrival). The two weaving
voices carry the cells; the third HOLDS a dwell tone per the dwell law (weave_dwell). Cells (not
whole lines) are the episode currency because a half-bar cell is portable at half-bar stride (the
metre-anchoring law: its internal dissonances are sub-beat).

This module is the TABLE -- which cell pairs march clean, certified under unbounded ranges. Marching
one into notes against a complex's real seats, and deciding WHICH voice holds each copy, is
`weave_march` (``episode_notes`` with the roles given, ``march_notes`` with them rotated).
"""
from collections.abc import Iterator
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_gate import cheapest_first, clean_tier
from weave.weave_line import WeaveLine, sliced
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat_octave_for, seatable

Model = tuple[WeaveLine, WeaveLine, int]  # (top cell, bottom cell, direction)
# A model certified at the PLAN's copy levels (`sequence_models_at`, woven episodes 2026-10-03) carries this in its
# direction slot: its levels are the plan's, handed beside it to every realisation.
PLANNED: int = 0


def _base_name(line: WeaveLine) -> str:
    return line.name.split("[")[0]


def half_bar_cells(cx: WeaveComplex) -> list[WeaveLine]:
    """Every contiguous cell of the complex whose duration is exactly half a bar -- the
    beat-to-beat-portable episode currency."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    cells: list[WeaveLine] = []
    for line in cx.lines:
        for i in range(len(line.degrees)):
            acc: Fraction = Fraction(0)
            for j in range(i, len(line.degrees)):
                acc += line.durations[j]
                if acc == half:
                    cells.append(sliced(line, i, j + 1))
                    break
                if acc > half:
                    break
    return cells


def _outer_parts(cx: WeaveComplex) -> tuple[int, int]:
    """The top and bottom parts in the vertical order (``cx.parts``): where the model's top and
    bottom cells seat and sound."""
    return cx.parts.order[0], cx.parts.order[-1]


def _march(cx: WeaveComplex, top: WeaveLine, bot: WeaveLine, direction: int,
           copies: int, seat_top: int, seat_bot: int, onset: Fraction,
           levels: tuple[int, ...] | None = None) -> list[Placed]:
    top_part, bottom_part = _outer_parts(cx)
    stride: Fraction = top.total
    out: list[Placed] = []
    for c in range(copies):
        level: int = direction * c if levels is None else levels[c]
        base: Fraction = onset + c * stride
        out += realize_line(line=top, key=cx.key, seat_octave=seat_top, level=level, voice=top_part, pace=cx.pace_for(top_part, top.name),
                            onset=base, role=top.name, prov=f"seq.c{c}.top")
        out += realize_line(line=bot, key=cx.key, seat_octave=seat_bot, level=level,
                            voice=bottom_part, pace=cx.pace_for(bottom_part, bot.name), onset=base, role=bot.name, prov=f"seq.c{c}.bot")
    return out


def sequence_models_at(cx: WeaveComplex, levels: tuple[int, ...]) -> list[Model]:
    """The (top cell, bottom cell, PLANNED) models that march clean at the plan's copy *levels* (woven episodes,
    2026-10-03; `weave_march_plan`) -- `sequence_models`' certification with the levels given instead of a direction's
    step, in its pair order."""
    top_part, bottom_part = _outer_parts(cx)
    unbounded: dict[int, tuple[int, int]] = dict.fromkeys(cx.parts.order, FULL_MIDI_RANGE)
    tiered: list[tuple[Model, int | None]] = []
    for top, bot, st, sb in _seated_pairs(cx, top_part, bottom_part):
        placed = _march(cx, top, bot, PLANNED, len(levels), st, sb, Fraction(0), levels=levels)
        tiered.append(((top, bot, PLANNED),
                       clean_tier(notes=to_notes(surface_sorted(placed), cx.key), metre=cx.metre, compass=unbounded)))
    return cheapest_first(tiered)


def _seated_pairs(cx: WeaveComplex, top_part: int,
                  bottom_part: int) -> Iterator[tuple[WeaveLine, WeaveLine, int, int]]:
    """Every (top cell, bottom cell, top seat, bottom seat) of two different lines whose cells seat in the outer parts'
    bands at level 0, in `half_bar_cells` order."""
    cells: list[WeaveLine] = half_bar_cells(cx)
    for top in cells:
        for bot in cells:
            if _base_name(top) == _base_name(bot):
                continue
            if not (seatable(line=top, key=cx.key, level=0, band=cx.bands[top_part])
                    and seatable(line=bot, key=cx.key, level=0, band=cx.bands[bottom_part])):
                continue
            yield (top, bot,
                   seat_octave_for(line=top, key=cx.key, level=0, band=cx.bands[top_part], centre=cx.centres[top_part]),
                   seat_octave_for(line=bot, key=cx.key, level=0, band=cx.bands[bottom_part],
                                   centre=cx.centres[bottom_part]))


def sequence_models(cx: WeaveComplex, copies: int = 3) -> list[Model]:
    """The (top cell, bottom cell, direction) triples that march clean over ``copies`` stepped
    copies (every part of the complex unbounded -- counterpoint only). The top cell seats in the top
    part's band and centre, the bottom cell in the bottom part's (the parts' vertical order,
    ``cx.parts``); the level steps each copy so the figure travels. A cell that fits its part's band at
    no octave (a wide cell in a narrow compass: the organ pedal's C..d') is no model for that part."""
    top_part, bottom_part = _outer_parts(cx)
    unbounded: dict[int, tuple[int, int]] = dict.fromkeys(cx.parts.order, FULL_MIDI_RANGE)
    tiered: list[tuple[Model, int | None]] = []
    for top, bot, st, sb in _seated_pairs(cx, top_part, bottom_part):
        for direction in (-1, 1):
            placed = _march(cx, top, bot, direction, copies, st, sb, Fraction(0))
            tiered.append(((top, bot, direction), clean_tier(notes=to_notes(surface_sorted(placed), cx.key),
                                                             metre=cx.metre, compass=unbounded)))
    return cheapest_first(tiered)

