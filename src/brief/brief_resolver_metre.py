"""Seed-draw the composing metre from the genre's available mined metres.

Metre is not a hard-coded genre constant (HARD-CODED MUSICAL PARAMETERS FORBIDDEN, operator):
a genre whose mined cell vocabulary attests several metres has the SEED pick one, so a prelude
is a different metre per seed instead of always 4/4. A genre with no metre-carrying mine keeps
its declared metre (a minuet is 3/4 by definition), so the rule is universal in mechanism but
moves only the genres the corpus gives a choice.

Drawn ONCE here, BEFORE tempo (which derives from the metre) and carried on
``ResolvedBrief.metre`` -- the executor draws no metre (A005). A Form that follows a model piece
pins that piece's metre instead (``CompositionModel.pinned_metre``, asked first by the resolver),
and this draw is skipped for it. It is a sibling of the resolver's
other seed draws (home key, archetype, exordium, idiom), on its own salted stream. The palette
is ``device_schedule_cells.mined_metres``, which returns only metres a cell can be drawn in, so
this draw cannot pick a metre ``draw_cell`` then fails to satisfy.

The CLOSE is the other thing a metre must be able to carry. A piece whose Form closes on a real
Bach final (`CompositionModel.final_running_subdivision` not None) is offered only the metres in
which that final can be drawn for ITS mode, running note value and voice count
(`cadence.final_coverage.final_drawable`, which reads the draw's own walk). The metre pools were
cleared against MAJOR closes, while the vocabulary is thinner in minor and thinner again with more
voices (at a 16th surface: no two-voice minor 9/8 close, no three-voice minor 2/2, 2/4 or 6/8), so
without this filter a minor piece could draw a metre whose final then threw mid-plan -- the Em
seed-34 prelude drew 2/4 when no minor 2/4 final passed the surface filter. A declared metre is
held to the same test, and refused HERE, naming the gap, when it fails.
"""
from __future__ import annotations

import random
from fractions import Fraction

from cadence.final_coverage import FinalCoverageSeat, final_drawable
from common.constants import PIECE_VALID_METRE_DENOMINATORS, SEED_FORM_METRE_SALT
from composition_model.device_schedule_metre_palette import mined_metres
from planner.peer_rhythm_source import profiled_metres


def metre_palette(
    *, merged: dict, mode: str, final_surface: Fraction | None, voice_count: int, authentic_frame: bool, seat: FinalCoverageSeat | None = None,
) -> tuple[tuple[int, int], ...]:
    """The metres a piece of this genre, mode and voice count may be drawn in, in pool order.

    The figure-pool metres INTERSECTED with the metres the corpus profiled a two-voice peer rhythm
    for (`profiled_metres`), less the genre's `metre_exclude` rulings. Both sides are mined: a metre
    is offered only where Bach wrote the figure AND the corpus states enough two-voice bars to
    measure its rhythm -- which is what drops 8/4 (one Adagio-sourced cell, below the profiling
    floor). A genre with no figure pool (a dance) offers its declared metre alone.

    Then the CLOSE (module docstring): with a `final_surface`, only metres whose final can be drawn
    for `mode` at that running note value and `voice_count` remain -- under the Form's
    `authentic_frame` (`CompositionModel.final_frame_authentic`), the close's own walk. Never empty
    -- an empty palette throws, naming what emptied it."""
    declared = merged.get("metre")
    assert (
        isinstance(declared, list)
        and len(declared) == 2
        and all(isinstance(x, int) for x in declared)
        and declared[1] in PIECE_VALID_METRE_DENOMINATORS
    ), (
        f"genre declares metre {declared!r}; it must be a list of two ints with denominator in "
        f"{sorted(PIECE_VALID_METRE_DENOMINATORS)} (the metre a genre whose mine attests none is "
        f"composed in)"
    )
    # An operator RULING may retire a metre a Form cannot carry well -- a per-genre ear verdict, not
    # a tuning, so it lives in the genre YAML (praeludium's 3/8, #0476).
    excluded: set[tuple[int, int]] = {
        (int(m[0]), int(m[1])) for m in merged.get("metre_exclude", []) or []
    }
    pool: tuple[tuple[int, int], ...] = mined_metres(str(merged.get("schedule_type", "") or ""))
    profiled = profiled_metres()
    assert pool or declared[1] != 16, (
        "A sixteenth-denominator metre needs a genre figure pool with compatible material."
    )
    renderable: tuple[tuple[int, int], ...] = (
        tuple(m for m in pool if m in profiled and m not in excluded) if pool
        else ((declared[0], declared[1]),)
    )
    assert renderable, (
        f"genre's figure pool attests metres {sorted(pool)}, but after the peer-rhythm profile "
        f"({sorted(profiled)}) and the metre_exclude ruling ({sorted(excluded)}) none remain; a "
        f"spun_dialogue genre cannot render a metre with no peer-rhythm profile (L021), and the "
        f"exclusion must not empty the palette. Re-mine, or relax metre_exclude."
    )
    closable: tuple[tuple[int, int], ...] = tuple(
        m for m in renderable
        if final_surface is None
        or final_drawable(mode=mode, metre=m, subdivision=final_surface, voice_count=voice_count,
                          authentic_frame=authentic_frame, seat=seat))
    assert closable, (
        f"no metre this genre can render ({sorted(renderable)}) has a Bach final a {mode} "
        f"{voice_count}-voice piece running at {final_surface} can close on: the close would throw "
        f"(no fallback, L030). Choose another mode or voice count for this genre, or widen its "
        f"metres or the finals vocabulary (tools/research/extract_bach_finals.py)."
    )
    return closable


def resolve_metre(
    *, merged: dict, brief: dict, seed: int, mode: str, final_surface: Fraction | None,
    voice_count: int, authentic_frame: bool, seat: FinalCoverageSeat | None = None,
    variable_bar_metre: bool = False,
) -> tuple[int, int]:
    """The piece's composing metre: the BRIEF's own metre when it states one, else the seed's
    pick from `metre_palette`.

    Deterministic (A005): one draw off ``seed + SEED_FORM_METRE_SALT``. A single-metre palette
    (every genre with no figure pool) resolves to that metre for every seed, so the draw is a
    no-op wherever the corpus gives no choice.

    **A brief PINS (#0478).** Every compose writes a `.brief` naming the metre it drew, and a
    re-compose from that file (`publish.cmd`) must reproduce the piece. Before this the stated
    metre was read only as the fallback for a genre with NO figure pool, so on a drawing genre
    the seed re-drew and the file's own value was silently ignored -- which reproduces the piece
    only while the palette is unchanged. It changed on 2026-09-17, when the prelude's close
    filter unlocked 2/2 and 9/8, and nothing but a note-identity check would have caught it.

    The pin is held to the same test the palette applies to everything else: a metre this genre
    cannot render, or whose Bach final cannot be drawn for this mode and voice count, is REFUSED
    here naming the gap -- never silently replaced by a draw (L021). The CLI's inline
    `--genre` path states no metre, so it keeps the draw untouched."""
    stated: object = brief.get("metre")
    if variable_bar_metre:
        pair = stated if stated is not None else merged["metre"]
        assert isinstance(pair, (list, tuple)) and len(pair) == 2, "Expected a time signature as two integers."
        top, bottom = pair
        assert type(top) is int and top > 0 and type(bottom) is int and bottom in PIECE_VALID_METRE_DENOMINATORS, (
            f"Invalid time signature {pair!r}.")
        metre = (top, bottom)
        assert final_surface is None or final_drawable(
            mode=mode, metre=metre, subdivision=final_surface, voice_count=voice_count,
            authentic_frame=authentic_frame, seat=seat,
        ), f"No final cadence is available in {top}/{bottom} for this {mode} {voice_count}-voice scoring."
        return metre
    choices: tuple[tuple[int, int], ...] = metre_palette(
        merged=merged, mode=mode, final_surface=final_surface, voice_count=voice_count,
        authentic_frame=authentic_frame, seat=seat)
    if stated is None:
        rng = random.Random(seed + SEED_FORM_METRE_SALT)
        if seat is None:
            return rng.choice(choices)
        palette = metre_palette(merged=merged, mode=mode, final_surface=final_surface, voice_count=voice_count,
                                authentic_frame=authentic_frame)
        lead = rng.choice(palette)
        other = [metre for metre in palette if metre != lead]
        rng.shuffle(other)
        return next(metre for metre in (lead, *other) if metre in choices)
    pinned: tuple[int, int] = (int(stated[0]), int(stated[1]))   # type: ignore[index]
    assert pinned in choices, (
        f"the brief pins metre {pinned[0]}/{pinned[1]}, which this genre cannot compose in: it "
        f"offers {sorted(choices)} for a {mode} {voice_count}-voice piece"
        f"{'' if final_surface is None else f' closing at {final_surface}'}. A stated metre is "
        f"pinned, not a preference to fall back from (#0478, L021) -- state one of those, or "
        f"widen the genre's pool / the finals vocabulary (tools/research/extract_bach_finals.py)")
    return pinned
