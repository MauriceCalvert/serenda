# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The woven MIRROR stretto (`weave_stretto.mirror_line`, `weaver_station_stretto.planned_stretto_candidates`).

The follower answers the lead's subject with its MELODIC INVERSION about the first note -- exactly
`theory.harmony_degrees.melodic_inversion`, the transform the subject library certifies `inversion_stretto_offsets`
against -- at the plan's certified delay (`EntrySpec.delay`, never re-derived). The geometry is the planned
stretto's (his R19, R3): the PLANNED lead leads, a follower from `stretto_followers` answers with the whole inversion,
every other part holds on its own side of the pair (one at three parts, two at four). The search records the deployed
mirror on its own entry (`weaver_search_steps.recorded`).

REJECT halves (E007): a mirror entry with no delay; a mirror coordinate already in the novelty set (yielded only
after every novel one); a mirror record against an entry the plan treats as a plain stretto.
"""
from fractions import Fraction

import pytest

from common.domain import EntrySpec
from theory.harmony_degrees import melodic_inversion
from weave.weave_complex import example_a, example_b
from weave.weave_deployed import WovenBody
from weave.weave_stretto import mirror_line
from weave.weave_stretto_plan import stretto_followers
from weave.weaver_search_steps import recorded
from weave.weaver_station import StrettoCoord
from weave.weaver_station_stretto import planned_stretto_candidates


def mirror_candidates(**kw):
    return planned_stretto_candidates(**kw, room=None)

_DELAYS: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))


def _mirror(bar: int, delay: Fraction | None, key: str = "Am") -> EntrySpec:
    return EntrySpec(bar=bar, local_key=key, lead_voice=0, treatment="mirror_stretto", register={}, delay=delay,
                     entry_bars=1, octaves={})


def check_the_answer_is_the_certified_melodic_inversion() -> None:
    for cx in (example_a(), example_b()):
        s = cx.lines[0]
        degrees, levels = melodic_inversion(degrees=s.degrees, pitch_levels=s.pitch_levels,
                                            opening_degree=s.degrees[0])
        m = mirror_line(s)
        assert (list(m.degrees), list(m.pitch_levels)) == (degrees, levels)
        assert m.durations == s.durations


def _deployed(cx, key: str) -> tuple[list, StrettoCoord, Fraction]:
    for delay in _DELAYS:
        got = next(mirror_candidates(cx=cx, entry=_mirror(4, delay, key), onset=Fraction(3), used=frozenset(),
                                     last={}), None)
        if got is not None:
            return got[0], got[1], delay
    raise AssertionError(f"no mirror stretto deploys on the {len(cx.parts.order)}-part example at {_DELAYS}")


# Example A only: example B's home statement faults as written at every level (parallel fifths S/CS1, a masked
# resolution), so it has no level to deploy a stretto at once no one-note repair rescues one (toccata_implement.md S4gg).
@pytest.mark.parametrize("make, key", [(example_a, "Am")])
def check_the_follower_answers_inverted_a_delay_later_over_the_holds(make, key: str) -> None:
    cx = make()
    block, coord, delay = _deployed(cx, key)
    lead, follow = 0, coord.follower
    assert (coord.kind, coord.delay, coord.lead) == ("mirror_stretto", delay, lead)
    assert follow in stretto_followers(cx.parts, lead)
    lead_notes = sorted((p for p in block if p.voice == lead), key=lambda p: p.onset)
    fol_notes = sorted((p for p in block if p.voice == follow), key=lambda p: p.onset)
    assert fol_notes[0].onset - lead_notes[0].onset == delay
    rise = [b.pitch - a.pitch for a, b in zip(lead_notes, lead_notes[1:])]
    fall = [b.pitch - a.pitch for a, b in zip(fol_notes, fol_notes[1:])]
    assert all((r > 0) == (f < 0) for r, f in zip(rise, fall) if r), "the answer moves against the subject"
    assert len(fol_notes) == len(cx.lines[0].durations), "the follower states the whole inversion (R3)"
    held = {p.voice for p in block if p.role == "dwell"}
    assert held == set(cx.parts.order) - {lead, follow}, "every other part holds"


def check_a_mirror_entry_without_its_delay_is_rejected() -> None:
    with pytest.raises(AssertionError, match="certified delay"):
        next(mirror_candidates(cx=example_a(), entry=_mirror(4, None), onset=Fraction(3), used=frozenset(), last={}))


def check_a_used_mirror_coordinate_is_skipped() -> None:
    cx = example_a()
    _block, coord, delay = _deployed(cx, "Am")
    again = [c for _, c in mirror_candidates(cx=cx, entry=_mirror(4, delay), onset=Fraction(3),
                                             used=frozenset({coord}), last={})]
    assert coord not in again[:-1] and again[-1] == coord, "a used coordinate only as the repeat backstop"

# `recorded` also writes the accepted block's realisation rows (weave_record): an empty block on an example complex
# adds only an empty spelling row, so these tests read the stretto and march records exactly as before.
_REC: dict = {"block": [], "heard": [], "cx": example_a(), "grid": None, "stamps": ()}


def check_the_search_records_a_mirror_on_its_own_entry_only() -> None:
    coord = StrettoCoord("mirror_stretto", 0, Fraction(1, 2), 2, 0)
    body = WovenBody(surface=[])
    got = recorded(body, coord, entries=[_mirror(4, Fraction(1, 2))], next_k=1, **_REC)
    assert isinstance(got, WovenBody) and got.strettos[0].bar == 4
    plain = EntrySpec(bar=4, local_key="Am", lead_voice=0, treatment="stretto", register={}, delay=Fraction(1, 2),
                      entry_bars=1, octaves={})
    with pytest.raises(AssertionError, match="mirror_stretto"):
        recorded(body, coord, entries=[plain], next_k=1, **_REC)
