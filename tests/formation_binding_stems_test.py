"""`FormationBinding.single_line_stems` (docs/Tier3_Design/nvoice_parts.md S10.6 item 158): each part's instrument
stem when the binding seats some part on a ONE-actuator instrument, else None. The canon's voice bodies, the canon
compass and the library draw's consort gates read it in place of the retired `instrumentation` field, so it must be
the EXACT one-actuator-row test: a body or `pair_class` test would switch those gates OFF for a one-body pair of
single-line players (harp, violin_duo), and `consort is not None` would switch them ON for every keyboard consort.

First the equivalence the K12 conversions rely on, read from the data for every shipped consort: None exactly when
every row's instrument declares two or more actuators (`mix.consort_actuators.instrument_actuator_names`), else the
binding's `instruments`. Then the named falsifiers of the wrong predicates. The consorts named are data (M010 binds
`src/`); every expected stem is read from the consort file, never copied from it.
"""
from __future__ import annotations

import pytest
import yaml

from common.constants import CONSORTS_DIR
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_binding import load_default_binding, load_default_formation
from mix.consort import consort_voice_count, load_consort_binding
from mix.consort_actuators import instrument_actuator_names

# Every part on a keyboard's hand: a `consort is not None` predicate would switch the gates on for these.
_KEYBOARD_CONSORTS: tuple[str, ...] = ("harpsichord", "harpsichord3", "harpsichord4", "organ", "piano", "clavichord")
# Two single-line parts on ONE body: a body or `pair_class` predicate would switch the gates off for these.
_ONE_BODY_SINGLE_LINE: tuple[str, ...] = ("harp", "violin_duo")
# A single-line solo beside a keyboard's two held hands.
_SOLO_BESIDE_HANDS: str = "flute_harpsichord"


def _binding(consort: str) -> FormationBinding:
    """The shipped consort's planner-facing binding, at its own voice count."""
    return load_consort_binding(consort, voice_count=consort_voice_count(consort))


def _row_stems(consort: str) -> tuple[str, ...]:
    """Each row's `instrument:`, in row order, read straight from `data/consorts/<consort>.yaml`."""
    doc: dict = yaml.safe_load((CONSORTS_DIR / f"{consort}.yaml").read_text(encoding="utf-8"))
    return tuple(str(v["instrument"]) for v in doc["voices"])


@pytest.mark.parametrize("consort", sorted(p.stem for p in CONSORTS_DIR.glob("*.yaml")))
def check_single_line_stems_is_the_one_actuator_row_test(consort: str) -> None:
    binding: FormationBinding = _binding(consort)
    every_part_on_a_keyboard: bool = all(len(instrument_actuator_names(s)) >= 2 for s in binding.instruments)
    assert (binding.single_line_stems is None) == every_part_on_a_keyboard, (
        f"{consort}: single_line_stems {binding.single_line_stems} disagrees with the actuator counts of "
        f"{binding.instruments}")
    assert every_part_on_a_keyboard or binding.single_line_stems == binding.instruments, (
        f"{consort}: single_line_stems {binding.single_line_stems} is not the binding's stems {binding.instruments}")


@pytest.mark.parametrize("consort", _KEYBOARD_CONSORTS)
def check_a_keyboard_consort_seats_no_single_line_player(consort: str) -> None:
    """REJECT a `consort is not None` predicate: a keyboard consort binds no single-line player."""
    assert _binding(consort).single_line_stems is None


@pytest.mark.parametrize("consort", _ONE_BODY_SINGLE_LINE)
def check_a_one_body_pair_of_single_line_players_names_its_stems(consort: str) -> None:
    """REJECT a body / `pair_class` predicate: both parts ride ONE body, yet each is a single-line player."""
    binding: FormationBinding = _binding(consort)
    assert len({p.body for p in binding.formation.parts}) == 1, f"fixture: {consort}'s parts ride one body"
    assert binding.single_line_stems == _row_stems(consort)


def check_a_solo_beside_a_keyboards_hands_names_every_part() -> None:
    """A single-line solo beside a keyboard's held hands: each hand contributes the keyboard's stem."""
    binding: FormationBinding = _binding(_SOLO_BESIDE_HANDS)
    assert any(r.actuators for r in binding.rows) and not all(r.actuators for r in binding.rows), (
        f"fixture: {_SOLO_BESIDE_HANDS} seats a single-line part beside hand-bound parts")
    assert binding.single_line_stems == _row_stems(_SOLO_BESIDE_HANDS)


def check_the_default_binding_seats_no_single_line_player() -> None:
    parts: int = len(load_default_formation().parts)
    assert load_default_binding(voice_count=parts).single_line_stems is None


def check_the_property_reads_the_rows_not_the_formation() -> None:
    """The default binding's own formation, its rows stripped of their actuators: every part is then a single-line
    player, so the stems come back -- the test reads the rows, never the formation's bodies."""
    binding: FormationBinding = load_default_binding(voice_count=len(load_default_formation().parts))
    bare = FormationBinding(formation=binding.formation, rows=tuple(
        PartBinding(part=r.part, instrument=r.instrument, actuators=()) for r in binding.rows))
    assert bare.single_line_stems == binding.instruments
