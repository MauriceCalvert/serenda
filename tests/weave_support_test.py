# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the support grammar -- WHICH voice holds while two weave (#0411, src/weave/weave_support).

The weave named the middle voice the support for every copy of every episode, so one voice held
100% of the time against Bach's 47.5%. `weave_support` reads `support_role_identity` out of
`data/mined/sinfonias/weave_grammar.yaml` and turns it into the order a copy offers the role in,
apportioned by the copy's own position so the hold ROTATES at the mined rate.

What is pinned here is the PROPERTY, never a transcribed number (E008): that the apportionment
converges on whatever the mined file says, that it interleaves rather than blocking one voice, and
that the fallback order is by share. The one literal is the reader's REJECT half (E007), where a
faulty mined file must throw with a message that names the fix -- a share that is missing, out of
range, or not a number is exactly the external data CLAUDE.md says to assume is faulty.
"""
from collections import Counter
from pathlib import Path

import pytest

from weave.weave_support import (
    SupportShares, load_support_shares, support_order)

_LONG_RUN: int = 400      # enough postures for the apportionment to settle on the shares
_TOLERANCE_PCT: float = 1.0


def _even() -> SupportShares:
    return SupportShares(share=(1.0, 1.0, 1.0), population=1)


# --- the committed grammar (positive) ----------------------------------------------------------

def check_the_mined_shares_load_and_cover_the_three_register_positions() -> None:
    shares = load_support_shares()
    assert len(shares.share) == 3 and all(s > 0 for s in shares.share)
    assert shares.population > 0
    # position 1 (the inner voice) is the SPINE the grammar measured; the partners are real too.
    assert shares.share[1] == max(shares.share)
    assert min(shares.share) / max(shares.share) > 0.25, shares.share


def check_the_apportionment_converges_on_the_mined_shares() -> None:
    shares = load_support_shares()
    taken = Counter(support_order(shares=shares, index=i)[0] for i in range(_LONG_RUN))
    for position, share in enumerate(shares.share):
        got: float = 100 * taken[position] / _LONG_RUN
        assert abs(got - share) < _TOLERANCE_PCT, (position, got, share)


def check_the_apportionment_interleaves_rather_than_blocking_one_voice() -> None:
    # Bach's support tenure is a median of ONE beat, so the role must pass between voices, not sit.
    # With even shares the sequence is a strict round robin; with the mined ones no voice may take
    # three postures running while another is still owed one.
    even = [support_order(shares=_even(), index=i)[0] for i in range(9)]
    assert even == [0, 1, 2, 0, 1, 2, 0, 1, 2], even
    mined = [support_order(shares=load_support_shares(), index=i)[0] for i in range(_LONG_RUN)]
    assert not any(a == b == c for a, b, c in zip(mined, mined[1:], mined[2:]))


def check_the_fallback_order_runs_down_the_shares() -> None:
    shares = SupportShares(share=(30.1, 47.5, 22.4), population=15)
    order = support_order(shares=shares, index=0)
    assert order == (1, 0, 2), order       # the apportioned voice, then the rest by share
    assert set(support_order(shares=shares, index=7)) == {0, 1, 2}


# --- REJECT: a faulty mined file (E007) --------------------------------------------------------

def _write(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "weave_grammar.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def check_a_missing_grammar_file_names_the_tool_that_rebuilds_it(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_sinfonia_weave"):
        load_support_shares(tmp_path / "absent.yaml")


def check_a_grammar_without_a_support_section_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="support_role_identity"):
        load_support_shares(_write(tmp_path, "population: 15\nweave: {attacks: 3}\n"))


def check_a_share_outside_zero_to_a_hundred_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="percent"):
        load_support_shares(_write(
            tmp_path,
            "population: 15\nweave:\n  support_role_identity: "
            "{treble: 0, inner: 47.5, bass: 22.4}\n"))


def check_a_non_numeric_share_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="percent"):
        load_support_shares(_write(
            tmp_path,
            "population: 15\nweave:\n  support_role_identity: "
            "{treble: high, inner: 47.5, bass: 22.4}\n"))


def check_a_grammar_missing_its_population_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="population"):
        load_support_shares(_write(
            tmp_path,
            "weave:\n  support_role_identity: {treble: 30.1, inner: 47.5, bass: 22.4}\n"))


def check_a_share_set_that_does_not_cover_every_position_is_refused() -> None:
    with pytest.raises(AssertionError, match="three register positions"):
        SupportShares(share=(50.0, 50.0), population=15)
