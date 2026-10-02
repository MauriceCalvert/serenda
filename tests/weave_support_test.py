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
    SupportShares, load_support_shares, load_support_shares_4v, support_order, support_shares_for)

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


def check_a_share_set_that_does_not_cover_every_role_is_refused() -> None:
    with pytest.raises(AssertionError, match="three tessitura roles"):
        SupportShares(share=(50.0, 50.0), population=15)


# --- the four-part grammar (the N=4 fold: two parts hold while two weave) -----------------------

_PAIRS: tuple[str, ...] = ("soprano+alto", "soprano+tenor", "soprano+bass", "alto+tenor", "alto+bass", "tenor+bass")


def _write_4v(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "weave_support_4v.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def _grammar_4v(pairs: dict[str, object], roles: str = "[soprano, alto, tenor, bass]") -> str:
    return (f"roles: {roles}\npopulation: {{name: trusted4, movements: 94, two_attack_beats: 7613}}\n"
            f"support_pair_identity: {pairs}\n")


def check_the_four_part_shares_cover_every_pair_of_the_four_roles() -> None:
    shares = load_support_shares_4v()
    assert shares.role_sets == ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
    assert len(shares.share) == 6 and all(s > 0 for s in shares.share) and shares.population > 0
    assert support_shares_for(4) == shares and support_shares_for(3) == load_support_shares()


def check_the_four_part_apportionment_converges_on_the_mined_pair_shares() -> None:
    shares = load_support_shares_4v()
    taken = Counter(support_order(shares=shares, index=i)[0] for i in range(_LONG_RUN))
    total = sum(shares.share)
    for s, share in enumerate(shares.share):
        assert abs(100 * taken[s] / _LONG_RUN - 100 * share / total) <= _TOLERANCE_PCT, (s, taken, shares.share)


def check_the_three_part_shares_keep_their_singleton_sets() -> None:
    assert load_support_shares().role_sets == ((0,), (1,), (2,))


def check_a_four_part_grammar_missing_a_pair_is_refused(tmp_path: Path) -> None:
    pairs = dict.fromkeys(_PAIRS[:-1], 20.0)
    with pytest.raises(AssertionError, match="must key exactly the pairs"):
        load_support_shares_4v(_write_4v(tmp_path, _grammar_4v(pairs)))


def check_a_four_part_grammar_naming_other_roles_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="must name roles"):
        load_support_shares_4v(_write_4v(tmp_path, _grammar_4v(dict.fromkeys(_PAIRS, 16.0),
                                                               roles="[treble, inner, tenor, bass]")))


def check_a_four_part_share_out_of_range_is_refused(tmp_path: Path) -> None:
    pairs: dict[str, object] = dict.fromkeys(_PAIRS, 16.0)
    pairs["tenor+bass"] = 0
    with pytest.raises(AssertionError, match="percent"):
        load_support_shares_4v(_write_4v(tmp_path, _grammar_4v(pairs)))


def check_a_missing_four_part_grammar_names_the_tool_that_rebuilds_it(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_weave_support_4v"):
        load_support_shares_4v(tmp_path / "absent.yaml")


def check_support_sets_that_do_not_match_their_shares_are_refused() -> None:
    with pytest.raises(AssertionError, match="one share per support set"):
        SupportShares(share=(50.0, 50.0), population=15, sets=((0, 1), (0, 2), (1, 2)))
    with pytest.raises(AssertionError, match="the same number of roles"):
        SupportShares(share=(50.0, 50.0), population=15, sets=((0,), (1, 2)))
    with pytest.raises(AssertionError, match="each once"):
        SupportShares(share=(50.0, 50.0), population=15, sets=((1, 0), (2, 3)))


def check_a_support_grammar_for_an_unmined_part_count_is_refused() -> None:
    with pytest.raises(AssertionError, match="no mined role for every part"):
        support_shares_for(5)
