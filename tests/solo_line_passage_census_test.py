"""THE SURFACE CENSUS of the passage engine (`docs/Tier3_Design/violin_prelude.md` S11.10 step 5, S11.11).

Every gate placement -- the six combination draws in B, G, B-flat and B minor, fourteen in all -- written by the
surface over EVERY walk and every colour its departure licenses, exactly (`tests/solo_line_passage_fixtures.py`):

  * the realisations are the walks times their licensed colours, S11.11's counts: 34,848 in B, G and B-flat early,
    43,362 in B and B-flat late, 24,090 in G late (its departure meets no falling fifth), 66,250 in B minor --
    563,216 over the gate, on step 4's 505,924 walks;
  * on every realisation, every re-fit finds its ranks, no three bars are identical, no pitch sounds three times
    running, D is the lowest note on the summit's slot 1 and T on the cadence's, the apex is the unique maximum,
    and the range lies inside the compass;
  * on every realisation the same draw placed a fifth lower on the instrument shifted a fifth down writes every
    bar a fifth lower (the swap test through the surface, S11.9).

Then SAMPLED LINES through the engine's own hooks (the Form's five, dispatched to the passage engine), the Form's
render and the real `check_piece` with the grid and P1 -- the compose's own content stream first: no error on any
line; `literal_repeat` without P1 on every line of a piece with an open-string PEDAL (G, B minor) and on none
without one (B, B-flat); the grid's chord at every bar the census's; and every emitted bar the surface's written
one, but the minor summit, whose run the speller raises into the leading tone.
"""
from __future__ import annotations

import functools

import pytest

from checker.piece_checker import check_piece as _check_piece
from common.domain import FramePlan
from composition_model.solo_line_frame import placed_frame
from tests.solo_line_frame_fixtures import COMPASS, OPEN_STRINGS, WALK_GRAMMAR, gate_placements
from tests.solo_line_passage_fixtures import (SCORING, SurfaceCensus, compose_stream, engine_line, sounded,
                                              surface_census, written)
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key
from theory.metre import bar_length

# S11.11: realisations (walk x M1 colour) per placement, by key and timing (either head length).
_REALISATIONS = {("B", "early"): 34848, ("B", "late"): 43362, ("G", "early"): 34848, ("G", "late"): 24090,
                 ("Bb", "early"): 34848, ("Bb", "late"): 43362, ("Bm", "early"): 66250}
_GATE_REALISATIONS, _GATE_WALKS = 563216, 505924
_SHIFT = -7
_FIFTH_BELOW = {"B": "E", "G": "C", "Bb": "Eb", "Bm": "Em"}
_PEDAL_KEYS = ("G", "Bm")          # S11.12: the gate keys whose pieces sound an open-string PEDAL
_SAMPLES = 6                       # sampled lines per placement: the compose's own stream, then streams 1..5


def _shifted(plan: FramePlan) -> FramePlan:
    return placed_frame(draw=plan.draw, home_key=_FIFTH_BELOW[plan.home_key],
                        open_strings=frozenset(p + _SHIFT for p in OPEN_STRINGS),
                        compass=(COMPASS[0] + _SHIFT, COMPASS[1] + _SHIFT), walk_grammar=WALK_GRAMMAR)


@functools.lru_cache(maxsize=None)
def _census(index: int) -> SurfaceCensus:
    _key, _draw, plan = gate_placements()[index]
    return surface_census(plan=plan, twin=_shifted(plan))


@pytest.mark.parametrize("index", range(14))
def check_every_realisation_holds_the_surface_laws(index: int) -> None:
    key, draw, _plan = gate_placements()[index]
    census = _census(index)
    assert census.realisations == _REALISATIONS[(key, draw.timing)], (
        f"{key} {draw.timing} h{draw.head}: {census.realisations} realisations on {census.walks} walks")


def check_the_gate_counts_are_s11_11s() -> None:
    censuses = [_census(index) for index in range(14)]
    assert (sum(c.walks for c in censuses), sum(c.realisations for c in censuses)) == (_GATE_WALKS,
                                                                                     _GATE_REALISATIONS)


@pytest.mark.parametrize("index", range(14))
def check_sampled_lines_through_the_engine_are_error_clean(index: int) -> None:
    key, draw, plan = gate_placements()[index]
    for content in (compose_stream(draw),) + tuple(range(1, _SAMPLES)):
        line = engine_line(draw=draw, home_key=key, content=content)
        grid, metre = line.spans.harmonic_grid, draw.metre
        faults = _check_piece(notes=line.notes, metre=metre, voice_ranges=SCORING.voice_compass(), harmonic_grid=grid,
                             voice_bodies=SCORING.voice_bodies(), open_strings=SCORING.voice_open_strings(),
                             cadence_onsets=())
        assert not [f for f in faults if f.severity == "error"], f"{key} stream {content}: {faults}"
        today = _check_piece(notes=line.notes, metre=metre, voice_ranges=SCORING.voice_compass(), harmonic_grid=grid,
                            voice_bodies=SCORING.voice_bodies(), open_strings=None, cadence_onsets=())
        assert any(f.kind == "literal_repeat" for f in today) == (key in _PEDAL_KEYS), (
            f"{key} stream {content}: literal_repeat without P1 is {[f for f in today if f.kind == 'literal_repeat']}")
        _holds_the_census_chords(plan=plan, grid=grid)
        _sounds_as_written(plan=plan, notes=line.notes, grid=grid)


def _holds_the_census_chords(*, plan: FramePlan, grid: object) -> None:
    """Every bar's chord in the grid is the census's for its root and colour."""
    bar = bar_length(metre=plan.draw.metre)
    for number in range(plan.walk.bars):
        slot = slot_at(grid=grid, onset=number * bar)
        census = sounded(key=slot.local_key, root=slot.root_pc, applied=slot.numeral.startswith("V/"))
        assert frozenset(slot.chord_pcs) == census, (
            f"bar {number + 1}: the grid sounds {sorted(slot.chord_pcs)} ({slot.numeral} in {slot.local_key}), the "
            f"census {sorted(census)}")


def _sounds_as_written(*, plan: FramePlan, notes: list, grid: object) -> None:
    """Every bar sounds the surface's written pitches, but the minor summit's run, raised into the leading tone."""
    bar = bar_length(metre=plan.draw.metre)
    summit = next(p.first_bar for p in plan.walk.phases if p.name == "summit")
    for number, pitches in enumerate(written(plan=plan, grid=grid), start=1):
        sounding = tuple(n.pitch for n in notes if n.onset // bar == number - 1)
        minor = parse_key(plan.home_key)[1] == "minor"
        assert sounding == pitches or (number == summit and minor), (
            f"bar {number}: sounds {sounding}, written {pitches}")
