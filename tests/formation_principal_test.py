"""`Formation.principal_of`: the PRINCIPAL beside a runner (docs/Tier3_Design/nvoice_parts.md S4.5, K3b).

The rule, in order: the foundation, if it is not the runner; else the part at the OTHER end of the runner's body
order, if that body seats two or more; else the first other part in part order. Pinned as a must-pass table over
every shipped formation file (`common.formation_load`), each expected index written by hand from the file's parts,
functions and body orders -- never read back through the code under test. `obbligato_1` is the discriminating row:
its foundation (the left hand, part 2) runs against the OTHER end of its own body (the right hand, part 1), not the
first part (the solo line, part 0).

Must-reject (E007): a runner out of range; a one-part formation, which has no principal beside anything; and a
foundation running from the MIDDLE of its body's order (no one other end), on a keyboard_3_rh whose middle part is
made the foundation -- whose other runners still take that foundation (the accept half of the same fixture).
"""
from dataclasses import replace

import pytest

from common.constants_formation import FORMATIONS_DIR, PART_FUNCTION_FOUNDATION, PART_FUNCTION_LINE
from common.domain_formation import Formation
from common.formation_load import load_formation

# formation -> the principal beside each runner, part order (runner i -> _PRINCIPALS[name][i]).
_PRINCIPALS: dict[str, tuple[int, ...]] = {
    "keyboard_2": (1, 0),         # foundation lower (1); lower runs against the other end of [upper, lower]
    "one_player_2": (1, 0),       # the same shape on one player's body
    "duo_2": (1, 0),              # foundation line_2 (1) alone on its body: the first other part
    "keyboard_3_rh": (2, 2, 0),   # foundation lower (2); lower runs against upper, the other end of the keyboard
    "keyboard_3": (2, 2, 0),      # KB3.0, dark: the same body order [upper, middle, lower] (KB3.0 left it untabled)
    "trio_3": (2, 2, 0),          # foundation line_3 (2) alone on its body: the first other part
    "trio_sonata": (2, 2, 0),     # T1b, dark: the same shape; principal_of's window test lands with its reader
    "organ_trio": (2, 2, 0),      # O.0, dark: the same shape, the pedal the foundation
    "keyboard_4_rh": (3, 3, 3, 0),
    # The four-voice formations (fugue4 and its consorts, 2026-10-02/03): the foundation last, beside every runner.
    "consort_4": (3, 3, 3, 0),
    "keyboard_4_woven": (3, 3, 3, 0),
    "keyboard_3_woven": (2, 2, 0),      # S6aa: trio_3's shape on one harpsichord (three single-part bodies)
    "organ_4_woven": (3, 3, 3, 0),
    "keyboard_4_hands": (3, 3, 3, 0),
    "keyboard_pair_4": (3, 3, 3, 2),    # the second keyboard's left hand runs against the other end of ITS body
    "keyboard_duo_4": (3, 3, 3, 2),     # the bass runs against the other end of ITS body (harpsichord_2: the tenor)
    "organ_toccata": (3, 3, 3, 0),      # one organist body [soprano, alto, tenor, bass]: the pedal runs against the soprano
    "trumpet_organ": (3, 3, 3, 1),      # the pedal's body is the organist's [alto, tenor, bass]: it runs against the alto
    "obbligato_1": (2, 2, 1),     # foundation lh (2) runs against rh (1), the other end of [rh, lh]
}


@pytest.mark.parametrize("name", sorted(_PRINCIPALS))
def check_every_runner_of_a_shipped_formation_has_its_principal(name: str) -> None:
    formation = load_formation(name)
    assert tuple(formation.principal_of(runner) for runner in range(len(formation.parts))) == _PRINCIPALS[name]


def check_the_table_names_every_shipped_formation_but_the_one_part_one() -> None:
    """A new formation file must be added to the table (or to the one-part refusal) by hand."""
    shipped = {p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_")}
    assert shipped == set(_PRINCIPALS) | {"solo_1"}, sorted(shipped ^ (set(_PRINCIPALS) | {"solo_1"}))


@pytest.mark.parametrize("runner", [-1, 2])
def check_a_runner_out_of_range_is_refused(runner: int) -> None:
    with pytest.raises(AssertionError, match=f"runner {runner} has no principal beside it"):
        load_formation("keyboard_2").principal_of(runner)


def check_a_one_part_formation_has_no_principal() -> None:
    with pytest.raises(AssertionError, match="'solo_1' .*runner 0 has no principal beside it"):
        load_formation("solo_1").principal_of(0)


def _middle_foundation() -> Formation:
    """keyboard_3_rh with its MIDDLE part the foundation and its lower part a line: one body [upper, middle, lower]."""
    formation = load_formation("keyboard_3_rh")
    upper, middle, lower = formation.parts
    return replace(formation, parts=(upper, replace(middle, function=PART_FUNCTION_FOUNDATION),
                                     replace(lower, function=PART_FUNCTION_LINE)))


def check_a_foundation_running_from_the_middle_of_its_body_is_refused() -> None:
    formation = _middle_foundation()
    assert formation.foundation() == 1
    with pytest.raises(AssertionError, match="the foundation 'middle' runs from the middle of its body's order"):
        formation.principal_of(1)


def check_the_other_runners_of_a_middle_foundation_take_it() -> None:
    """The accept half: only the foundation's own run needs an other end; every other runner takes the foundation."""
    formation = _middle_foundation()
    assert (formation.principal_of(0), formation.principal_of(2)) == (1, 1)
