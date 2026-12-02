# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The march's copy count follows the complex's model table (`weave.weave_march_copies`, plan_execute.md S7.3.4): a
chunk is sized to a copy count that has a certified sequence model, and a plan with a gap no copy count can march is
refused by the subject certificate rather than by the executor, a note into the weave (E007: the refusals below must
reject)."""
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from weave import weave_march_copies
from weave.weave_complex import example_a
from weave.weave_march_copies import marchable_copies, unmarchable_gap

_BAR: Fraction = Fraction(1)


def _entry(bar: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=0, treatment="statement",
                     register={}, delay=None, entry_bars=1, octaves={})


def _models_only_at(monkeypatch: pytest.MonkeyPatch, counts: set[int]) -> None:
    monkeypatch.setattr(weave_march_copies, "ordered_models",
                        lambda cx, copies, direction: [object()] if copies in counts else [])
    monkeypatch.setattr(weave_march_copies, "planned_levels", lambda **_: None)


def check_a_chunk_is_lowered_to_the_largest_copy_count_with_a_model(monkeypatch: pytest.MonkeyPatch) -> None:
    cx = example_a()
    _models_only_at(monkeypatch, {2, 3})
    assert marchable_copies(cx=cx, plan_cx=cx, grid=None, onset=_BAR, copies=4, total=8) == 3


def check_a_chunk_never_leaves_a_single_half_bar_copy_behind(monkeypatch: pytest.MonkeyPatch) -> None:
    cx = example_a()
    _models_only_at(monkeypatch, {3, 4})
    assert marchable_copies(cx=cx, plan_cx=cx, grid=None, onset=_BAR, copies=4, total=5) == 3, (
        "4 of 5 would leave one copy; 3 leaves a pair")


def check_a_chunk_with_no_marchable_count_is_returned_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    cx = example_a()
    _models_only_at(monkeypatch, set())
    assert marchable_copies(cx=cx, plan_cx=cx, grid=None, onset=_BAR, copies=4, total=8) == 4


def check_the_certificate_refuses_a_gap_no_copy_count_can_march(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: entries at bars 1 and 9 leave a march, but the complex holds a model at no copy count."""
    cx = example_a()
    _models_only_at(monkeypatch, set())
    why = unmarchable_gap(cx=cx, plan_cx=cx, entries=[_entry(1), _entry(9)], grid=None)
    assert why is not None and "no certified sequence model" in why


def check_the_certificate_passes_a_gap_a_copy_count_can_march(monkeypatch: pytest.MonkeyPatch) -> None:
    cx = example_a()
    _models_only_at(monkeypatch, {2})
    assert unmarchable_gap(cx=cx, plan_cx=cx, entries=[_entry(1), _entry(9)], grid=None) is None


def check_a_gap_the_entry_itself_fills_asks_for_no_march(monkeypatch: pytest.MonkeyPatch) -> None:
    cx = example_a()
    _models_only_at(monkeypatch, set())
    assert unmarchable_gap(cx=cx, plan_cx=cx, entries=[_entry(1), _entry(2)], grid=None) is None
