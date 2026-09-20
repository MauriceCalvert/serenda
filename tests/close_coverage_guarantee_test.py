"""THE GUARANTEE: no shipped genre can draw a metre its final cannot be drawn in.

The Em seed-34 prelude threw mid-plan at `draw_retrieved_final` -- "no Bach final fits mode=minor
metre=2/4" -- because the metre draw never asked whether the close existed. The brief resolver now
offers only metres `cadence.final_coverage.final_drawable` admits; this check holds every genre on
the roster to it, over the whole space a compose can reach:

  * every genre file (`data/genres/*.yaml`, parameterised -- M010 names no genre);
  * every affect (any affect may be passed to any genre: `--affect`), which decides the rhythmic
    archetype and therefore whether the Form closes on a retrieved Bach final at all;
  * BOTH modes (an affect sets one, a `--home-key` can set the other);
  * every metre the resolver would offer that piece, at the genre's own voice count and grain;
  * a spread of seeds, through the planner's own final draw (`draw_final_cadence`);
  * **the genre's own COMPASSES** (#0481). A retrieved gesture moves by whole octaves, so the
    instrument it is seated on decides whether it can be placed at all, and the draw now rejects
    one that cannot be. That makes the compass part of the coverage question: a genre whose
    instrument leaves no seatable final must fail HERE, not at an operator's compose.

A genre/affect/mode whose palette the close empties fails here, as a refusal message from
`metre_palette`, not in an operator's compose. It is deliberately not a statement about brief
overrides the roster does not ship (a `voice_count` or `base_subdivision` a genre never declares):
those are refused at resolve time, naming the gap (`metre_seed_test`).
"""
from pathlib import Path

import pytest

from brief.brief_resolver import _resolve_flow_knobs, resolve, resolve_genre_point
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_metre import metre_palette
from common import voice_layout
from common.constants import CADENCE_TEMPLATES_PATH
from driver_pipeline import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from cadence.cadence_retrieval import seatable_in
from planner.cadence_final_draw import (
    FinalCadenceRequest, draw_final_cadence, key_tonic_pc,
)

_GENRE_FILES: list[Path] = sorted(GENRES_DIR.glob("*.yaml"))
_AFFECT_NAMES: list[str] = sorted(p.stem for p in AFFECTS_DIR.glob("*.yaml"))
# One home key per mode: the draw reads only the key's MODE (the gesture is transposed after).
_KEY_OF_MODE: dict[str, str] = {"major": "C", "minor": "Am"}
_SEEDS: tuple[int, ...] = (1, 34, 1000, 4093)


def check_the_roster_and_the_affects_are_not_empty() -> None:
    """The guarantee below is vacuous over an empty roster."""
    assert _GENRE_FILES, f"no genre files under {GENRES_DIR}"
    assert _AFFECT_NAMES, f"no affect files under {AFFECTS_DIR}"


@pytest.mark.parametrize("genre_file", _GENRE_FILES, ids=lambda p: p.stem)
def check_every_offered_metre_closes(genre_file: Path) -> None:
    """For this genre, every affect and mode is offered a non-empty palette, and the final draws in
    every metre of it, for every seed tried."""
    _brief, genre = resolve_genre_point(genres_dir=GENRES_DIR, brief={"genre": genre_file.stem})
    merged: dict = genre.merged
    # The genre's own instrument, through the driver's one scoring authority -- a consort, an
    # instrumentation, or the keyboard default. It depends on the genre alone (not the affect,
    # mode, metre or seed), so it is resolved once and reused across the sweep below (#0481).
    compasses: tuple[tuple[int, int], ...] = voice_layout.body_compasses(
        scoring=_resolve_scoring(
            brief=resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                          brief={"genre": genre_file.stem, "home_key": "C", "seed": 1}),
            humanise_profile=None)[0])
    continuous_flow: bool = _resolve_flow_knobs(merged)[0]
    base_subdivision: int = int(merged.get("base_subdivision", 16))
    for affect_name in _AFFECT_NAMES:
        affect = resolve_affect(affects_dir=AFFECTS_DIR, affect_name=affect_name)
        surface = genre.model.final_running_subdivision(
            rhythmic_archetype=affect.rhythmic_archetype, continuous_flow=continuous_flow,
            base_subdivision=base_subdivision)
        for mode, key in _KEY_OF_MODE.items():
            palette = metre_palette(
                merged=merged, mode=mode, final_surface=surface, voice_count=genre.voice_count)
            assert palette, (genre_file.stem, affect_name, mode)
            if surface is None:
                continue  # a template close or none: no retrieved final to draw
            for metre in palette:
                for seed in _SEEDS:
                    final = draw_final_cadence(
                        request=FinalCadenceRequest(
                            local_key=key, metre=metre, voice_count=genre.voice_count,
                            final_family=str(merged.get("final_family", "authentic")),
                            running_subdivision=surface, seed=seed, compasses=compasses),
                        templates_path=CADENCE_TEMPLATES_PATH)
                    assert final.retrieved is not None, (genre_file.stem, affect_name, mode, metre)
                    # #0481: the drawn final must be SEATABLE in those compasses, which is what
                    # `draw_final_cadence` filtered for -- restated here so the guarantee covers
                    # the seat and not only the existence of a final.
                    assert seatable_in(
                        final=final.retrieved, tonic_pc=key_tonic_pc(key=key),
                        compasses=compasses, shared=genre.voice_count == 2), (
                        genre_file.stem, affect_name, mode, metre, seed, compasses)
