"""The CLOSE ORDER (docs/Tier3_Design/nvoice_parts.md S9.1 S02/A37, S48; S10.6 items 61-62; the parts core's K6).

A close's lines map onto the parts in one order, top line first: each body's own order, the bodies by their FIRST
part, the foundation last. The draw's compasses (`close_compasses`) and the render's line-to-part pairing
(`close_parts`) read it. Every shipped formation gives the identity (the keyboard identical); the hand-built
formations below (`dataclasses.replace` on a loaded one, bypassing the loader) are the must-rejects: a close order
that walked the bodies as DECLARED, sorted the parts by index, or left the foundation where its body put it would
fail them.
"""
from dataclasses import replace

import pytest

from common.close_order import close_compasses, close_order, close_parts
from common.constants_formation import FORMATIONS_DIR
from common.domain import Scoring
from common.domain_formation import Formation
from common.formation_load import load_formation
from common.testing.dto_builders import a_instrument, a_scoring
from tests.formed_scoring import formed, with_foundation

_SHIPPED: list[str] = sorted(p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_"))


def _reordered(formation: Formation, *, body: str, order: tuple[str, ...]) -> Formation:
    """*formation* with *body*'s declared order replaced by *order* (a unit fixture, never loaded)."""
    return replace(formation, bodies=tuple(replace(b, order=order) if b.name == body else b
                                           for b in formation.bodies))


def check_the_shipped_roster_is_not_empty() -> None:
    """The per-formation check below is vacuous over an empty roster."""
    assert _SHIPPED, f"no formation files under {FORMATIONS_DIR}"


@pytest.mark.parametrize("stem", _SHIPPED)
def check_every_shipped_formation_closes_in_part_order(stem: str) -> None:
    """Every shipped formation lists each body's order in part order and its foundation last, so its close order
    is 0..n-1: the keyboard's (and every other formation's) close is note-identical to the old top-to-bottom read."""
    formation = load_formation(stem)
    assert close_order(formation) == tuple(range(len(formation.parts))), stem


@pytest.mark.parametrize("stem", ["obbligato_1", "trio_3"])
def check_the_bodies_go_by_their_first_part_not_as_declared(stem: str) -> None:
    """MUST-REJECT a walk of the bodies as declared: with the bodies listed backwards the close order is still the
    bodies by their first part (a declared-order walk gives (1, 0, 2) on both)."""
    formation = load_formation(stem)
    backwards = replace(formation, bodies=tuple(reversed(formation.bodies)))
    assert [b.name for b in backwards.bodies] != [b.name for b in formation.bodies], "fixture did not reorder"
    assert close_order(backwards) == (0, 1, 2), stem


def check_a_body_s_own_order_wins_over_part_order() -> None:
    """MUST-REJECT a sort by part index: a body whose order lists its middle part first closes middle, upper,
    then the foundation."""
    keyboard = _reordered(load_formation("keyboard_3_rh"), body="keyboard", order=("middle", "upper", "lower"))
    assert close_order(keyboard) == (1, 0, 2)


def check_the_foundation_closes_last_wherever_its_body_puts_it() -> None:
    """MUST-REJECT the body order alone: a foundation in the middle of its body's order still closes last."""
    middle_foundation = with_foundation(load_formation("keyboard_3_rh"), part=1)
    assert middle_foundation.foundation() == 1, "fixture did not move the foundation"
    assert close_order(middle_foundation) == (0, 2, 1)


def check_close_parts_skips_a_part_the_scoring_does_not_seat() -> None:
    """A placeholder part the scoring does not seat has no line in the close: the seated parts, in close order."""
    seated = {0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
              2: a_instrument(name="lh", sounding_low=29, sounding_high=65)}
    scoring = formed(a_scoring(assignments=seated, preferences={0: "high", 2: "low"}), formation="keyboard_3_rh")
    assert close_parts(scoring=scoring) == (0, 2)


def check_a_scoring_with_no_formation_is_refused() -> None:
    """MUST-REJECT: the close order is the formation's, so a formation-less scoring is refused by name rather
    than read by register rank."""
    for read in (close_parts, close_compasses):
        with pytest.raises(AssertionError, match="carries no formation"):
            read(scoring=a_scoring())


def _three_players() -> Scoring:
    """Three parts on three bodies, each its own compass (so the compasses tell the parts apart)."""
    return Scoring(assignments={0: a_instrument(name="p0", sounding_low=60, sounding_high=91, body="p0"),
                                1: a_instrument(name="p1", sounding_low=53, sounding_high=76, body="p1"),
                                2: a_instrument(name="p2", sounding_low=34, sounding_high=69, body="p2")},
                   preferences={0: "high", 1: "mid", 2: "low"})


def check_close_compasses_are_the_checker_s_compasses_in_close_order() -> None:
    """The draw's compasses are `voice_compass()` (the per-BODY range the checker gates on) read in close order:
    on a close order that is not the identity, the second compass is part 0's, never part 1's (a top-to-bottom
    read would give part 1's)."""
    scoring = _three_players()
    reordered = _reordered(load_formation("keyboard_3_rh"), body="keyboard", order=("middle", "upper", "lower"))
    compass = scoring.voice_compass()
    for formation in (load_formation("trio_3"), reordered):
        placed = replace(scoring, formation=formation)
        assert close_compasses(scoring=placed) == tuple(compass[p] for p in close_order(formation)), formation.name
    assert close_compasses(scoring=replace(scoring, formation=reordered)) == (compass[1], compass[0], compass[2])
    assert compass[1] != compass[0], "fixture: the parts' compasses must differ, or the order is invisible"


def check_a_keyboard_s_two_hands_close_on_the_one_body_compass() -> None:
    """On one body the checker's compass is the union of the hands (29-89 on the default harpsichord), for both
    lines -- the per-hand seat is the renderer's musical bound, not the draw's."""
    assert close_compasses(scoring=formed(a_scoring(), formation="keyboard_2")) == ((29, 89), (29, 89))
