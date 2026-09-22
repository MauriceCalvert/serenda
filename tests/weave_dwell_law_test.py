# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the dwell law's register and its support rotation (#0410, #0430, #0411).

The held tone of the SUPPORTING voice sits in the LANE on its own side of the weaving pair -- for
the middle voice, between them: never above the upper voice's attack, never under the lower
voice's, never above its voice's planned apex -- and consecutive dwells of one device lie within
an octave: where Bach's held inner voice sits (tools/mine_sinfonia_dwell.py). A copy with no
lawful dwell REFUSES its device (None), never plays without its middle voice.

#0411 makes WHICH voice holds rotate per copy over the mined shares, so the same law is read ABOVE
the pair for a treble support and BELOW it for a bass one, and a march refuses only when NO voice
can hold. What is pinned here is that the rotation is a rotation and not a relaxation: the
fixed-role path still refuses the #0410 fixture that the rotating path survives by handing the
posture to an outer voice.

#0411 (2026-09-23) adds the ONSET margin: a hold is never struck on the pitch of the voice weaving
beside it, and a hold between the pair starts at least a minor third under the upper voice -- Bach's
long holds, 129 of 129 a minor third under the treble, 116 of 116 above the inner voice, 56 of 56
below it (tools/probe_hold_sides.py). Blind Bob: *"the lead meets the inner voice on LITERAL UNISON."*

#0430 adds the OTHER end of the reach: a device's FIRST dwell is drawn nearest the dwell voice's own
last sounding pitch (``weave_note.last_pitches``, threaded by the search) and within an octave of it,
so the hold continues the line's register instead of restarting at the lane's floor beside the bass.

REJECT halves (E007): each register bound is fixed on a candidate the band-wide law offered and the
lane must drop -- the #0410 repro's own C5 over the flute's F4 among them; the refusals are fixed on
a complex whose dwell band lies wholly above the texture, where every episode, march and stretto must
refuse rather than emit a dwell-less copy; and on a line more than an octave from every tone its lane
offers, where the device must refuse rather than drop to the floor.
"""
from dataclasses import replace
from fractions import Fraction
from itertools import islice

import pytest

from weave.weave_complex import WeaveComplex, example_a
from weave.weave_dwell import dwell_candidates, dwell_lane, dwell_note, support_side
from weave.weave_episode import sequence_models
from weave.weave_march import episode_notes, march_notes
from weave.weave_note import Placed, last_pitches
from weave.weave_stretto import stretto_entries, stretto_notes
from weave.weaver_episode import march_candidates

_BAND: tuple[int, int] = (53, 84)      # the harpsichord right hand's planning band (#0400)
_APEX: int = 78                        # its planned apex (80% up the band)
_UNDER_THE_TEXTURE: int = 20           # an apex below every band Example A plans: no lane anywhere


def _above_the_texture() -> WeaveComplex:
    """Example A with the dwell voice's band wholly above the top voice's band (60..84): no copy
    can hold a dwell between its weaving pair."""
    cx = example_a()
    return replace(cx, bands={**cx.bands, 1: (86, 96)})


def _no_lawful_support() -> WeaveComplex:
    """Example A with every voice's planned apex under the whole texture: the lane's ceiling is the
    apex on every side, so no voice can support anywhere and a march must refuse (#0411)."""
    return replace(example_a(), apex=dict.fromkeys((0, 1, 2), _UNDER_THE_TEXTURE))


# --- the lane (positive + REJECT) --------------------------------------------------------------

def check_the_lane_runs_from_the_lower_voice_to_a_third_under_the_upper_under_the_apex() -> None:
    assert dwell_lane(band=_BAND, apex=_APEX, upper=77, lower=52) == (53, 74)
    assert dwell_lane(band=_BAND, apex=_APEX, upper=83, lower=57) == (57, 78)
    assert dwell_lane(band=_BAND, apex=None, upper=83, lower=57) == (57, 80)


def check_the_lane_is_read_on_the_supporting_voice_s_own_side() -> None:
    # #0411: the support role rotates, so the same law is read ABOVE the pair for a treble support
    # and BELOW it for a bass one. The pair's attacks are 65 (upper) and 57 (lower).
    assert dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=57, side="between") == (57, 62)
    assert dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=57, side="above") == (66, 78)
    assert dwell_lane(band=_BAND, apex=None, upper=65, lower=57, side="below") == (53, 57)


def check_a_hold_is_never_struck_on_the_pitch_of_the_voice_weaving_beside_it() -> None:
    # REJECT (E007), one per side: the attack-bounded lane OFFERED the unison and the lane drops it.
    # Between the pair it is the #0410 repro's own dwell -- F4 held on the flute's F4 over A3.
    old_between = dwell_candidates(key="C", lane=(57, 65), harmony=[65, 57], prev=None)
    assert 65 in old_between, old_between                    # the fixture is live
    between = dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=57, side="between")
    assert 65 not in dwell_candidates(key="C", lane=between, harmony=[65, 57], prev=None)
    # A treble hold over an inner voice attacking E4, the bass on C3: the old floor was E4 itself.
    old_above = dwell_candidates(key="C", lane=(64, 78), harmony=[64, 48], prev=None)
    assert 64 in old_above, old_above
    above = dwell_lane(band=_BAND, apex=_APEX, upper=64, lower=48, side="above")
    assert 64 not in dwell_candidates(key="C", lane=above, harmony=[64, 48], prev=None)
    # A bass hold under the inner voice's E4 needs no margin: that voice is the pair's LOWEST, and
    # the dwell law never doubles the lowest attacking pitch class -- its lane keeps E4, its
    # candidates never did.
    below = dwell_lane(band=_BAND, apex=None, upper=72, lower=64, side="below")
    assert below[1] == 64, below
    assert 64 not in dwell_candidates(key="C", lane=below, harmony=[72, 64], prev=None)


def check_a_dwell_shorter_than_the_measured_hold_is_refused() -> None:
    # REJECT: the margins were measured on holds of a dotted crotchet or longer; a crotchet dwell
    # is a hold nobody measured, and laying one must throw rather than borrow the law.
    pair = [Placed(pitch=69, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=6,
                   role="x", prov="hi"),
            Placed(pitch=57, onset=Fraction(0), duration=Fraction(1, 4), voice=2, degree=6,
                   role="y", prov="lo")]
    with pytest.raises(AssertionError):
        dwell_note(key="C", metre=(4, 4), surface=pair, lane=(57, 66), harmony=[69, 57], prev=None,
                   onset=Fraction(0), duration=Fraction(1, 4), voice=1, prov="d")


def check_a_lane_with_no_room_on_its_own_side_is_empty() -> None:
    # REJECT (E007): each side has its own way of running out of room, and each must come back
    # empty rather than silently widening to another side's lane.
    above = dwell_lane(band=_BAND, apex=_APEX, upper=80, lower=57, side="above")
    assert above[0] > above[1], above          # the pair's top is already over the planned apex
    below = dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=50, side="below")
    assert below[0] > below[1], below          # the pair's bottom is under the band's floor
    assert dwell_candidates(key="C", lane=above, harmony=[80, 57], prev=None) == []


def check_the_support_side_follows_the_register_positions() -> None:
    assert support_side(support=0, weave_voices=(1, 2)) == "above"
    assert support_side(support=1, weave_voices=(0, 2)) == "between"
    assert support_side(support=2, weave_voices=(0, 1)) == "below"
    with pytest.raises(AssertionError):   # REJECT: a voice cannot both weave and support
        support_side(support=1, weave_voices=(1, 2))


def check_no_dwell_rises_above_the_upper_weaving_voice() -> None:
    # The #0410 repro, bar 5 beat 3: the flute attacks F4 (65) over the left hand's A3 (57). The
    # band-wide law offered C5 (72) -- the dwell that played, above the flute -- and the lane drops it.
    # (No previous dwell here, so the reach cannot be what drops it: C5 also lay 13 from the B3 before.)
    band_wide = dwell_candidates(key="C", lane=_BAND, harmony=[65, 57], prev=None)
    assert 72 in band_wide, band_wide  # the fixture is live: the old law's floater
    lawful = dwell_candidates(key="C", lane=dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=57),
                              harmony=[65, 57], prev=None)
    # Empty since #0411: the only lawful tone the old lane held was the flute's own F4, which the
    # onset margin refuses (check_a_hold_is_never_struck_on_the_pitch_of_the_voice_weaving_beside_it).
    assert all(m <= 65 - 3 for m in lawful), lawful


def check_no_dwell_exceeds_the_planned_apex() -> None:
    # An octave dyad C6 over C3: the band offers E5 and A5, above an apex of 71.
    band_wide = dwell_candidates(key="C", lane=_BAND, harmony=[84, 48], prev=None)
    assert any(m > 71 for m in band_wide), band_wide
    lawful = dwell_candidates(key="C", lane=dwell_lane(band=_BAND, apex=71, upper=84, lower=48),
                              harmony=[84, 48], prev=None)
    assert lawful and max(lawful) <= 71, lawful


def check_no_dwell_sinks_under_the_lower_weaving_voice() -> None:
    # The #0410 repro's bar-22 stretto held F3 (53) under the left hand's A3 (57).
    band_wide = dwell_candidates(key="C", lane=_BAND, harmony=[57, 81], prev=None)
    assert 53 in band_wide, band_wide
    lawful = dwell_candidates(key="C", lane=dwell_lane(band=_BAND, apex=_APEX, upper=81, lower=57),
                              harmony=[57, 81], prev=None)
    assert lawful and min(lawful) >= 57, lawful


def check_consecutive_dwells_lie_within_an_octave() -> None:
    lane = dwell_lane(band=_BAND, apex=None, upper=84, lower=40)
    unbound = dwell_candidates(key="C", lane=lane, harmony=[84, 48], prev=None)
    assert any(abs(m - 57) > 12 for m in unbound), unbound  # the fixture is live
    bound = dwell_candidates(key="C", lane=lane, harmony=[84, 48], prev=57)
    assert bound and all(abs(m - 57) <= 12 for m in bound), bound


def check_a_device_enters_its_first_dwell_from_the_voices_own_line() -> None:
    # #0430: with no previous note the lane's lowest tone wins, next to the lower weaving voice;
    # handed the voice's own last sounding pitch the draw is nearest THAT, within an octave of it.
    lane = dwell_lane(band=_BAND, apex=_APEX, upper=81, lower=57)
    floor_first = dwell_candidates(key="C", lane=lane, harmony=[57, 81], prev=None)
    assert floor_first[0] == min(floor_first), floor_first   # the fixture is live: lowest-first
    assert floor_first[0] <= 60, floor_first
    from_line = dwell_candidates(key="C", lane=lane, harmony=[57, 81], prev=76)
    assert from_line, from_line
    assert all(abs(m - 76) <= 12 for m in from_line), from_line
    assert abs(from_line[0] - 76) == min(abs(m - 76) for m in floor_first), (from_line, floor_first)


def check_a_line_out_of_reach_of_its_lane_refuses_the_device() -> None:
    # REJECT: the voice's own line is more than an octave from every lawful tone of the lane, so
    # the copy has no dwell at all -- the device refuses rather than dropping to the lane's floor.
    lane = dwell_lane(band=_BAND, apex=_APEX, upper=67, lower=57)
    assert dwell_candidates(key="C", lane=lane, harmony=[67, 57], prev=None), "fixture is dead"
    assert dwell_candidates(key="C", lane=lane, harmony=[67, 57], prev=84) == []
    pair = [Placed(pitch=67, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=5,
                   role="x", prov="hi"),
            Placed(pitch=57, onset=Fraction(0), duration=Fraction(1, 2), voice=2, degree=6,
                   role="y", prov="lo")]
    assert dwell_note(key="C", metre=(4, 4), surface=pair, lane=lane, harmony=[67, 57], prev=84,
                      onset=Fraction(0), duration=Fraction(1, 2), voice=1, prov="d") is None


def check_the_surfaces_last_pitch_per_voice_is_what_the_dwell_reads() -> None:
    surface = [Placed(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1,
                      role="S", prov="a"),
               Placed(pitch=67, onset=Fraction(1, 2), duration=Fraction(1, 4), voice=1, degree=5,
                      role="S", prov="b"),
               Placed(pitch=48, onset=Fraction(1, 4), duration=Fraction(1, 4), voice=2, degree=1,
                      role="CS2", prov="c")]
    assert last_pitches(surface) == {1: 67, 2: 48}
    assert last_pitches([]) == {}


def check_a_march_holds_its_first_dwell_near_the_voices_last_note() -> None:
    cx = example_a()
    prev: int = 74
    (block, _), = islice(march_candidates(cx=cx, onset=Fraction(0), copies=3, direction=-1, seed=0,
                                          used=frozenset(), last={1: prev}), 1)
    first = min((p for p in block if p.role == "dwell"), key=lambda p: p.onset)
    assert abs(first.pitch - prev) <= 12, (first.pitch, prev)
    (floor_block, _), = islice(march_candidates(cx=cx, onset=Fraction(0), copies=3, direction=-1,
                                                seed=0, used=frozenset(), last={}), 1)
    floor = min((p for p in floor_block if p.role == "dwell"), key=lambda p: p.onset)
    assert abs(first.pitch - prev) < abs(floor.pitch - prev), (first.pitch, floor.pitch, prev)


def check_a_crossed_pair_leaves_no_lawful_dwell() -> None:
    lane = dwell_lane(band=_BAND, apex=_APEX, upper=55, lower=60)
    assert lane[0] > lane[1], lane
    assert dwell_candidates(key="C", lane=lane, harmony=[55, 60], prev=None) == []
    pair = [Placed(pitch=55, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=5,
                   role="x", prov="hi"),
            Placed(pitch=60, onset=Fraction(0), duration=Fraction(1, 2), voice=2, degree=1,
                   role="y", prov="lo")]
    assert dwell_note(key="C", metre=(4, 4), surface=pair, lane=lane, harmony=[55, 60], prev=None,
                      onset=Fraction(0), duration=Fraction(1, 2), voice=1, prov="d") is None


# --- episodes, marches and strettos (positive + REJECT the dwell-less copy) ---------------------

def check_every_episode_copy_holds_a_dwell_between_its_pair() -> None:
    cx = example_a()
    model = next(m for m in sequence_models(cx, copies=3) if m[2] == -1)
    ep = episode_notes(cx=cx, model=model, weave_voices=(0, 2), dwell_voice=1,
                       onset=Fraction(0), copies=3, prov="ep")
    assert ep is not None
    dwells = sorted((p for p in ep if p.role == "dwell"), key=lambda p: p.onset)
    assert len(dwells) == 3, [p.prov for p in dwells]
    for d in dwells:
        upper = next(p.pitch for p in ep if p.voice == 0 and p.onset == d.onset)
        lower = next(p.pitch for p in ep if p.voice == 2 and p.onset == d.onset)
        assert lower <= d.pitch <= upper - 3, (d.prov, lower, d.pitch, upper)
    assert all(abs(b.pitch - a.pitch) <= 12 for a, b in zip(dwells, dwells[1:]))


def check_an_episode_with_no_lawful_dwell_is_refused() -> None:
    cx = _above_the_texture()
    model = next(m for m in sequence_models(cx, copies=3) if m[2] == -1)
    assert episode_notes(cx=cx, model=model, weave_voices=(0, 2), dwell_voice=1,
                         onset=Fraction(0), copies=3, prov="ep") is None


def check_the_march_stream_never_yields_a_dwell_less_copy() -> None:
    kept = list(islice(march_candidates(cx=example_a(), onset=Fraction(0), copies=3, direction=-1,
                                        seed=0, used=frozenset(), last={}), 3))
    assert len(kept) == 3
    assert all(sum(1 for p in block if p.role == "dwell") == 3 for block, _ in kept)
    refused = list(march_candidates(cx=_no_lawful_support(), onset=Fraction(0), copies=3,
                                    direction=-1, seed=0, used=frozenset(), last={}))
    assert refused == []


def check_a_march_supports_from_an_outer_voice_when_the_middle_one_cannot() -> None:
    # #0411: the support ROTATES, so a copy the middle voice cannot hold is not the end of the
    # march -- an outer voice takes the posture and the model stays a candidate. The fixed-role
    # path above still refuses the same complex, which is what makes this a rotation and not a
    # relaxation of the dwell law.
    cx = _above_the_texture()
    model = next(m for m in sequence_models(cx, copies=3) if m[2] == -1)
    assert episode_notes(cx=cx, model=model, weave_voices=(0, 2), dwell_voice=1,
                         onset=Fraction(0), copies=3, prov="ep") is None
    kept = list(islice(march_candidates(cx=cx, onset=Fraction(0), copies=3, direction=-1,
                                        seed=0, used=frozenset(), last={}), 1))
    assert kept, "no march survives, so the rotation never reached an outer voice"
    (block, _coord) = kept[0]
    assert {p.voice for p in block if p.role == "dwell"} <= {0, 2}


def check_a_march_rotates_the_support_and_holds_it_on_its_own_side() -> None:
    cx = example_a()
    model = next(m for m in sequence_models(cx, copies=3) if m[2] == -1)
    block = march_notes(cx=cx, model=model, orders=((0, 1, 2), (1, 0, 2), (2, 1, 0)),
                        onset=Fraction(0), prov="m", last={})
    assert block is not None
    dwells = sorted((p for p in block if p.role == "dwell"), key=lambda p: p.onset)
    assert len(dwells) == 3
    assert len({p.voice for p in dwells}) > 1, [p.voice for p in dwells]
    for d in dwells:
        pair = sorted((p.pitch for p in block
                       if p.voice != d.voice and p.onset == d.onset), reverse=True)
        side = support_side(support=d.voice,
                            weave_voices=tuple(p.voice for p in block
                                               if p.voice != d.voice and p.onset == d.onset))
        expected = {"above": d.pitch > pair[0], "between": pair[1] <= d.pitch <= pair[0] - 3,
                    "below": d.pitch < pair[1]}
        assert expected[side], (d.prov, side, d.pitch, pair)


def check_a_stretto_dwell_sits_between_its_two_subjects() -> None:
    st = stretto_notes(cx=example_a(), delta=Fraction(1, 2), lead_voice=2, follow_voice=0,
                       dwell_voice=1, level=3, onset=Fraction(0), prov="st")
    assert st is not None
    (dwell,) = [p for p in st if p.role == "dwell"]
    lead = min((p for p in st if p.voice == 2), key=lambda p: p.onset)
    follower = min((p for p in st if p.voice == 0), key=lambda p: p.onset)
    assert lead.pitch <= dwell.pitch <= follower.pitch - 3, (lead.pitch, dwell.pitch, follower.pitch)


def check_a_stretto_with_no_lawful_dwell_is_refused_and_untabled() -> None:
    cx = _above_the_texture()
    assert stretto_notes(cx=cx, delta=Fraction(1, 2), lead_voice=2, follow_voice=0, dwell_voice=1,
                         level=0, onset=Fraction(0), prov="st") is None
    assert stretto_entries(cx, 0) == ()


def check_a_stretto_dwell_voice_outside_the_pair_is_rejected() -> None:
    with pytest.raises(AssertionError):
        stretto_notes(cx=example_a(), delta=Fraction(1, 2), lead_voice=2, follow_voice=1,
                      dwell_voice=0, level=0, onset=Fraction(0), prov="st")
