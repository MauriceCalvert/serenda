"""The planned stretto's parts (``weave.weave_stretto_plan``), its bass support (``weave_dwell.dwell_candidates``'
``as_bass``), the overhang the search reads after it (``weaver_search_steps.overhang``) and the march copy that leaves
the busy part to its subject (``weave_march.copy_notes``' ``busy``) -- plan_fidelity_spec.md S25.

Hand-laid (E008). Must-rejects: an inner support never doubles the subjects' head pitch class; a part sounding past
the others under a STATEMENT's ownership is no overhang; a busy part draws no march note.
"""
from fractions import Fraction

from common.domain_realisation import EntryOwner
from weave.weave_complex import example_a
from weave.weave_dwell import dwell_candidates
from weave.weave_march import copy_notes
from weave.weave_note import Placed
from weave.weave_parts import WeaveParts
from weave.weave_stretto_plan import stretto_followers
from weave.weaver_episode import ordered_models
from weave.weaver_search_steps import overhang

Q: Fraction = Fraction(1, 4)


def check_the_follower_is_the_farthest_part_a_tie_to_the_lower() -> None:
    four = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)
    assert stretto_followers(four, 0) == (3, 2, 1)
    assert stretto_followers(four, 3) == (0, 1, 2)
    assert stretto_followers(four, 1) == (3, 2, 0)
    assert stretto_followers(four, 2) == (0, 3, 1)
    three = WeaveParts(order=(0, 1, 2), first=0, foundation=2)
    assert stretto_followers(three, 1) == (2, 0), "an inner lead ties: the bass answers first"


def check_a_support_below_both_subjects_may_stand_on_their_head() -> None:
    lane, heads = (36, 55), [60, 72]   # two subjects opening on C, a support lane under both
    assert not any(m % 12 == 0 for m in dwell_candidates(key="C", lane=lane, harmony=heads, prev=None)), (
        "an inner support never doubles the head")
    assert 48 in dwell_candidates(key="C", lane=lane, harmony=heads, prev=None, as_bass=True), (
        "the bass under a stretto stands on the root")


def _note(voice: int, onset: Fraction, duration: Fraction, bar: int, role: str = "S") -> Placed:
    return Placed(pitch=60, onset=onset, duration=duration, voice=voice, degree=1, role=role, prov="t",
                  owner=EntryOwner(bar=bar))


def check_a_single_late_part_is_read_as_an_overhang() -> None:
    """A stretto follower's tail (S25) and, since S36, any one part sounding past the others: the march starts where
    the others end, the late part busy until its note is done -- never every part silent until the next half bar."""
    prefix = [_note(0, Fraction(3), Fraction(1), 4), _note(1, Fraction(3), Fraction(1), 4, role="dwell"),
              _note(2, Fraction(3) + Q, Fraction(1), 4)]
    assert overhang(prefix) == (Fraction(4), {2: Fraction(4) + Q})


def check_two_late_parts_or_one_part_alone_are_no_overhang() -> None:
    together = [_note(0, Fraction(3), Fraction(1), 4), _note(1, Fraction(3) + Q, Fraction(1), 4),
                _note(2, Fraction(3) + Q, Fraction(1), 4)]
    assert overhang(together) == (Fraction(4) + Q, {}), "two parts ending together: the latest note-off, none busy"
    alone = [_note(0, Fraction(3), Fraction(1) + Q, 4)]
    assert overhang(alone) == (Fraction(4) + Q, {}), "one part alone has no others to start with"


def check_a_busy_support_draws_no_march_note() -> None:
    cx = example_a()
    top, mid, bottom = cx.parts.order
    model = ordered_models(cx, 2, 1)[0]
    free = copy_notes(cx=cx, model=model, roles=(top, mid, bottom), c=0, onset=Fraction(0), exchange=True,
                      prevs=(None,), surface=[], prov="t")
    busy = copy_notes(cx=cx, model=model, roles=(top, mid, bottom), c=0, onset=Fraction(0), exchange=True,
                      prevs=(None,), surface=[], prov="t", busy=bottom)
    assert free is not None and busy is not None, "Example A carries this model's first copy: the fixture proves nothing"
    assert any(p.voice == bottom for p in free)
    assert not any(p.voice == bottom for p in busy), "the busy part's subject tail is the copy's held voice"
    assert [p for p in free if p.voice != bottom] == busy
