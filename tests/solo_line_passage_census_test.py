"""THE SURFACE CENSUS of the passage engine (`docs/Tier3_Design/violin_prelude.md` S11.10 step 5, S11.11), for every
genre on the engine (the harness, `tests/solo_line_frame_fixtures.py`: each count is the genre's expectation file's).

Every gate placement -- each combination draw placed in each gate key of its mode (the violin's: six draws in B, G,
B-flat and B minor, fourteen placements) -- written by the surface over EVERY walk and every colour its departure
licenses, exactly (`tests/solo_line_passage_fixtures.py`):

  * the realisations are the walks times their licensed colours, the counts the design measured (the violin's,
    S11.11: 34,848 in B, G and B-flat early, 43,362 in B and B-flat late, 24,090 in G late -- its departure meets no
    falling fifth -- 66,250 in B minor; 563,216 over the gate, on step 4's 505,924 walks);
  * on every realisation, every re-fit finds its ranks, no three bars are identical, no pitch sounds three times
    running, D is the lowest note on the summit's slot 1 and T on the cadence's, the apex is the unique maximum,
    and the range lies inside the compass;
  * on every realisation the same draw placed a fifth lower on the instrument shifted a fifth down writes every
    bar a fifth lower (the swap test through the surface, S11.9; `fifth_lower`).

Then SAMPLED LINES through the engine's own hooks (the Form's five, dispatched to the passage engine), the Form's
render and the real `check_piece` with the grid and P1 -- the compose's own content stream first: no error on any
line; `literal_repeat` without P1 on every line of a piece with an open-string PEDAL (the genre's `pedal_keys`; the
violin's G and B minor) and on none without one; the grid's chord at every bar the census's; and every emitted bar
the surface's written one, but the minor summit, whose run the speller raises into the leading tone.
"""
from __future__ import annotations

import functools

import pytest

from checker.piece_checker import check_piece as _check_piece
from common.domain import FramePlan
from tests.solo_line_frame_fixtures import (PassageGenre, drawn_combination, each_genre, each_placement, fifth_lower,
                                            gate_placements)
from tests.solo_line_passage_fixtures import (SurfaceCensus, compose_stream, engine_line, scoring_of, sounded,
                                              surface_census, written)
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key
from theory.metre import bar_length

_SAMPLES = 6                       # sampled lines per placement: the compose's own stream, then streams 1..5


@functools.lru_cache(maxsize=None)
def _census(genre: PassageGenre, index: int) -> SurfaceCensus:
    _key, _draw, plan = gate_placements(genre)[index]
    return surface_census(genre, plan=plan, twin=fifth_lower(genre, plan))


@pytest.mark.parametrize("genre, index", each_placement())
def check_every_realisation_holds_the_surface_laws(genre: PassageGenre, index: int) -> None:
    key, draw, _plan = gate_placements(genre)[index]
    census = _census(genre, index)
    assert census.realisations == genre.expected.placements[(key, drawn_combination(draw))].realisations, (
        f"{key} {draw.timing} h{draw.head}: {census.realisations} realisations on {census.walks} walks")


@pytest.mark.parametrize("genre", each_genre())
def check_the_gate_counts_are_s11_11s(genre: PassageGenre) -> None:
    censuses = [_census(genre, index) for index in range(len(genre.expected.placements))]
    assert (sum(c.walks for c in censuses), sum(c.realisations for c in censuses)) == (
        genre.expected.gate_walks, genre.expected.gate_realisations)


@pytest.mark.parametrize("genre, index", each_placement())
def check_sampled_lines_through_the_engine_are_error_clean(genre: PassageGenre, index: int) -> None:
    key, draw, plan = gate_placements(genre)[index]
    scoring = scoring_of(genre)
    for content in (compose_stream(draw),) + tuple(range(1, _SAMPLES)):
        line = engine_line(genre, draw=draw, home_key=key, content=content)
        grid, metre = line.spans.harmonic_grid, draw.metre
        faults = _check_piece(notes=line.notes, metre=metre, voice_ranges=scoring.voice_compass(), harmonic_grid=grid,
                             voice_bodies=scoring.voice_bodies(), open_strings=scoring.voice_open_strings(),
                             cadence_onsets=())
        assert not [f for f in faults if f.severity == "error"], f"{key} stream {content}: {faults}"
        today = _check_piece(notes=line.notes, metre=metre, voice_ranges=scoring.voice_compass(), harmonic_grid=grid,
                            voice_bodies=scoring.voice_bodies(), open_strings=None, cadence_onsets=())
        assert any(f.kind == "literal_repeat" for f in today) == (key in genre.expected.pedal_keys), (
            f"{key} stream {content}: literal_repeat without P1 is {[f for f in today if f.kind == 'literal_repeat']}")
        _holds_the_census_chords(plan=plan, grid=grid)
        _sounds_as_written(genre, plan=plan, notes=line.notes, grid=grid)


def _holds_the_census_chords(*, plan: FramePlan, grid: object) -> None:
    """Every bar's chord in the grid is the census's for its root and colour."""
    bar = bar_length(metre=plan.draw.metre)
    for number in range(plan.walk.bars):
        slot = slot_at(grid=grid, onset=number * bar)
        census = sounded(key=slot.local_key, root=slot.root_pc, applied=slot.numeral.startswith("V/"))
        assert frozenset(slot.chord_pcs) == census, (
            f"bar {number + 1}: the grid sounds {sorted(slot.chord_pcs)} ({slot.numeral} in {slot.local_key}), the "
            f"census {sorted(census)}")


def _sounds_as_written(genre: PassageGenre, *, plan: FramePlan, notes: list, grid: object) -> None:
    """Every bar sounds the surface's written pitches, but the minor summit's run, raised into the leading tone."""
    bar = bar_length(metre=plan.draw.metre)
    summit = next(p.first_bar for p in plan.walk.phases if p.name == "summit")
    for number, pitches in enumerate(written(genre, plan=plan, grid=grid), start=1):
        sounding = tuple(n.pitch for n in notes if n.onset // bar == number - 1)
        minor = parse_key(plan.home_key)[1] == "minor"
        assert sounding == pitches or (number == summit and minor), (
            f"bar {number}: sounds {sounding}, written {pitches}")
