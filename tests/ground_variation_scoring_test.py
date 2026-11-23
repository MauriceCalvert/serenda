"""Ground variation scoring uses a dedicated four-part foundation."""

import pytest

from brief.brief_resolver import resolve
from brief.brief_scoring_compatibility import IncompatibleScoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR


@pytest.mark.parametrize(
    "scoring,count,layout",
    [
        ({}, 3, "ground"),
        ({"voice_count": 4}, 4, "toccata"),
        ({"consort": "recorder_trio"}, 3, None),
        ({"consort": "recorder_quartet"}, 4, None),
    ],
)
def check_ground_variation_counts(scoring: dict, count: int, layout: str | None) -> None:
    brief = resolve(GENRES_DIR, AFFECTS_DIR, {"genre": "passacaglia", **scoring})
    assert (brief.voice_count, brief.consort_layout) == (count, layout)


@pytest.mark.parametrize("layout", ["four_fixed", "four_hands", "four_duo"])
def check_ground_variation_refuses_a_shared_foundation(layout: str) -> None:
    with pytest.raises(IncompatibleScoring, match="staff assignment|own player or actuator"):
        resolve(GENRES_DIR, AFFECTS_DIR,
                {"genre": "passacaglia", "consort": "harpsichord", "consort_layout": layout})
