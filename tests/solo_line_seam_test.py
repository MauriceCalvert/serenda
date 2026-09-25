"""The V6/5 at a middle key's seam (`docs/Tier3_Design/cello_prelude_passage.md` S5.4 G12, S11.2; C2 S5a):
`fall: six_five`, held on the cello's gate and against the fixtures it must refuse. S5b, the seam's own re-fit
(`refit.fall: least_motion_seam`), was measured and refused (S11.2), so a fall's re-fit stayed `least_motion` in
both slices; since C3 (S12) the cello states `least_motion_fresh_entry` (a passage's first bar enters on strands no
earlier fall bar sounded) and the violin `least_motion`.

  * where a FREE bass ENTERS on its chord's third -- the first bar of M1, M3 and M4, each key's V6 over its leading
    tone -- a fall's ranks sound the chord's root, its fifth and the minor seventh above its root, one each, and
    never the bass's pitch class: the leading tone is not doubled. Every gate placement's entering bars are held to
    it, and `complete`, the value it replaces, is shown to double the bass there, so the fixture discriminates;
  * everywhere else a fall stays `complete`: a free bass after its entry, and a PINNED bass on its chord's third
    (the statement's vi, or VI, over T) -- a major triad there must not become a seventh chord;
  * a V6/5 is a dominant's: an entering chord that is not a major triad over its third -- a minor triad, a
    diminished one -- REFUSES, naming the fix, through the one definition (`fall_voicings`) and through the
    surface's re-fit (`fall_voicing`), never a quiet `complete`;
  * the violin states `complete`, and a rule no function implements refuses in each function and in the loader.
"""
from __future__ import annotations

import copy

import pytest

from common.domain import FramePlan, Passage
from common.domain_frame import MODES
from common.domain_frame_rules import FrameRules
from common.domain_model_parts import PITCH_CLASSES
from composition_model import solo_line_frame_rules
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_walk import COMPLETE, SIX_FIVE, fall_voicings, realised_triad
from composition_model.solo_line_passage_ranks import FRESH_ENTRY, LEAST_MOTION, Voicing, fall_voicing
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale
from tests.solo_line_frame_fixtures import GENRES, gate_placements, key_at
from theory.harmony_scale import parse_key

_CELLO = next(g for g in GENRES if g.slice == "cello_prelude")
_VIOLIN = next(g for g in GENRES if g.slice == "violin_prelude")
_UNIMPLEMENTED = "highest"            # a rule name no record's implementation knows
_V, _VI = NUMERALS.index("V"), NUMERALS.index("VI")
_FIFTH = 7                            # semitones from a root to its fifth
_SEVENTH = 10                         # semitones from a root to the minor seventh above it
_REFUSAL = "is not a major triad over its third"
# Scale indexes of a minor triad, then a diminished one, per mode: major ii and vii, minor iv and ii.
_NOT_DOMINANTS = {MODES[0]: (1, 6), MODES[1]: (3, 1)}


def _entered(*, plan: FramePlan, passage: Passage, rules: FrameRules, members: frozenset[int], fall: str,
             before: Voicing | None = None) -> Voicing:
    """A free-bass passage's bar under `members` by `fall` -- its entry where `before` is None."""
    return fall_voicing(members=members, passage=passage, floor=plan.compass[0], apex=plan.apex,
                        entry=plan.tonic + rules.passages.departure_near, spacing=rules.passages.spacing,
                        member=rules.passages.departure_member, fall=fall, before=before, heard=frozenset())


def _free(plan: FramePlan) -> list[Passage]:
    return [p for p in plan.passages if p.pin is None and p.bass is None]


def _dominant(plan: FramePlan, bar: int) -> tuple[int, frozenset[int]]:
    key = key_at(plan, bar)
    root = natural_scale(parse_key(key))[_V]
    return root, realised_triad(key=key, root=root)


def check_the_cello_states_six_five_and_the_violin_complete() -> None:
    cello, violin = (load_frame_rules(slice_name=g.slice) for g in (_CELLO, _VIOLIN))
    assert (cello.passages.fall, cello.surface.fall_refit) == (SIX_FIVE, FRESH_ENTRY)
    assert (violin.passages.fall, violin.surface.fall_refit) == (COMPLETE, LEAST_MOTION)


def check_a_free_v6_is_a_six_five_and_never_doubles_its_bass() -> None:
    rules = load_frame_rules(slice_name=_CELLO.slice)
    held = 0
    for _key, _draw, plan in gate_placements(_CELLO):
        for passage in _free(plan):
            root, members = _dominant(plan, passage.first_bar)
            bass, *upper = _entered(plan=plan, passage=passage, rules=rules, members=members, fall=SIX_FIVE)
            (third,) = members - {root, (root + _FIFTH) % PITCH_CLASSES}
            assert bass % PITCH_CLASSES == third, (plan.home_key, passage.role, bass)
            assert {p % PITCH_CLASSES for p in upper} == {root, (root + _FIFTH) % PITCH_CLASSES,
                                                         (root + _SEVENTH) % PITCH_CLASSES}, (plan.home_key, upper)
            doubled = _entered(plan=plan, passage=passage, rules=rules, members=members, fall=COMPLETE)
            assert third in {p % PITCH_CLASSES for p in doubled[1:]}, "the fixture must show `complete` doubling it"
            held += 1
    assert held, "no free-bass passage in the gate: the fixture proves nothing"


def check_a_free_bass_after_its_entry_keeps_the_complete_voicing() -> None:
    """The passage's second bar, from its V6/5 entry: the tonic it lands on, voiced as `complete` voices it; and the
    V over its third, re-fitted after an entry rather than entered, sounds its members, the third among them."""
    rules = load_frame_rules(slice_name=_CELLO.slice)
    for _key, _draw, plan in gate_placements(_CELLO):
        for passage in _free(plan):
            root, dominant = _dominant(plan, passage.first_bar)
            entry = _entered(plan=plan, passage=passage, rules=rules, members=dominant, fall=SIX_FIVE)
            key = key_at(plan, passage.first_bar + 1)
            tonic = realised_triad(key=key, root=natural_scale(parse_key(key))[0])
            assert _entered(plan=plan, passage=passage, rules=rules, members=tonic, fall=SIX_FIVE, before=entry) == (
                _entered(plan=plan, passage=passage, rules=rules, members=tonic, fall=COMPLETE, before=entry))
            later = fall_voicings(members=dominant, bass=entry[0], entering=False, apex=plan.apex,
                                  spacing=rules.passages.spacing, fall=SIX_FIVE)
            assert later == fall_voicings(members=dominant, bass=entry[0], entering=False, apex=plan.apex,
                                          spacing=rules.passages.spacing, fall=COMPLETE)
            assert later and all(set(dominant) == {p % PITCH_CLASSES for p in v} for v in later), later


def check_a_pinned_bass_on_its_third_keeps_the_complete_voicing() -> None:
    """The statement's vi (major) or VI (minor) over its pinned T: the bass is that triad's third -- a MAJOR triad's
    in minor -- and the rule names a free bass only, so the ranks sound the triad, the bass's pitch class among
    them, and never a seventh."""
    rules = load_frame_rules(slice_name=_CELLO.slice)
    for mode in MODES:
        _key, _draw, plan = next(g for g in gate_placements(_CELLO) if parse_key(g[0])[1] == mode)
        statement = next(p for p in plan.passages if p.role == "statement")
        members = realised_triad(key=plan.home_key, root=natural_scale(parse_key(plan.home_key))[_VI])
        assert statement.bass is not None and statement.bass % PITCH_CLASSES in members
        pinned = fall_voicing(members=members, passage=statement, floor=plan.compass[0], apex=plan.apex,
                              entry=plan.tonic, spacing=rules.passages.spacing,
                              member=rules.passages.departure_member, fall=SIX_FIVE, before=None,
                              heard=frozenset())
        assert pinned == fall_voicing(members=members, passage=statement, floor=plan.compass[0], apex=plan.apex,
                                      entry=plan.tonic, spacing=rules.passages.spacing,
                                      member=rules.passages.departure_member, fall=COMPLETE, before=None,
                                      heard=frozenset())
        assert {p % PITCH_CLASSES for p in pinned[1:]} == members, (mode, pinned)


def check_six_five_refuses_an_entering_chord_that_is_not_a_dominant() -> None:
    """Must reject: a minor triad (each gate key's ii in major, iv in minor) and a diminished one (vii in major, ii in
    minor) over a free bass entering on its third; must accept: the same minor triad after the entry (`complete`),
    and the key's V entering on its third. Both through the one definition and through the surface's re-fit."""
    rules = load_frame_rules(slice_name=_CELLO.slice)
    spacing = rules.passages.spacing
    refused = 0
    for key, _draw, plan in gate_placements(_CELLO):
        scale, mode = natural_scale(parse_key(key)), parse_key(key)[1]
        passage = _free(plan)[0]
        for index in _NOT_DOMINANTS[mode]:
            members = realised_triad(key=key, root=scale[index])
            third = scale[(index + 2) % len(scale)]
            bass = next(p for p in range(plan.compass[0], plan.apex) if p % PITCH_CLASSES == third)
            assert third in members, (key, index, sorted(members))
            with pytest.raises(AssertionError, match=_REFUSAL):
                fall_voicings(members=members, bass=bass, entering=True, apex=plan.apex, spacing=spacing,
                              fall=SIX_FIVE)
            with pytest.raises(AssertionError, match=_REFUSAL):
                _entered(plan=plan, passage=passage, rules=rules, members=members, fall=SIX_FIVE)
            assert fall_voicings(members=members, bass=bass, entering=False, apex=plan.apex, spacing=spacing,
                                 fall=SIX_FIVE) == fall_voicings(members=members, bass=bass, entering=False,
                                                                 apex=plan.apex, spacing=spacing, fall=COMPLETE)
            refused += 1
        _root, dominant = _dominant(plan, passage.first_bar)
        assert _entered(plan=plan, passage=passage, rules=rules, members=dominant, fall=SIX_FIVE)
    assert refused, "no gate key refused: the fixture proves nothing"


def check_a_fall_rule_no_function_implements_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    _key, _draw, plan = gate_placements(_CELLO)[0]
    rules = load_frame_rules(slice_name=_CELLO.slice)
    passage = _free(plan)[0]
    _root, dominant = _dominant(plan, passage.first_bar)
    for entering in (True, False):
        with pytest.raises(AssertionError, match="`fall` is one of"):
            fall_voicings(members=dominant, bass=plan.tonic, entering=entering, apex=plan.apex,
                          spacing=rules.passages.spacing, fall=_UNIMPLEMENTED)
    with pytest.raises(AssertionError, match="`fall` is one of"):
        _entered(plan=plan, passage=passage, rules=rules, members=dominant, fall=_UNIMPLEMENTED)
    doc = copy.deepcopy(read_grammar(slice_name=_CELLO.slice, name="passages.yaml"))
    doc["fall"]["value"] = _UNIMPLEMENTED

    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == "passages.yaml" else read_grammar(slice_name=slice_name, name=name)

    load_frame_rules.cache_clear()
    monkeypatch.setattr(solo_line_frame_rules, "read_grammar", read)
    with pytest.raises(AssertionError, match="fall one of"):
        load_frame_rules(slice_name=_CELLO.slice)
    load_frame_rules.cache_clear()
