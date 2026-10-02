# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The stretto's parts by FUNCTION, and the episode-model memo keyed on the seats (the parts core's W,
docs/Tier3_Design/nvoice_parts.md S10.6 items 142 and 146).

``weave_stretto.stretto_parts`` is the one statement of the stretto's roles the table
(``stretto_entries``) and the station (``weaver_station.stretto_candidates``) both read: the foundation
leads, the first part answers, the ONE part between them in the vertical order dwells. Proven here to
read the FORMATION, not an index: on the trio's parts in part order (the foundation last) it is
``(2, 0, 1)``; on an order whose foundation sits in the middle it is ``(1, 0, 2)`` (the foundation
leads wherever it sits). The call sites that read the order are ``weave_site_parts_test.py``'s.

``weaver_episode._models`` memoises ``sequence_models``, which seats its cells in the top and bottom
parts' bands and centres: its key reads those seats, so two complexes that differ only in one part's
band get two tables, each its own complex's.

A FOUR-part weave puts TWO parts between them and both hold (``stretto_notes`` through ``weave_dwell.dwell_pair``):
on Example B (four parts, three/four lines) every tabled delay sounds all four parts, the two supports under the
follower, over the lead, upper above lower.

REJECT halves (E007): an order with NO part between the foundation and the first part, and one with
THREE, both refused by ``stretto_parts`` (a stretto holds one dwell between its pair, two in a four-part weave).
"""
from dataclasses import replace

import pytest

from weave import weaver_episode
from fractions import Fraction

from weave.weave_complex import example_a, example_b
from weave.weave_episode import sequence_models
from weave.weave_parts import WeaveParts
from weave.weave_stretto import stretto_entries, stretto_notes, stretto_parts


def check_the_foundation_leads_on_the_trio_parts() -> None:
    assert stretto_parts(WeaveParts(order=(0, 1, 2), first=0, foundation=2)) == (2, 0, 1)


def check_the_foundation_leads_wherever_it_sits() -> None:
    assert stretto_parts(WeaveParts(order=(0, 2, 1), first=0, foundation=1)) == (1, 0, 2)


def check_no_part_between_the_foundation_and_the_first_part_is_rejected() -> None:
    with pytest.raises(AssertionError, match="a stretto needs one part there"):
        stretto_parts(WeaveParts(order=(0, 1, 2), first=0, foundation=1))


def check_three_parts_between_the_foundation_and_the_first_part_are_rejected() -> None:
    with pytest.raises(AssertionError, match="a stretto needs one part there"):
        stretto_parts(WeaveParts(order=(0, 1, 2, 3, 4), first=0, foundation=4))


def check_a_four_part_stretto_holds_both_inner_parts() -> None:
    cx = example_b()
    lead, follow, dwell = stretto_parts(cx.parts)
    assert (lead, follow, dwell) == (3, 0, 1)
    delays = stretto_entries(cx)
    assert delays, "Example B strettos at some delay with both inner parts holding"
    for delta in delays:
        notes = stretto_notes(cx=cx, delta=delta, lead_voice=lead, follow_voice=follow, dwell_voice=dwell,
                              level=0, onset=Fraction(0), prov="t")
        assert notes is not None
        held = {n.voice: n.pitch for n in notes if n.role == "dwell"}
        assert sorted(held) == [1, 2], "the two parts between the lead and the follower both hold"
        first = {v: min((n for n in notes if n.voice == v), key=lambda n: n.onset).pitch for v in (lead, follow)}
        assert first[follow] >= held[1] > held[2] >= first[lead], "supports between the subjects, upper above lower"


def check_the_episode_memo_keys_on_the_seats(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(weaver_episode, "_MODEL_MEMO", {})
    cx = example_a()
    wider = replace(cx, bands={**cx.bands, 0: (48, 96)})   # only the top part's band differs
    own = weaver_episode._models(cx, 3)
    other = weaver_episode._models(wider, 3)
    assert len(weaver_episode._MODEL_MEMO) == 2, "the memo key must read the parts' seats"
    assert own == sequence_models(cx, copies=3)
    assert other == sequence_models(wider, copies=3)
    weaver_episode._models(cx, 3)
    assert len(weaver_episode._MODEL_MEMO) == 2, "the same complex must hit its own entry"
