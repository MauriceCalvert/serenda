"""Compose a full fortspinnung prelude THROUGH compose() (item 1a.1).

The fortspinnung tour's length is EMERGENT (its spun legs). The model self-sizes
to it: FortspinnungModel.resolve_total_bars returns the tour's own bar count and
ignores any requested total_bars (operator ruling 2026-07-06), and the driver
feeds that to the planner before it plans. So this entry is now a thin,
length-agnostic caller -- it names the genre/home/seed and lets the model decide
the length; passing total_bars here would be ignored anyway. The operator's
audition CLI lives in tools/fortspinnung_audition.py.
"""

from pathlib import Path

from common.constants import HUMANISATION_DEFAULT_PROFILE
from driver import ComposeResult, compose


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
    ``total_bars`` is not passed: the model self-sizes to the emergent tour
    length. ``tempo_bpm`` (default None = the genre tempo) overrides the PLAYBACK
    tempo only -- the composed notes are unchanged; the humanisation pass
    recomputes its ms-calibrated nuances against the new tempo (the audition
    tempo knob, operator 2026-07-05)."""
    return compose(
        {"genre": "fortspinnung", "seed": seed, "home_key": home_key},
        output_dir=output_dir,
        tempo_bpm=tempo_bpm,
        trace=trace,
        humanise_profile=humanise_profile,
    )
