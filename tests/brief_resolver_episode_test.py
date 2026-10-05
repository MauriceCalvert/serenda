"""The woven EPISODE keys (``brief.brief_resolver_episode``): ``episode_sequences`` and ``episode_idiom`` are names and
nothing else at the resolver -- a non-string is refused, absence is "" -- and a woven genre's ``episode_idiom`` rides
the brief and the model's spans onto its plan (``FormalPlan.episode_idiom``, design_fortspinnung.md S8.5.2), where the
FRAGEN pass would read it (stopped at S1a, design S8.7)."""
import pytest

from brief.brief_resolver_episode import resolve_episode_idiom, resolve_episode_sequences
from tests.woven_real_plans import IMITATIVE_GENRES, woven_plan


@pytest.mark.parametrize("resolve, key", [(resolve_episode_sequences, "episode_sequences"),
                                          (resolve_episode_idiom, "episode_idiom")])
def check_a_non_string_name_is_refused(resolve, key: str) -> None:
    with pytest.raises(AssertionError, match=key):
        resolve({key: 3})


@pytest.mark.parametrize("resolve, key", [(resolve_episode_sequences, "episode_sequences"),
                                          (resolve_episode_idiom, "episode_idiom")])
def check_a_name_or_its_absence_is_admitted(resolve, key: str) -> None:
    assert resolve({key: "a_population"}) == "a_population"
    assert resolve({}) == ""


@pytest.mark.parametrize("genre", IMITATIVE_GENRES)
def check_a_woven_genre_routes_its_idiom_block_onto_its_plan(genre: str) -> None:
    found = woven_plan(genre, 1)
    if found is None:
        pytest.skip(f"{genre} is not woven")
    assert found.spun.brief.episode_idiom, f"{genre}: a woven genre names its episode_idiom block"
    assert found.spun.plan.episode_idiom == found.spun.brief.episode_idiom
