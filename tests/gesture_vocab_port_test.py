"""Isolation test for the GestureVocab service port (Phase 3).

choose_head must draw its head from the INJECTED GestureVocab, not the
module-global _pool_cache / _load_pool YAML read. The falsifiable core: a
FakeGestureVocab with a single known seed forces choose_head to return THAT seed
(a name the real mined pool cannot produce), and the fake records that the port
was consulted. Negative cases: the fake rejects an empty pool, and the real
default still satisfies the port.
"""
from fractions import Fraction

import pytest

from common.constants import MELODY_HEAD_COMPOSERS
from common.testing.dto_builders import a_brief
from common.testing.fakes import ScriptedRng
from common.testing.service_fakes import FakeGestureVocab
from figuration.melody_core.melody_head import (
    DEFAULT_GESTURE_VOCAB,
    GestureVocab,
    choose_head,
)
from subject_generator.gestures import GestureSeed

# A three-note head (two intervals, three durations) whose name the real mined
# pool cannot produce -- so returning it proves the injected vocab governed the
# draw. choose_head never inspects intervals/durations, only minor_affinity.
_SENTINEL: GestureSeed = GestureSeed(
    name="__test_sentinel__",
    intervals=(1, 1),
    durations=(Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)),
    minor_affinity=None,
)


def check_injected_vocab_governs_the_head_draw() -> None:
    """The fake fully governs the choice: with one scripted seed whose name the
    real mined pool cannot produce, choose_head returns THAT seed and the port
    records the request -- proving the pool came from the injected vocab, not
    _load_pool."""
    vocab: FakeGestureVocab = FakeGestureVocab(seeds=[_SENTINEL])
    head: GestureSeed = choose_head(
        brief=a_brief(mode="major"), span_bars=8, bl=Fraction(3, 4),
        rng=ScriptedRng(ranges=[0]), vocab=vocab,
    )
    assert head is _SENTINEL
    assert vocab.requested == [MELODY_HEAD_COMPOSERS], (
        f"choose_head consulted the injected vocab wrongly: {vocab.requested}"
    )


def check_default_vocab_satisfies_the_port() -> None:
    """DEFAULT_GESTURE_VOCAB is a structural GestureVocab and returns the real
    mined pool -- proving the default and the fake are interchangeable at the
    port (the retype is a pure cut)."""
    port: GestureVocab = DEFAULT_GESTURE_VOCAB
    seeds: list[GestureSeed] = port.head_seeds(MELODY_HEAD_COMPOSERS)
    assert seeds, "the real mined pool must be non-empty"
    assert all(isinstance(s, GestureSeed) for s in seeds)


def check_fake_rejects_empty_pool() -> None:
    """The REJECT case (E007 / L021): an empty fake pool asserts rather than
    silently returning nothing -- the fake must not mask choose_head's own
    empty-pool guard."""
    with pytest.raises(AssertionError, match="non-empty seed pool"):
        FakeGestureVocab(seeds=[])
