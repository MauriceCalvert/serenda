"""A thematic itinerary seats the owed devices on the parts that sound them."""
from fractions import Fraction
from random import Random

import pytest

from brief.brief_resolver import resolve
from common.constants import SEED_CONTENT_VARIANT_SALT
from common.domain import ResolvedBrief, Scoring
from common.domain_thematic_itinerary import GestureTone
from composition_model.thematic_itinerary_plan import plan_lines
from composition_model.thematic_itinerary_rules import rules
from composition_model.thematic_itinerary_seating import Seating, attacks
from driver_scoring import AFFECTS_DIR, GENRES_DIR, scoring_from_formation
from brief.brief_genre_variants import read_genre
from mix.consort import load_consort


@pytest.fixture
def preset() -> str:
    return next(p.stem for p in GENRES_DIR.glob("*.yaml")
                if read_genre(preset=p.stem, genres_dir=GENRES_DIR).get("form") == "thematic_itinerary")


def _case(preset: str, variant: str | None, seed: int) -> tuple[ResolvedBrief, Scoring]:
    command = {"genre": preset, "seed": seed}
    if variant is not None:
        command["variant"] = variant
    brief = resolve(brief=command, genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR)
    assert brief.consort is not None
    binding, _ = load_consort(brief.consort, voice_count=brief.voice_count, layout=brief.consort_layout)
    return brief, scoring_from_formation(binding)


@pytest.mark.parametrize(("variant", "seed"), [(None, 1000), ("compact", 1001)])
def check_thematic_seats(preset: str, variant: str | None, seed: int) -> None:
    brief, scoring = _case(preset, variant, seed)
    lines = plan_lines(brief, scoring, Random(seed + SEED_CONTENT_VARIANT_SALT))
    roles = {line.role: line for line in lines}
    subject = roles["subject augmentation"]
    answer = roles["real answer"]
    assert subject.scale == 2 * answer.scale
    assert answer.start < max(a.end for a in attacks(subject))
    assert roles["CS1"].voice == answer.voice
    assert roles["CS1"].start >= max(a.end for a in attacks(answer))
    lead = roles["diminished stretto lead"]
    follower = roles["diminished stretto answer"]
    assert lead.voice != follower.voice and lead.scale == follower.scale
    assert lead.start < follower.start < max(a.end for a in attacks(lead))
    assert roles["tonic recall augmentation"].voice == answer.voice
    assert roles["applied resolution"].root - roles["applied leading tone"].root == 1
    assert roles["seventh resolution"].root - roles["applied seventh"].root == -2
    assert all(scoring.assignments[a.voice].in_range(pitch=a.pitch)
               for line in lines for a in attacks(line))


def check_an_already_occupied_hand_refuses_a_second_line(preset: str) -> None:
    brief, scoring = _case(preset, None, 1000)
    policy = rules(brief.plan_models)
    seat = Seating(scoring, policy.register)
    part = policy.stations[0].lead
    tone = (GestureTone(Fraction(0), Fraction(1), 0),)
    seat.place("first", part, Fraction(0), 0, tone)
    assert not seat.options("second", part, Fraction(0), 0, tone)
