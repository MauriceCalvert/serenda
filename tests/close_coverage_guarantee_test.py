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
  * **every TONIC of the mode** (#0522). The compass filter above is key-dependent: a retrieved
    final is transposed by a pitch-class delta, so WHICH key the piece is in decides where the
    gesture lands and therefore whether any whole-octave shift holds it in compass. `--home-key`
    names any of the twelve, and `metre_palette` -- the resolver's coverage predicate -- is
    deliberately compass- and key-BLIND, so nothing upstream of the draw can see this. Only the
    sweep can.

A genre/affect/mode whose palette the close empties fails here, as a refusal message from
`metre_palette`, not in an operator's compose. It is deliberately not a statement about brief
overrides the roster does not ship (a `voice_count` or `base_subdivision` a genre never declares):
those are refused at resolve time, naming the gap (`metre_seed_test`).
"""
from pathlib import Path

import pytest
import yaml

from brief.brief_formation_keys import project_formation_keys
from mix.consort import load_consort_binding

from brief.brief_resolver import _resolve_flow_knobs, resolve, resolve_genre_point
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_metre import metre_palette
from common.close_order import close_compasses
from common.constants import CADENCE_TEMPLATES_PATH
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from cadence.cadence_retrieval import seatable_in
from planner.cadence_final_draw import (
    FinalCadenceRequest, draw_final_cadence, key_tonic_pc,
)

# An ASSEMBLY preset (`form: assembly`, e.g. sonata_da_chiesa, 0cd8dbfd9) composes other genres' movements and draws no
# final of its own; its file carries the Composer's `home_key` default, which the genre resolver refuses by design.
_GENRE_FILES: list[Path] = [p for p in sorted(GENRES_DIR.glob("*.yaml"))
                            if yaml.safe_load(p.read_text(encoding="utf-8")).get("form") != "assembly"]
_AFFECT_NAMES: list[str] = sorted(p.stem for p in AFFECTS_DIR.glob("*.yaml"))
# One reference key per mode: APPROPRIATENESS reads the key's mode alone (the gesture is
# transposed after), so the seed sweep runs on this one key.
_KEY_OF_MODE: dict[str, str] = {"major": "C", "minor": "Am"}
_SEEDS: tuple[int, ...] = (1, 34, 1000, 4093)
# The SEAT, unlike appropriateness, is key-dependent (#0522/#0481) -- see the module docstring.
# Internal spelling is sharp (CLAUDE.md, definitions.md S9).
_TONICS: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_KEYS_OF_MODE: dict[str, tuple[str, ...]] = {
    "major": _TONICS, "minor": tuple(f"{t}m" for t in _TONICS)}


def _key_seed_draws(*, mode: str) -> tuple[tuple[str, int], ...]:
    """The (key, seed) pairs one metre is swept over: the reference key at every seed, plus every
    OTHER tonic of the mode at one seed.

    One seed is enough for the key half because whether a seatable final EXISTS cannot depend on
    the seed -- the walk starts at the seeded index and visits the whole pool
    (`cadence_retrieval.outer_frame_finals`), so an empty walk is empty from every start. The seed
    half stays on the reference key, where it tests WHICH final each variant lands on."""
    reference: str = _KEY_OF_MODE[mode]
    return tuple((reference, seed) for seed in _SEEDS) + tuple(
        (key, _SEEDS[0]) for key in _KEYS_OF_MODE[mode] if key != reference)


def check_the_roster_and_the_affects_are_not_empty() -> None:
    """The guarantee below is vacuous over an empty roster."""
    assert _GENRE_FILES, f"no genre files under {GENRES_DIR}"
    assert _AFFECT_NAMES, f"no affect files under {AFFECTS_DIR}"


@pytest.mark.parametrize("genre_file", _GENRE_FILES, ids=lambda p: p.stem)
def check_every_offered_metre_closes(genre_file: Path) -> None:
    """For this genre, every affect and mode is offered a non-empty palette, and the final draws in
    every metre of it, for every seed tried."""
    _brief, genre = resolve_genre_point(genres_dir=GENRES_DIR, brief={"genre": genre_file.stem})
    # The genre at its own consort: its per-formation keys projected on that consort's formation (KB3.4).
    consort = genre.merged.get("consort")
    merged: dict = project_formation_keys(
        merged=genre.merged, source=genre_file.name,
        formation=None if consort is None else load_consort_binding(
            consort, voice_count=genre.voice_count).formation.name)
    # The genre's own instrument, through the driver's one scoring authority -- a consort or the
    # default binding -- in the close order the draw is asked with
    # (`FinalCadenceRequest.compasses`, the parts core's K6). It depends on the genre alone (not the
    # affect, mode, metre or seed), so it is resolved once and reused across the sweep below (#0481).
    compasses: tuple[tuple[int, int], ...] = close_compasses(
        scoring=_resolve_scoring(
            brief=resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                          brief={"genre": genre_file.stem, "seed": 1}),
            humanise_profile=None)[0])
    continuous_flow: bool = _resolve_flow_knobs(merged)[0]
    base_subdivision: int = int(merged.get("base_subdivision", 16))
    for affect_name in _AFFECT_NAMES:
        affect = resolve_affect(affects_dir=AFFECTS_DIR, affect_name=affect_name)
        surface = genre.model.final_running_subdivision(
            rhythmic_archetype=affect.rhythmic_archetype, continuous_flow=continuous_flow,
            base_subdivision=base_subdivision)
        for mode in _KEY_OF_MODE:
            palette = metre_palette(
                merged=merged, mode=mode, final_surface=surface, voice_count=genre.voice_count,
                authentic_frame=genre.model.final_frame_authentic())
            assert palette, (genre_file.stem, affect_name, mode)
            if surface is None:
                continue  # a template close or none: no retrieved final to draw
            for metre in palette:
                for key, seed in _key_seed_draws(mode=mode):
                    final = draw_final_cadence(
                        request=FinalCadenceRequest(
                            local_key=key, metre=metre, voice_count=genre.voice_count,
                            final_family=str(merged.get("final_family", "authentic")),
                            running_subdivision=surface, seed=seed,
                            authentic_frame=genre.model.final_frame_authentic(), compasses=compasses),
                        templates_path=CADENCE_TEMPLATES_PATH)
                    assert final.retrieved is not None, (genre_file.stem, affect_name, mode, metre)
                    # #0481: the drawn final must be SEATABLE in those compasses, which is what
                    # `draw_final_cadence` filtered for -- restated here so the guarantee covers
                    # the seat and not only the existence of a final. The seat convention is the
                    # final's own row's (`RetrievedFinal.line_source`, S1.0 C16), not the genre's
                    # voice count.
                    assert seatable_in(
                        final=final.retrieved, tonic_pc=key_tonic_pc(key=key),
                        compasses=compasses), (
                        genre_file.stem, affect_name, key, metre, seed, compasses)
