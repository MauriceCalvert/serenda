"""Seed-draw the composing metre from the genre's available mined metres.

Metre is not a hard-coded genre constant (HARD-CODED MUSICAL PARAMETERS FORBIDDEN, operator):
a genre whose mined cell vocabulary attests several metres has the SEED pick one, so a prelude
is a different metre per seed instead of always 4/4. A genre with no metre-carrying mine keeps
its declared metre (a minuet is 3/4 by definition), so the rule is universal in mechanism but
moves only the genres the corpus gives a choice.

Drawn ONCE here, BEFORE tempo (which derives from the metre) and carried on
``ResolvedBrief.metre`` -- the executor draws no metre (A005). It is a sibling of the resolver's
other seed draws (home key, archetype, exordium, idiom), on its own salted stream. The palette
is ``device_schedule_cells.mined_metres``, which returns only metres a cell can be drawn in, so
this draw cannot pick a metre ``draw_cell`` then fails to satisfy.
"""
from __future__ import annotations

import random

from common.constants import PIECE_VALID_METRE_DENOMINATORS, SEED_FORM_METRE_SALT
from composition_model.device_schedule_metre_palette import mined_metres
from planner.peer_rhythm_source import profiled_metres


def resolve_metre(*, merged: dict, seed: int) -> tuple[int, int]:
    """The piece's composing metre: the seed's pick from the genre's available mined metres, or
    the genre's declared metre when its mine attests none.

    The palette is the genre's figure-pool metres INTERSECTED with the metres the corpus profiled
    a two-voice peer rhythm for (`profiled_metres`). Both sides are mined: a metre is offered only
    where Bach wrote the figure AND the corpus states enough two-voice bars to measure its rhythm.
    That intersection is what drops 8/4 -- attested by one Adagio-sourced cell but below the
    peer-rhythm profiling floor -- on corpus grounds, so the seed never draws a metre the renderer
    would then throw on (L021). A genre with no figure pool (a dance) keeps its declared metre.

    Deterministic (A005): one draw off ``seed + SEED_FORM_METRE_SALT``. A single-metre palette
    (every non-prelude genre today) resolves to that metre for every seed, so this is a no-op
    wherever the corpus gives no choice."""
    declared = merged.get("metre")
    assert (
        isinstance(declared, list)
        and len(declared) == 2
        and all(isinstance(x, int) for x in declared)
        and declared[1] in PIECE_VALID_METRE_DENOMINATORS
    ), (
        f"genre declares metre {declared!r}; it must be a list of two ints with denominator in "
        f"{sorted(PIECE_VALID_METRE_DENOMINATORS)} (this is the fallback metre when the genre's "
        f"mine attests none)"
    )
    # An operator RULING may retire a metre a Form cannot carry well (prelude_arch's 9/8: its wide
    # bar turns the pedal arpeggio into a bare looping oscillation, operator ear 2026-08-19). It is
    # a per-genre ear verdict, not a tuning, so it lives in the genre YAML.
    excluded: set[tuple[int, int]] = {
        (int(m[0]), int(m[1])) for m in merged.get("metre_exclude", []) or []
    }
    pool: tuple[tuple[int, int], ...] = mined_metres(str(merged.get("schedule_type", "") or ""))
    profiled = profiled_metres()
    palette: tuple[tuple[int, int], ...] = (
        tuple(m for m in pool if m in profiled and m not in excluded) if pool else ()
    )
    assert palette or not pool, (
        f"genre's figure pool attests metres {sorted(pool)}, but after the peer-rhythm profile "
        f"({sorted(profiled)}) and the metre_exclude ruling ({sorted(excluded)}) none remain; a "
        f"spun_dialogue genre cannot render a metre with no peer-rhythm profile (L021), and the "
        f"exclusion must not empty the palette. Re-mine, or relax metre_exclude."
    )
    choices: tuple[tuple[int, int], ...] = palette or ((declared[0], declared[1]),)
    return random.Random(seed + SEED_FORM_METRE_SALT).choice(choices)
