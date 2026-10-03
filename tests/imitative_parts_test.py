"""`common.imitative_parts`: the imitative Form's part rules (docs/Tier3_Design/nvoice_parts.md S10.6 items 121,
122; the parts core's K10).

Must-pass tables over every shipped formation of two or more parts, each expected index written by hand from the
file's parts, functions and body orders -- never read back through the code under test. The rules are told apart
from the old dense-layout reads (the bass = the last part) on a trio_3 whose MIDDLE part is made the foundation
(parts [a, F, b]; the loader refuses it, so it is built by `tests.formed_scoring.with_foundation`): there the
companion of the first part and the episode lead are part 1, where a "last part" rule would give part 2. The lead
cycle is the `eligible` parts in PART order, told apart on a formation whose `eligible` is a strict subset listed out
of order. The vertical order is refused on a one-body formation whose declared order lists the higher index first,
and kept across bodies whatever a body declares.

Must-reject (E007): no formation at all (a scoring built without one); a one-part formation (solo_1, and a
hand-built one); a formation whose foundation is its first part; a lead, a previous lead or a part outside the
formation's parts; a repeated part.
"""
import re
from dataclasses import replace

import pytest

from common.constants_formation import FORMATIONS_DIR
from common.domain_formation import Formation
from common.formation_load import load_formation
from common.imitative_parts import companion, episode_lead, lead_cycle, vertical_order
from tests.formed_scoring import with_bodies_reversed, with_foundation

# formation -> the companion of each lead, part order (lead i -> _COMPANIONS[name][i]): the foundation for the
# first part, the first part for every other lead.
_COMPANIONS: dict[str, tuple[int, ...]] = {
    "keyboard_2": (1, 0),
    "one_player_2": (1, 0),
    "duo_2": (1, 0),
    "keyboard_3_rh": (2, 0, 0),
    "keyboard_3": (2, 0, 0),    # KB3.0, dark: one body [upper, middle, lower], the foundation last
    "trio_3": (2, 0, 0),
    "trio_sonata": (2, 0, 0),   # T1b, dark: trio_3's shape (three single-part bodies, the bass last)
    "organ_trio": (2, 0, 0),    # O.0, dark: the same shape, the pedal last
    "obbligato_1": (2, 0, 0),
    "keyboard_4_rh": (3, 0, 0, 0),
    # The four-voice formations (R4 / fugue4, 2026-10-02): four single-part bodies (keyboard_4_rh's one body), the
    # foundation last, every part eligible in part order.
    "consort_4": (3, 0, 0, 0),
    "keyboard_4_woven": (3, 0, 0, 0),
    "organ_4_woven": (3, 0, 0, 0),
    "keyboard_4_hands": (3, 0, 0, 0),   # one harpsichordist (lane C 2026-10-03): one body, the foundation last
    "keyboard_duo_4": (3, 0, 0, 0),     # two harpsichords (2026-10-03): two bodies, the foundation last
    # Two leads over a continuo (2026-10-03, trio_continuo.md S3): only line_1 and line_2 are eligible, so the first
    # part's companion is line_2 (the last eligible part), never the walking-bass foundation (part 3).
    "trio_continuo": (1, 0),
}

# formation -> (episode lead with no previous entry, episode lead after each previous lead in part order).
_EPISODE_LEADS: dict[str, tuple[int, tuple[int, ...]]] = {
    "keyboard_2": (1, (1, 0)),
    "one_player_2": (1, (1, 0)),
    "duo_2": (1, (1, 0)),
    "keyboard_3_rh": (2, (2, 2, 0)),
    "keyboard_3": (2, (2, 2, 0)),
    "trio_3": (2, (2, 2, 0)),
    "trio_sonata": (2, (2, 2, 0)),
    "organ_trio": (2, (2, 2, 0)),
    "obbligato_1": (2, (2, 2, 0)),
    "keyboard_4_rh": (3, (3, 3, 3, 0)),
    "consort_4": (3, (3, 3, 3, 0)),
    "keyboard_4_woven": (3, (3, 3, 3, 0)),
    "organ_4_woven": (3, (3, 3, 3, 0)),
    "keyboard_4_hands": (3, (3, 3, 3, 0)),
    "keyboard_duo_4": (3, (3, 3, 3, 0)),
    "trio_continuo": (1, (1, 0)),
}

# Parts that accompany (outside `eligible`): never a lead, a previous lead or a companion.
_ACCOMPANYING: dict[str, tuple[int, ...]] = {"trio_continuo": (2, 3)}


def check_the_tables_name_every_shipped_formation_but_the_one_part_one() -> None:
    """A new formation file must be added to the tables (or to the one-part refusal) by hand."""
    shipped = {p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_")}
    assert shipped == set(_COMPANIONS) | {"solo_1"}, sorted(shipped ^ (set(_COMPANIONS) | {"solo_1"}))
    assert set(_EPISODE_LEADS) == set(_COMPANIONS)


@pytest.mark.parametrize("name", sorted(_COMPANIONS))
def check_every_lead_of_a_shipped_formation_has_its_companion(name: str) -> None:
    formation = load_formation(name)
    thematic = [p for p in range(len(formation.parts)) if p not in _ACCOMPANYING.get(name, ())]
    assert tuple(companion(formation, lead) for lead in thematic) == _COMPANIONS[name]


@pytest.mark.parametrize("name", sorted(_EPISODE_LEADS))
def check_every_episode_of_a_shipped_formation_has_its_lead(name: str) -> None:
    formation = load_formation(name)
    first, after = _EPISODE_LEADS[name]
    thematic = [p for p in range(len(formation.parts)) if p not in _ACCOMPANYING.get(name, ())]
    assert episode_lead(formation, None) == first
    assert tuple(episode_lead(formation, previous) for previous in thematic) == after


@pytest.mark.parametrize("name", sorted(_COMPANIONS))
def check_a_shipped_formation_cycles_every_thematic_part_in_part_order(name: str) -> None:
    """Every shipped formation of two or more parts makes every part eligible, in part order -- but trio_continuo,
    whose accompanying parts sit outside the cycle."""
    formation = load_formation(name)
    assert lead_cycle(formation) == tuple(p for p in range(len(formation.parts))
                                          if p not in _ACCOMPANYING.get(name, ()))


@pytest.mark.parametrize("part", _ACCOMPANYING["trio_continuo"])
def check_an_accompanying_part_never_leads_nor_follows(part: int) -> None:
    """Must-reject: the walking bass and the support are refused as a lead and as a previous lead, by name."""
    formation = load_formation("trio_continuo")
    for call in (lambda: companion(formation, part), lambda: episode_lead(formation, part)):
        with pytest.raises(AssertionError, match=r"is not eligible -- it accompanies"):
            call()


def check_the_first_part_never_takes_an_accompanying_foundation_as_companion() -> None:
    """The foundation of trio_continuo (part 3, the walking bass) is not eligible: the first part's companion and
    every episode lead come from the thematic set {0, 1}, never the foundation."""
    formation = load_formation("trio_continuo")
    assert formation.foundation() == 3
    assert companion(formation, 0) != formation.foundation()
    assert {episode_lead(formation, p) for p in (None, 0, 1)} <= {0, 1}


def check_a_first_part_outside_the_eligible_set_is_refused() -> None:
    formation = replace(load_formation("trio_3"), eligible=("line_2", "line_3"))
    with pytest.raises(AssertionError, match="both must be eligible"):
        lead_cycle(formation)


@pytest.mark.parametrize("name", sorted(_COMPANIONS))
def check_a_shipped_formation_orders_its_parts_top_to_bottom_in_part_order(name: str) -> None:
    formation = load_formation(name)
    parts = range(len(formation.parts))
    assert vertical_order(formation, reversed(parts)) == tuple(parts)
    assert vertical_order(formation, {parts[-1], parts[0]}) == (parts[0], parts[-1])


def _middle_foundation() -> Formation:
    """trio_3 with its MIDDLE part the foundation: parts [a, F, b], three single-part bodies."""
    return with_foundation(load_formation("trio_3"), part=1)


def check_a_middle_foundation_is_the_first_parts_companion_and_the_other_leads_take_the_first_part() -> None:
    formation = _middle_foundation()
    assert (companion(formation, 0), companion(formation, 2), companion(formation, 1)) == (1, 0, 0)


def check_a_middle_foundation_leads_the_episodes_unless_it_led_the_entry_before() -> None:
    formation = _middle_foundation()
    assert (episode_lead(formation, None), episode_lead(formation, 1), episode_lead(formation, 0),
            episode_lead(formation, 2)) == (1, 0, 1, 1)


def check_the_lead_cycle_is_the_eligible_parts_in_part_order() -> None:
    """A strict subset of the parts, listed last part first: the cycle keeps part order and drops the rest."""
    formation = replace(load_formation("trio_3"), eligible=("line_3", "line_1"))
    assert lead_cycle(formation) == (0, 2)


def check_a_body_order_against_the_part_order_is_refused_naming_t1() -> None:
    """keyboard_2 with its body order read bottom to top ([lower, upper]): its interim order contradicts the part
    order, which only T1's home windows may settle."""
    formation = with_bodies_reversed(load_formation("keyboard_2"))
    with pytest.raises(AssertionError, match=r"part 0 precedes part 1 in part order .* T1"):
        vertical_order(formation, [0, 1])


def check_across_bodies_the_part_order_stands_whatever_a_body_declares() -> None:
    """obbligato_1 with its keyboard's order reversed ([lh, rh]): the solo (part 0) stays above either hand, and only
    the pair inside the reversed body is refused."""
    formation = with_bodies_reversed(load_formation("obbligato_1"))
    assert vertical_order(formation, [2, 0]) == (0, 2)
    assert vertical_order(formation, [1, 0]) == (0, 1)
    with pytest.raises(AssertionError, match="part 1 precedes part 2"):
        vertical_order(formation, [0, 1, 2])


_ONE_PART = "has 1 part(s); the imitative Form's part rules need two or more"


def _hand_built_one_part() -> Formation:
    """duo_2 cut to its foundation alone: one part on one body."""
    duo = load_formation("duo_2")
    return replace(duo, parts=duo.parts[1:], bodies=duo.bodies[1:], eligible=duo.eligible[1:])


@pytest.mark.parametrize("formation", [load_formation("solo_1"), _hand_built_one_part()], ids=["solo_1", "hand_built"])
def check_a_one_part_formation_is_refused_by_every_rule(formation: Formation) -> None:
    for call in (lambda: lead_cycle(formation), lambda: companion(formation, 0),
                 lambda: episode_lead(formation, None), lambda: vertical_order(formation, [0])):
        with pytest.raises(AssertionError, match=re.escape(_ONE_PART)):
            call()


def check_a_missing_formation_is_refused_by_every_rule_by_name() -> None:
    """A scoring built without a formation hands the rules None: refused by name with the fix, never an
    AttributeError further down."""
    for call in (lambda: lead_cycle(None), lambda: companion(None, 0), lambda: episode_lead(None, None),
                 lambda: vertical_order(None, [0])):
        with pytest.raises(AssertionError, match=r"this scoring carries no formation; score the piece from its "
                                                 r"formation binding \(driver_scoring.scoring_from_formation\)"):
            call()


def check_a_foundation_at_the_first_part_is_refused_naming_item_62() -> None:
    formation = with_foundation(load_formation("keyboard_2"), part=0)
    for call in (lambda: lead_cycle(formation), lambda: companion(formation, 1),
                 lambda: episode_lead(formation, 1), lambda: vertical_order(formation, [0, 1])):
        with pytest.raises(AssertionError, match="its foundation is its first part.*item 62"):
            call()


@pytest.mark.parametrize("lead", [-1, 2])
def check_a_lead_out_of_range_is_refused(lead: int) -> None:
    with pytest.raises(AssertionError, match=f"lead {lead} is none of them"):
        companion(load_formation("keyboard_2"), lead)


@pytest.mark.parametrize("previous", [-1, 3])
def check_a_previous_lead_out_of_range_is_refused(previous: int) -> None:
    with pytest.raises(AssertionError, match=f"previous lead {previous} is none of them"):
        episode_lead(load_formation("trio_3"), previous)


def check_a_part_out_of_range_or_repeated_is_refused() -> None:
    formation = load_formation("keyboard_3_rh")
    with pytest.raises(AssertionError, match="part 3 is none of them"):
        vertical_order(formation, [0, 3])
    with pytest.raises(AssertionError, match="repeat a part"):
        vertical_order(formation, [0, 2, 0])
