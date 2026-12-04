# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""The subject certificate reads each gap's opening march like a fixed station (`weave_certificate._dead_march`): a
march whose every candidate faults on its own refuses the subject before weaving, never 294 statement candidates
refused one by one in the executor (sinfonia Dm/4476, grail). E007: the dead march below must reject."""
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import EntrySpec
from weave import weave_certificate
from weave.weave_complex import example_a

_BAR: Fraction = Fraction(1)


def _entry(bar: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="Am", lead_voice=0, treatment="statement",
                     register={}, delay=None, entry_bars=1, octaves={})


def _plan(*bars: int) -> SimpleNamespace:
    return SimpleNamespace(entries=[_entry(b) for b in bars], harmonic_grid=None)


def _marches(monkeypatch: pytest.MonkeyPatch, faults: list[set], seen: list | None = None) -> None:
    """Each march candidate is a block named by its index; candidate i adds the faults ``faults[i]``."""
    def stream(**kwargs: object):
        if seen is not None:
            seen.append(kwargs)
        yield from (([i], ("march", i)) for i in range(len(faults)))
    monkeypatch.setattr(weave_certificate, "march_candidates", stream)
    monkeypatch.setattr(weave_certificate, "marchable_copies", lambda **kw: kw["copies"])
    monkeypatch.setattr(weave_certificate, "planned_levels", lambda **_: None)
    monkeypatch.setattr(weave_certificate, "as_heard", lambda block, **_: block)
    monkeypatch.setattr(weave_certificate, "added_faults", lambda cx, prefix, block, *_: faults[block[0]])


def check_a_gap_whose_every_march_faults_alone_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """REJECT: entries at bars 1 and 9 leave a march, and every candidate drops a leading tone on its own."""
    _marches(monkeypatch, [{("leading_tone_dropped", 1)}, {("parallel_perfect", 2)}])
    why = weave_certificate._dead_march(cx=example_a(), plan=_plan(1, 9), stamps=(), bar=_BAR)
    assert why is not None and "bar-9" in why and "clean on its own" in why


def check_one_clean_march_certifies_the_gap(monkeypatch: pytest.MonkeyPatch) -> None:
    _marches(monkeypatch, [{("leading_tone_dropped", 1)}, set()])
    assert weave_certificate._dead_march(cx=example_a(), plan=_plan(1, 9), stamps=(), bar=_BAR) is None


def check_the_march_is_read_where_the_executor_opens_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The opening chunk abuts the subject's end, half-bar aligned, at most four copies, context-free."""
    seen: list = []
    _marches(monkeypatch, [set()], seen)
    weave_certificate._dead_march(cx=example_a(), plan=_plan(1, 9), stamps=(), bar=_BAR)
    length = sum(example_a().lines[0].durations, Fraction(0))
    held = -(-length // (_BAR / 2)) * (_BAR / 2)
    total = int((8 * _BAR - held) / (_BAR / 2))
    (call,) = seen
    assert call["onset"] == 8 * _BAR - total * (_BAR / 2) and call["copies"] == min(4, total - (total == 5))
    assert call["last"] == {} and call["used"] == frozenset()


def check_a_gap_the_entry_fills_or_a_cadence_owns_asks_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    _marches(monkeypatch, [{("leading_tone_dropped", 1)}])
    assert weave_certificate._dead_march(cx=example_a(), plan=_plan(1, 2), stamps=(), bar=_BAR) is None
    stamp = SimpleNamespace(start=Fraction(5), end=Fraction(6))
    assert weave_certificate._dead_march(cx=example_a(), plan=_plan(1, 9), stamps=(stamp,), bar=_BAR) is None
