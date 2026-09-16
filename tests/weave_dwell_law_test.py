# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for the dwell law's register (finding #0410, src/weave/weave_dwell.py).

The held tone of the voice between two weaving voices sits in the LANE between them -- never above
the upper voice's attack, never under the lower voice's, never above its voice's planned apex --
and consecutive dwells of one device lie within an octave: where Bach's held inner voice sits
(tools/mine_sinfonia_dwell.py). A copy with no lawful dwell REFUSES its device (None), never plays
without its middle voice.

REJECT halves (E007): each register bound is fixed on a candidate the band-wide law offered and the
lane must drop -- the #0410 repro's own C5 over the flute's F4 among them; the refusals are fixed on
a complex whose dwell band lies wholly above the texture, where every episode, march and stretto must
refuse rather than emit a dwell-less copy.
"""
from dataclasses import replace
from fractions import Fraction
from itertools import islice

import pytest

from weave.weave_complex import WeaveComplex, example_a
from weave.weave_dwell import dwell_candidates, dwell_lane, dwell_note
from weave.weave_episode import episode_notes, sequence_models
from weave.weave_note import Placed
from weave.weave_stretto import stretto_entries, stretto_notes
from weave.weaver_episode import march_candidates

_BAND: tuple[int, int] = (53, 84)      # the harpsichord right hand's planning band (#0400)
_APEX: int = 78                        # its planned apex (80% up the band)


def _above_the_texture() -> WeaveComplex:
    """Example A with the dwell voice's band wholly above the top voice's band (60..84): no copy
    can hold a dwell between its weaving pair."""
    cx = example_a()
    return replace(cx, bands={**cx.bands, 1: (86, 96)})


# --- the lane (positive + REJECT) --------------------------------------------------------------

def check_the_lane_runs_from_the_lower_voice_to_the_upper_under_the_apex() -> None:
    assert dwell_lane(band=_BAND, apex=_APEX, upper=77, lower=52) == (53, 77)
    assert dwell_lane(band=_BAND, apex=_APEX, upper=83, lower=57) == (57, 78)
    assert dwell_lane(band=_BAND, apex=None, upper=83, lower=57) == (57, 83)


def check_no_dwell_rises_above_the_upper_weaving_voice() -> None:
    # The #0410 repro, bar 5 beat 3: the flute attacks F4 (65) over the left hand's A3 (57). The
    # band-wide law offered C5 (72) -- the dwell that played, above the flute -- and the lane drops it.
    # (No previous dwell here, so the reach cannot be what drops it: C5 also lay 13 from the B3 before.)
    band_wide = dwell_candidates(key="C", lane=_BAND, harmony=[65, 57], prev=None)
    assert 72 in band_wide, band_wide  # the fixture is live: the old law's floater
    lawful = dwell_candidates(key="C", lane=dwell_lane(band=_BAND, apex=_APEX, upper=65, lower=57),
                              harmony=[65, 57], prev=None)
    assert lawful and max(lawful) <= 65, lawful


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
        assert lower <= d.pitch <= upper, (d.prov, lower, d.pitch, upper)
    assert all(abs(b.pitch - a.pitch) <= 12 for a, b in zip(dwells, dwells[1:]))


def check_an_episode_with_no_lawful_dwell_is_refused() -> None:
    cx = _above_the_texture()
    model = next(m for m in sequence_models(cx, copies=3) if m[2] == -1)
    assert episode_notes(cx=cx, model=model, weave_voices=(0, 2), dwell_voice=1,
                         onset=Fraction(0), copies=3, prov="ep") is None


def check_the_march_stream_never_yields_a_dwell_less_copy() -> None:
    kept = list(islice(march_candidates(cx=example_a(), onset=Fraction(0), copies=3, direction=-1,
                                        seed=0, used=frozenset()), 3))
    assert len(kept) == 3
    assert all(sum(1 for p in block if p.role == "dwell") == 3 for block, _ in kept)
    refused = list(march_candidates(cx=_above_the_texture(), onset=Fraction(0), copies=3,
                                    direction=-1, seed=0, used=frozenset()))
    assert refused == []


def check_a_stretto_dwell_sits_between_its_two_subjects() -> None:
    st = stretto_notes(cx=example_a(), delta=Fraction(1, 2), lead_voice=2, follow_voice=0,
                       dwell_voice=1, level=3, onset=Fraction(0), prov="st")
    assert st is not None
    (dwell,) = [p for p in st if p.role == "dwell"]
    lead = min((p for p in st if p.voice == 2), key=lambda p: p.onset)
    follower = min((p for p in st if p.voice == 0), key=lambda p: p.onset)
    assert lead.pitch <= dwell.pitch <= follower.pitch, (lead.pitch, dwell.pitch, follower.pitch)


def check_a_stretto_with_no_lawful_dwell_is_refused_and_untabled() -> None:
    cx = _above_the_texture()
    assert stretto_notes(cx=cx, delta=Fraction(1, 2), lead_voice=2, follow_voice=0, dwell_voice=1,
                         level=0, onset=Fraction(0), prov="st") is None
    assert stretto_entries(cx, 0) == ()


def check_a_stretto_dwell_voice_outside_the_pair_is_rejected() -> None:
    with pytest.raises(AssertionError):
        stretto_notes(cx=example_a(), delta=Fraction(1, 2), lead_voice=2, follow_voice=1,
                      dwell_voice=0, level=0, onset=Fraction(0), prov="st")
