"""Falsifiable tests for the CONTRACT the spun second voices share (docs/Tier3_Design/figure_memory.md S6): one
per-window object, ``SpunWindow`` (with its ``WindowSeat``, ``WindowChord`` and ``PeerWindow``), and one per-onset
object over it, ``SpunOnset``, both in ``realizer.spun_request``.

Fill 2 builds one window per chord window of a sounding principal and hands it to its family: an ADAPTER the line
kernel walks (the moving peer, the held support, the leaping bass -- each a set of per-onset functions,
``planner.spun_line_families``) or a FIXED window step (the suspension, the parallel shadow). These tests hold every
family to the window the fill builds, every contract type to "no defaults", and the window to its own invariants.
Must-rejects (E007): a contract type with a defaulted field is caught by the same predicate the contract is held to; a
window seating its second voice on the runner's part, and one whose bounds leave its bar, are refused.
"""
from dataclasses import MISSING, dataclass, fields, replace
from fractions import Fraction

import pytest

from common.constants_figuration import (FIGURE_FAMILY_CORUN, FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE,
                                         FIGURE_FAMILY_LEAPBASS, SPUN_FIGURE_FAMILIES)
from common.domain import HarmonicGrid
from common.testing.dto_builders import a_slot
from planner.line_kernel import greedy_line
from planner.spun_line_families import SpunAdapter
from tests.spun_window_fixture import fixture_families
from realizer.spun_request import PeerWindow, SpunOnset, SpunWindow, WindowChord, WindowSeat
from register.skeleton import key_pos_midi
from tests.spun_window_fixture import a_spun_window

_S: Fraction = Fraction(1, 16)
# A 4/4 slot-weight profile and every slot drawn, so the dialogue peer sounds onsets for the fully-figured bar.
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
_PEER = PeerWindow(pattern=tuple(range(16)), rates=_RATES_44, approach=None)
# A harpsichord actuator's compass (data/instruments/harpsichord.yaml).
_LOW: int = 29
_HIGH: int = 89
# One bar of C major, common time: a 16th figure high (its bar extreme E6 = 88), the second voice seated a fourth
# under it. Each (midi, degree) pair is the diatonic position C major spells at that pitch, which the parallel
# shadow re-derives and asserts on.
_FIG: list[tuple[Fraction, Fraction, int, int]] = [
    (0 * _S, _S, 88, 3), (2 * _S, _S, 91, 5), (4 * _S, _S, 93, 6),
    (8 * _S, _S, 91, 5), (12 * _S, _S, 89, 4)]
_BASE_POS: int = 45
# The second voice's close in the previous bar: diatonic position 42 = C major's C6 = MIDI 84, well inside the
# compass and a fourth under the figure's extreme.
_PREV_POS: int = 42
_GRID: HarmonicGrid = HarmonicGrid(slots=(a_slot(),))
_CONTRACT_TYPES = (SpunWindow, SpunOnset, WindowSeat, WindowChord, PeerWindow)


def _window(*, family: str) -> SpunWindow:
    """The window fill 2 builds for one bar of *family*, filled for the figure above and laned over the compass: the
    dialogue's carries its drawn rhythm, every other family's none."""
    return a_spun_window(runner_notes=_FIG, base_pos=_BASE_POS, runner_above=True, compass=(_LOW, _HIGH),
                         lane=(_LOW, _HIGH), pos_midi=key_pos_midi("C"),
                         peer=_PEER if family == FIGURE_FAMILY_DIALOGUE else None)


def _defaulted(cls: type) -> list[str]:
    return [f.name for f in fields(cls) if f.default is not MISSING or f.default_factory is not MISSING]


@dataclass(frozen=True, eq=False)
class _From:
    """An adapter whose ranker starts at the previous bar's close."""
    base: SpunAdapter

    def __getattr__(self, name: str) -> object:
        return getattr(self.base, name)

    def start(self, *, window: SpunWindow, state: object) -> object:
        return self.base.begin(window, _PREV_POS)


def check_every_family_accepts_the_window_fill_2_builds() -> None:
    """Each family takes the SAME window fill 2 builds: an adapter's G (the kernel's walk over its per-onset
    functions) and a fixed family's window step each sound notes over the fully-figured bar from the previous close.
    Falsifiable: an implementation that cannot read the contract fails here, at import-cheap speed, instead of at plan
    time inside one genre. Every spun family is driven (the key set is the families')."""
    table = fixture_families(grid=_GRID)
    assert set(table) == SPUN_FIGURE_FAMILIES
    adapters = {family for family, walk in table.items() if isinstance(walk, SpunAdapter)}
    assert adapters == {FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS}, adapters
    for family, walk in table.items():
        window = _window(family=family)
        if isinstance(walk, SpunAdapter):
            layers = greedy_line(adapter=_From(base=walk), windows=[window])
            assert layers and all(isinstance(lay.onset, SpunOnset) for lay in layers), family
            continue
        if family == FIGURE_FAMILY_CORUN:
            # The co-run is a SOLVED turn (A3b.2): its families entry refuses; a co-run span reads its turn's line.
            with pytest.raises(AssertionError, match="unplanned"):
                walk(window, _PREV_POS)
            continue
        notes, last = walk(window, _PREV_POS)
        assert notes, f"{family}'s window step sounded nothing for a fully-figured bar"
        assert isinstance(last, int), f"{family}'s window step must thread back a position"


def check_the_contract_carries_no_defaults() -> None:
    """Every field of every contract type is REQUIRED. Falsifiable: a defaulted field would let a future builder
    quietly omit what it knows, which is how a widening half-lands. The builder holds all of these values at the
    moment it builds, so there is nothing for a default to stand in for."""
    for cls in _CONTRACT_TYPES:
        assert _defaulted(cls) == [], f"{cls.__name__} fields must all be required, got defaults on {_defaulted(cls)}"


def check_a_defaulted_field_is_caught() -> None:
    """Must-reject: the predicate the contract is held to names a defaulted field, so the check above cannot pass
    vacuously."""
    @dataclass(frozen=True)
    class _Widened:
        bounds: tuple[Fraction, Fraction]
        approach: int | None = None

    assert _defaulted(_Widened) == ["approach"]


def check_a_window_on_the_runners_part_is_refused() -> None:
    """Must-reject: the second voice and the runner on one part is a texture the plan never seats (L004)."""
    with pytest.raises(AssertionError, match="the second voice and the runner share part 0"):
        replace(_window(family=FIGURE_FAMILY_GESTURE), part=0)


def check_a_window_leaving_its_bar_is_refused() -> None:
    """Must-reject: a chord window is its slot clipped to the bar, so bounds outside the bar's are a builder
    defect."""
    with pytest.raises(AssertionError, match="do not lie inside the bar"):
        replace(_window(family=FIGURE_FAMILY_GESTURE), bounds=(Fraction(1, 2), Fraction(3, 2)))
