"""THE FRESH ENTRY (C3, `docs/Tier3_Design/cello_prelude_passage.md` S12; `passages.yaml` `refit.fall`), for every
genre on the passage engine (the harness, `tests/solo_line_frame_fixtures.py`).

`least_motion_fresh_entry` is `least_motion` on every bar but a fall passage's FIRST, which takes, among the voicings
whose three upper ranks (its STRANDS) no earlier fall bar of the piece sounded over ANY bass, the one nearest the close
voicing -- except over the HOME DOMINANT, which takes the close voicing. Whether a re-fit REMEMBERS the strands the
piece sounded is `solo_line_passage_ranks.FALL_REFITS`, the one predicate the surface and the loader read. Held here,
each on the genre's first gate placement, whatever the genre's committed `refit.fall` (the rules are restated with the
re-fit under test):

  * MUST-REJECT: a first bar every voicing of whose strands was heard refuses (L030), naming the passage and the bass;
  * MUST-REJECT: a first bar whose close voicing's strands were sounded over ANOTHER bass takes the next unheard
    voicing, never the close one a bass-included test would admit;
  * MUST-ACCEPT: over the home dominant a heard close voicing is taken (the waiver), and under `least_motion` a heard
    close voicing is taken (V1's), every later bar least motion from the bar before;
  * a re-fit that remembers adds each fall bar's strands to the state it hands on; `least_motion` adds none, so every
    state is V1's.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from common.domain import FramePlan
from common.domain_frame_rules import FrameRules
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_walk import fall_voicings, realised_triad
from composition_model.solo_line_passage import START, BarPart, bar_parts, bar_surface
from composition_model.solo_line_passage_ranks import FALL_REFITS, FRESH_ENTRY, LEAST_MOTION, fall_voicing
from composition_model.solo_line_walk_anchors import natural_scale
from tests.solo_line_frame_fixtures import PassageGenre, each_genre, gate_plans
from theory.harmony_scale import parse_key

_TONIC, _DOMINANT = 0, 4              # scale indexes of I and V
_ARRIVAL, _APPROACH = "arrival", "approach"


def _under(genre: PassageGenre, refit: str) -> FrameRules:
    """The genre's committed rules with `refit.fall` restated as `refit` (one of `FALL_REFITS`)."""
    rules = load_frame_rules(slice_name=genre.slice)
    assert refit in FALL_REFITS
    return replace(rules, surface=replace(rules.surface, fall_refit=refit))


def _first(plan: FramePlan, rules: FrameRules, role: str) -> BarPart:
    """The first bar of the section `role`."""
    return next(p for p in bar_parts(plan=plan, rules=rules) if p.passage is not None and p.passage.role == role
                and p.bar == p.passage.first_bar)


def _chord(plan: FramePlan, index: int) -> frozenset[int]:
    return realised_triad(key=plan.home_key, root=natural_scale(parse_key(plan.home_key))[index])


def _voiced(plan: FramePlan, rules: FrameRules, part: BarPart, members: frozenset[int],
            heard: frozenset[tuple[int, ...]]) -> tuple[int, ...]:
    """`fall_voicing` on a pinned-bass first bar under `members`, its strands never `heard`."""
    return fall_voicing(members=members, passage=part.passage, floor=plan.compass[0], apex=plan.apex,
                        entry=plan.tonic + rules.passages.departure_near, spacing=rules.passages.spacing,
                        member=rules.passages.departure_member, fall=rules.passages.fall, before=None, heard=heard)


def _found(plan: FramePlan, rules: FrameRules, part: BarPart, members: frozenset[int]) -> list[tuple[int, ...]]:
    """Every voicing's strands over the part's pinned bass, the close one first (`fall_voicings`' order)."""
    return fall_voicings(members=members, bass=part.passage.bass, entering=False, apex=plan.apex,
                         spacing=rules.passages.spacing, fall=rules.passages.fall)


@pytest.mark.parametrize("genre", each_genre())
def check_a_first_bar_with_every_strand_heard_refuses(genre: PassageGenre) -> None:
    plan, rules = gate_plans(genre)[0], load_frame_rules(slice_name=genre.slice)
    part, members = _first(plan, rules, _ARRIVAL), _chord(plan, _TONIC)
    found = _found(plan, rules, part, members)
    assert len(found) > 1, "the arrival's tonic has one voicing, so no fresh entry can be shown"
    with pytest.raises(AssertionError, match=r"the fresh entry has no voicing here \(L030\)"):
        _voiced(plan, rules, part, members, frozenset(found))


@pytest.mark.parametrize("genre", each_genre())
def check_close_strands_heard_over_another_bass_bar_the_close_voicing(genre: PassageGenre) -> None:
    """The close voicing's strands sounded over a bass a fifth lower: the upper-strand test bars them, so the entry
    takes the unheard voicing nearest the close one (ties to the most held notes, then the lower) -- not the close
    voicing, which a test including the bass would have admitted, the voicing heard being another."""
    plan, rules = gate_plans(genre)[0], load_frame_rules(slice_name=genre.slice)
    part, members = _first(plan, rules, _ARRIVAL), _chord(plan, _TONIC)
    close, *others = _found(plan, rules, part, members)
    sounded = (part.passage.bass - 7,) + close
    assert sounded != (part.passage.bass,) + close, "the heard voicing stands on another bass"
    nearest = min(others, key=lambda v: (sum(abs(a - b) for a, b in zip(v, close)),
                                         -sum(a == b for a, b in zip(v, close)), v))
    assert _voiced(plan, rules, part, members, frozenset({sounded[1:]})) == (part.passage.bass,) + nearest
    assert _voiced(plan, rules, part, members, frozenset()) == (part.passage.bass,) + close


@pytest.mark.parametrize("genre", each_genre())
def check_the_home_dominant_waives_the_fresh_entry(genre: PassageGenre) -> None:
    """MUST-ACCEPT: under the fresh entry the approach's first bar, over the home dominant, takes its close voicing
    though its strands were heard, and the arrival's first bar, over the tonic, is barred from its heard close
    strands; under `least_motion` both take the close voicing (V1's)."""
    plan = gate_plans(genre)[0]
    for refit in (FRESH_ENTRY, LEAST_MOTION):
        rules, remembers = _under(genre, refit), FALL_REFITS[refit]
        for role, index, waived in ((_APPROACH, _DOMINANT, True), (_ARRIVAL, _TONIC, False)):
            part, members = _first(plan, rules, role), _chord(plan, index)
            close = _voiced(plan, rules, part, members, frozenset())
            _pitches, (voicing, kept) = bar_surface(plan=plan, rules=rules, part=part, members=members,
                                                    before=(None, frozenset({close[1:]})))
            assert (voicing == close) == (waived or not remembers), (refit, role, voicing, close)
            assert kept == frozenset({close[1:]}) | (frozenset({voicing[1:]}) if remembers else frozenset()), (
                refit, role, kept)


@pytest.mark.parametrize("genre", each_genre())
def check_least_motion_remembers_nothing(genre: PassageGenre) -> None:
    """From `START`, a fall bar under `least_motion` hands on no strands, and one under the fresh entry its own; a
    gesture bar hands on what it inherited, under either."""
    plan = gate_plans(genre)[0]
    for refit in FALL_REFITS:
        rules = _under(genre, refit)
        part, members = _first(plan, rules, _ARRIVAL), _chord(plan, _TONIC)
        _pitches, (voicing, kept) = bar_surface(plan=plan, rules=rules, part=part, members=members, before=START)
        assert kept == (frozenset({voicing[1:]}) if FALL_REFITS[refit] else frozenset()), (refit, kept)
        gesture = next(p for p in bar_parts(plan=plan, rules=rules) if p.gesture is not None)
        heard = frozenset({voicing[1:]})
        assert bar_surface(plan=plan, rules=rules, part=gesture, members=_chord(plan, _TONIC),
                           before=(voicing, heard))[1] == (None, heard)
