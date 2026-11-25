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

THE COPY LAWS (C3, `cello_prelude_passage.md` S12) each genre's `census_laws` declares hold on every realisation
of its gate (the cello declares `fresh_entry`, `close` and `pedal_holds`), and each ships its must-reject on the
placement its `census_laws` must-reject names: the same placement on the tip's records (`pedal_holds` all `once`,
`refit.fall: least_motion`) breaks `fresh_entry` and `close` -- its arrival re-sounds the statement -- and the carry
order the synthesis refused (the arrival entering on an approach bar's strands over T) breaks `close`; the placement
walked on `once` breaks `pedal_holds`. Must accept: the committed surface on a fixed walk keeps both strand laws.

Then SAMPLED LINES through the engine's own hooks (the Form's five, dispatched to the passage engine), the Form's
render and the real `check_piece` with the grid and P1 -- the compose's own content stream first, on the seed's
frame drawn whole (`drawn_placements`: its pooled lengths and drawn figures, violin_prelude.md S13.10): no error on
any line; for a slice with fixed figures, `literal_repeat` without P1 on every line of a piece with an open-string
PEDAL (the genre's `pedal_keys`) and on none without one, and for a slice drawing its figures, every such loop on an
open-string pedal's bars (an open pin, or a fall over an open-string bass: P1's own scope); the grid's chord at every bar the census's; and every emitted bar
the surface's written one, but the minor summit, whose run the speller raises into the leading tone.
"""
from __future__ import annotations

import functools
from dataclasses import replace

import pytest


from checker.pair_scope import formation_scope
from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults
from common.domain import FramePlan
from common.formation_load import load_formation
from composition_model.solo_line_frame_keys import ONCE
from composition_model.solo_line_passage import bar_parts, surface
from composition_model.solo_line_passage_ranks import LEAST_MOTION
from tests.solo_line_frame_fixtures import (CENSUS_LAWS, PassageGenre, combination_draw, declaring, drawn_combination,
                                            drawn_placements, each_genre, each_placement, fifth_lower,
                                            gate_placements, key_at, place, placement_of)
from tests.solo_line_passage_fixtures import (CLOSE, FRESH, HOLDS, SurfaceCensus, census_under, compose_stream,
                                              copy_laws, engine_line, first_walk, rules, scoring_of, sounded,
                                              surface_census, written)
from composition_model.solo_line_frame_walk import realised_triad
from composition_model.solo_line_walk_anchors import natural_scale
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
    key, draw, plan = drawn_placements(genre)[index]
    scoring = scoring_of(genre)
    generated = rules(genre).surface.figure_rules is not None
    bar = bar_length(metre=draw.metre)
    open_bars = {b for p in plan.passages if p.pin_kind == "open" or p.bass in genre.open_strings
                 for b in range(p.first_bar, p.last_bar + 1)}
    for content in (compose_stream(draw),) + tuple(range(1, _SAMPLES)):
        line = engine_line(genre, draw=draw, home_key=key, content=content)
        grid, metre = line.spans.harmonic_grid, draw.metre
        faults = _check_piece(notes=line.notes, metre=metre, voice_ranges=scoring.voice_compass(), harmonic_grid=grid,
                             pairs=formation_scope(load_formation("solo_1")), open_strings=scoring.voice_open_strings(),
                             cadence_onsets=())
        assert not [f for f in faults if f.severity == "error"], f"{key} stream {content}: {faults}"
        today = _check_piece(notes=line.notes, metre=metre, voice_ranges=scoring.voice_compass(), harmonic_grid=grid,
                            pairs=formation_scope(load_formation("solo_1")), open_strings=None, cadence_onsets=())
        repeats = [f for f in today if f.kind == "literal_repeat"]
        if generated:
            # Drawn figures (violin_prelude.md S13.10): whether a drawn cycle loops over an open-string pedal -- an open
            # pin, or a fall over an open-string bass -- is the draw's, so what holds is that every loop P1 spares
            # starts on such a pedal's bars, never elsewhere.
            loose = [f for f in repeats if int(f.onset / bar) + 1 not in open_bars]  # lawcheck: L028 same unit
            assert not loose, f"{key} stream {content}: literal_repeat off an open-string pedal: {loose}"
        else:
            assert bool(repeats) == (key in genre.expected.pedal_keys), (
                f"{key} stream {content}: literal_repeat without P1 is {repeats}")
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


# ------------------------------------------------------------------------------------------ the copy laws (C3)
def _placed(genre: PassageGenre) -> object:
    """The placement the genre's `census_laws` must-reject names, placed under the committed rules."""
    key, combination = placement_of(genre.expected.must_reject["census_laws"]["placement"])
    return place(genre, draw=combination_draw(genre, combination), home_key=key)


def _tips(genre: PassageGenre) -> tuple[object, object]:
    """The same placement on the TIP's records: the walk on V1's guard alone (nothing unheld), the surface on
    `least_motion` with every pedal `once`."""
    plan, frame = _placed(genre), rules(genre)
    tip = replace(frame, pedal_holds={name: ONCE for name in frame.pedal_holds},
                  surface=replace(frame.surface, fall_refit=LEAST_MOTION))
    return replace(plan, walk=replace(plan.walk, unheld={})), tip


@pytest.mark.parametrize("genre", each_genre())
def check_a_genre_declares_known_copy_laws(genre: PassageGenre) -> None:
    assert set(genre.expected.census_laws) <= set(CENSUS_LAWS)


@pytest.mark.parametrize("genre", declaring("census_laws"))
def check_the_fresh_entry_law_refuses_the_tips_arrival(genre: PassageGenre) -> None:
    plan, tip = _tips(genre)
    with pytest.raises(AssertionError, match="census law fresh_entry: bar .*, the first bar of arrival"):
        census_under(genre, plan=plan, twin=None, frame=tip, laws=(FRESH,))


@pytest.mark.parametrize("genre", declaring("census_laws"))
def check_the_close_law_refuses_the_tip_and_the_carry(genre: PassageGenre) -> None:
    """The tip's arrival re-sounds the statement's first bar, exactly: `close` refuses it. The carry order (E1's,
    refused by the synthesis) entered the arrival on an approach bar's strands over T -- the approach's second bar,
    re-bassed, on the committed surface of a fixed walk: `close` refuses it too, and passes the walk as written."""
    plan, tip = _tips(genre)
    with pytest.raises(AssertionError, match=r"census law close: bar .* \(arrival\) re-sounds"):
        census_under(genre, plan=plan, twin=None, frame=tip, laws=(CLOSE,))
    plan, frame = _placed(genre), rules(genre)
    walk = first_walk(genre, plan)
    keys = [key_at(plan, b) for b in range(1, plan.walk.bars + 1)]
    chords = [realised_triad(key=k, root=natural_scale(parse_key(k))[d - 1]) for k, d in zip(keys, walk)]
    _bars, states = surface(plan=plan, rules=frame, chords=chords)
    parts = bar_parts(plan=plan, rules=frame)
    cadence = next(a.first_bar for a in plan.walk.arch if a.name == "close")
    approach = next(p for p in plan.passages if p.role == "approach")
    carried = list(states)
    carried[cadence - 1] = (plan.tonic,) + states[approach.first_bar][1:]

    def run(voicings: list, laws: tuple[str, ...]) -> None:
        heard: frozenset = frozenset()
        for part in (p for p in parts if p.passage is not None and p.passage.figure == "fall"):
            heard = copy_laws(laws=laws, plan=plan, part=part, voicing=voicings[part.bar - 1], heard=heard,
                              cadence=cadence)

    run(list(states), (FRESH, CLOSE))
    with pytest.raises(AssertionError, match=rf"census law close: bar {cadence} \(arrival\) re-sounds"):
        run(carried, (CLOSE,))


@pytest.mark.parametrize("genre", declaring("census_laws"))
def check_the_pedal_holds_law_refuses_the_walk_on_once(genre: PassageGenre) -> None:
    """The placement walked on V1's guard alone -- some walk holds into a bar its pedal's committed rule refuses --
    and the law, reading the committed rule, refuses it."""
    plan, _tip = _tips(genre)
    with pytest.raises(AssertionError, match="census law pedal_holds: bar .* is entered by a hold"):
        census_under(genre, plan=plan, twin=None, frame=rules(genre), laws=(HOLDS,))
