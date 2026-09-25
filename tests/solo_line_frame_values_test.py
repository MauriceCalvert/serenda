"""The VALUES the passage engine implements for the records each slice states
(`docs/Tier3_Design/cello_prelude_passage.md` S5.4 G4, G7, G8), for every genre on the engine (the harness,
`tests/solo_line_frame_fixtures.py`) -- including the values no committed slice states yet. The cello states them at
the rewrite's commit 6; until then they live as branches inside the functions that implement their records' other
values (S5.4: reach counts functions), and are held here on the genre's own gate:

  * `dominant: above_tonic` puts D above T, inside the octave, on the dominant's pitch class, in every gate key, and
    moves nothing else of the coordinates;
  * `other: distinct` admits some of `far`'s pitches and never the pin's or the walker's pitch CLASS, at every bar of
    every gate placement's pin passages under every root the walk admits there -- and it does exclude one somewhere
    (the octave of the walker `far` lets O take: the violin's hollow pin bars, V1's D2);
  * `departure_bass.member: third` reads a major and a minor triad's third from the chord alone (each gate key's
    tonic triad: its scale degree 3), refuses a chord with no unique root (the key's diminished triad), and refuses
    a free bass whose chord has no voiced third -- never a fallback onto another member -- where `nearest` enters on
    the one member that has a voicing, the root (under `fall: complete`, the voicing that apex is measured by: the
    `six_five` voicing is held in `tests/solo_line_seam_test.py`);
  * each implementing function refuses a value it does not implement (the loader refuses it first, at load).
"""
from __future__ import annotations

import pytest

from common.domain_frame import MODES
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_frame_keys import ABOVE_TONIC, coordinates
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_walk import (COMPLETE, DISTINCT, DOMINANT_INDEX, FAR, NEAREST, THIRD,
                                                    bass_classes, other_pitches, realised_triad, voicings)
from composition_model.solo_line_passage_ranks import fall_voicing
from composition_model.solo_line_walk_anchors import natural_scale
from tests.solo_line_frame_fixtures import PassageGenre, each_genre, gate_placements, key_at
from theory.harmony_scale import parse_key

_UNIMPLEMENTED = "highest"            # a rule name no record's implementation knows


@pytest.mark.parametrize("genre", each_genre())
def check_above_tonic_puts_d_above_t_on_its_pitch_class(genre: PassageGenre) -> None:
    rules = load_frame_rules(slice_name=genre.slice)
    for key in genre.expected.gate:
        own = coordinates(home_key=key, apex_above=rules.apex_above, dominant_rule=rules.dominant,
                          open_strings=genre.open_strings, compass=genre.compass)
        tonic, dominant, apex = coordinates(home_key=key, apex_above=rules.apex_above, dominant_rule=ABOVE_TONIC,
                                            open_strings=genre.open_strings, compass=genre.compass)
        assert tonic < dominant < tonic + PITCH_CLASSES and (tonic, apex) == (own[0], own[2]), key
        assert dominant % PITCH_CLASSES == natural_scale(parse_key(key))[DOMINANT_INDEX], key


@pytest.mark.parametrize("genre", each_genre())
def check_distinct_keeps_the_other_rank_off_the_pin_and_walker_classes(genre: PassageGenre) -> None:
    narrowed = 0
    for _key, _draw, plan in gate_placements(genre):
        for passage in (p for p in plan.passages if p.pin is not None):
            for bar in range(passage.first_bar, passage.last_bar + 1):
                taken = {passage.pin % PITCH_CLASSES, passage.walker[bar - passage.first_bar] % PITCH_CLASSES}
                for root in plan.walk.admits[bar]:
                    members = realised_triad(key=key_at(plan, bar), root=root)
                    far, distinct = (other_pitches(members=members, passage=passage, bar=bar, floor=plan.compass[0],
                                                   apex=plan.apex, other=rule) for rule in (FAR, DISTINCT))
                    assert set(distinct) <= set(far) and not {p % PITCH_CLASSES for p in distinct} & taken
                    narrowed += distinct != far
    assert narrowed, "`distinct` excludes nothing `far` admits anywhere in the gate: the fixture proves nothing"


@pytest.mark.parametrize("genre", each_genre())
def check_the_third_is_read_from_the_chord_alone(genre: PassageGenre) -> None:
    for key in genre.expected.gate:
        scale, mode = natural_scale(parse_key(key)), parse_key(key)[1]
        triad = realised_triad(key=key, root=scale[0])
        assert bass_classes(members=triad, member=THIRD) == {scale[2]}, key
        assert bass_classes(members=triad, member=NEAREST) == triad, key
        diminished = realised_triad(key=key, root=scale[len(scale) - 1] if mode == MODES[0] else scale[1])
        with pytest.raises(AssertionError, match="has no unique root"):
            bass_classes(members=diminished, member=THIRD)


@pytest.mark.parametrize("genre", each_genre())
def check_a_third_entry_with_no_voiced_third_refuses(genre: PassageGenre) -> None:
    """No fallback (L030): under the lowest apex at which any member carries a voicing -- the root, the lowest -- a
    `nearest` free bass enters on the root, and a `third` one refuses."""
    _key, _draw, plan = gate_placements(genre)[0]
    spacing = load_frame_rules(slice_name=genre.slice).passages.spacing
    free = next(p for p in plan.passages if p.pin is None and p.bass is None)
    triad = realised_triad(key=plan.home_key, root=natural_scale(parse_key(plan.home_key))[0])
    apex = next(a for a in range(plan.tonic + 1, plan.apex + 1)
                if voicings(members=triad, bass=plan.tonic, apex=a, spacing=spacing))
    entered = fall_voicing(members=triad, passage=free, floor=plan.tonic, apex=apex, entry=plan.tonic,
                           spacing=spacing, member=NEAREST, fall=COMPLETE, before=None, heard=frozenset())
    assert entered[0] == plan.tonic
    with pytest.raises(AssertionError, match="carries a voicing, so the free bass has nowhere to enter"):
        fall_voicing(members=triad, passage=free, floor=plan.tonic, apex=apex, entry=plan.tonic, spacing=spacing,
                     member=THIRD, fall=COMPLETE, before=None, heard=frozenset())


@pytest.mark.parametrize("genre", each_genre())
def check_a_function_refuses_a_rule_it_does_not_implement(genre: PassageGenre) -> None:
    _key, _draw, plan = gate_placements(genre)[0]
    rules = load_frame_rules(slice_name=genre.slice)
    pin = next(p for p in plan.passages if p.pin is not None)
    triad = realised_triad(key=plan.home_key, root=natural_scale(parse_key(plan.home_key))[0])
    with pytest.raises(AssertionError, match="`dominant` is one of"):
        coordinates(home_key=plan.home_key, apex_above=rules.apex_above, dominant_rule=_UNIMPLEMENTED,
                    open_strings=genre.open_strings, compass=genre.compass)
    with pytest.raises(AssertionError, match="`other` is one of"):
        other_pitches(members=triad, passage=pin, bar=pin.first_bar, floor=plan.compass[0], apex=plan.apex,
                      other=_UNIMPLEMENTED)
    with pytest.raises(AssertionError, match="`departure_bass.member` is one of"):
        bass_classes(members=triad, member=_UNIMPLEMENTED)
