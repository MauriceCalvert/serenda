"""Compose a full fortspinnung prelude THROUGH compose() (item 1a.1).

The fortspinnung tour's length is EMERGENT (its spun legs), but the bar-centric
formal planner fixes total_bars up front; this entry reconciles them. It runs the
tower once to measure the sounded end offset, rounds up to whole bars, and passes
that total_bars to driver.compose() so the phrase grid and the section checker
align with the notes (a shorter total_bars would orphan the tail). The real work
is the FortspinnungModel behind the ``fortspinnung`` genre; this is the thin
caller that supplies the pre-computed total_bars. The operator's audition CLI
lives in tools/fortspinnung_audition.py.
"""

import math
from pathlib import Path

from common.constants import HUMANISATION_DEFAULT_PROFILE
from composition_model.fortspinnung_plan import compose_tower
from driver import ComposeResult, compose
from figuration.fortspinnung.keys import key_from_name
from theory.metre import bar_length

# The fortspinnung genre metre (data/genres/fortspinnung.genre.yaml). Kept here to
# size total_bars before resolve(); the model re-asserts it against the resolved
# brief.metre, so any divergence fails loud rather than orphaning notes.
_METRE: tuple[int, int] = (4, 4)


def fortspinnung_total_bars(home_key: str, seed: int) -> int:
    """The whole-bar count the grand tour in ``home_key`` occupies (rounded up),
    for the head this ``seed`` selects -- matching what the model renders."""
    # compose_tower is the SAME call render_tower makes, so the pre-computed length
    # matches exactly (form, final_repeats and the seed-picked head all agree).
    _events, _plan, _head, end = compose_tower(key_from_name(home_key), seed)
    return math.ceil(end / bar_length(metre=_METRE))


def compose_fortspinnung(
    *,
    home_key: str,
    seed: int = 42,
    output_dir: Path | None = None,
    trace: bool = True,
    humanise_profile: str | None = HUMANISATION_DEFAULT_PROFILE,
    tempo_bpm: int | None = None,
) -> ComposeResult:
    """Compose the full-length fortspinnung prelude in ``home_key`` through the
    shared pipeline (dynamics, engraving, humanisation). The ``seed`` picks the
    form and the head, so a different seed is a genuinely different prelude.
    ``tempo_bpm`` (default None = the genre tempo) overrides the PLAYBACK
    tempo only -- the composed notes are unchanged; the humanisation pass
    recomputes its ms-calibrated nuances against the new tempo (the audition
    tempo knob, operator 2026-07-05)."""
    return compose(
        {"genre": "fortspinnung", "seed": seed, "home_key": home_key},
        output_dir=output_dir,
        tempo_bpm=tempo_bpm,
        total_bars=fortspinnung_total_bars(home_key, seed),
        trace=trace,
        humanise_profile=humanise_profile,
    )
