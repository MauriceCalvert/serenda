# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Guards for a part's apex above its home (formation `apex_above`, fugue4 W-3).

The weave seats an entry's line as high as fits under the part's planned apex, which the arc sets 80% up the part's
INSTRUMENT band -- one apex for every part sharing an instrument. A part whose formation states `apex_above` has its
planned apex capped at its drawn home plus that many semitones, so the four-voice fugue's tenor seats round its own
home, not in the soprano's octave. Only the four-voice formations state it.

REJECT halves (E007): `apex_above` on a home the formation does not draw (band_centre) is refused at load, and a
non-positive value is refused; a part with no `apex_above` keeps the arc's apex exactly.
"""
from dataclasses import replace

import pytest

from common.formation_load import _part, load_formation
from weave.weave_complex import example_a
from weave.weave_parts import WeaveParts
from weave.weave_place import home_seat, realized_midis, seat
from weave.weave_register import planned_apex

_FOUR: WeaveParts = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)
_PART = {"name": "alto", "body": "player_2", "function": "line", "band": "body", "label": "alto"}


def check_the_four_voice_formations_state_seven() -> None:
    for name in ("keyboard_4_woven", "organ_4_woven"):
        assert [p.apex_above for p in load_formation(name).parts] == [7, 7, 7, 7]


def check_no_other_formation_states_it() -> None:
    for name in ("organ_trio", "trio_sonata", "trio_3", "keyboard_4_rh", "consort_4"):
        assert all(p.apex_above is None for p in load_formation(name).parts), name


def check_the_planned_apex_is_capped_at_the_home() -> None:
    wide = {v: (29, 89) for v in range(4)}
    cx = replace(example_a(), parts=_FOUR, compass=wide, bands=wide, centres={0: 73, 1: 67, 2: 58, 3: 51},
                 home_apex={1: 74, 2: 65})
    apex = planned_apex(cx=cx, register_apex=dict.fromkeys(range(4), 77))
    assert apex == {0: 77, 1: 74, 2: 65, 3: 77}


def check_an_undrawn_home_refuses_apex_above() -> None:
    """REJECT: a band_centre home has no drawn centre to measure from."""
    with pytest.raises(AssertionError):
        _part({**_PART, "home": {"kind": "band_centre", "half_width": 5}, "apex_above": 7}, "test part")


def check_a_non_positive_apex_above_is_refused() -> None:
    """REJECT: zero or negative semitones over the home is no apex."""
    with pytest.raises(AssertionError):
        _part({**_PART, "home": {"kind": "bound", "position": [0.5, 0.6], "half_width": 5}, "apex_above": 0},
              "test part")


def check_a_home_apex_part_seats_centred_on_its_home() -> None:
    """W-5: a part with a home apex seats nearest its drawn home within its compass -- never top-under-apex, which
    dropped the bass's subject an octave into the mud (fugue4 C/2, Bob: "every full bass statement is damaged")."""
    wide = {v: (29, 89) for v in range(4)}
    cx = replace(example_a(), parts=_FOUR, compass=wide, bands=wide, centres={0: 73, 1: 67, 2: 58, 3: 50},
                 home_apex={0: 80, 1: 74, 2: 65, 3: 57}, apex=dict.fromkeys(range(4), 57))
    line = cx.lines[0]
    for part, home in cx.centres.items():
        midis = sorted(realized_midis(line, cx.key, seat(cx=cx, line=line, voice=part, level=0), 0))
        median = midis[len(midis) // 2]
        assert abs(median - home) <= 6, (part, home, midis)


def check_a_part_without_a_home_apex_still_seats_under_the_apex() -> None:
    """REJECT the generalisation: a part with no home apex keeps the top-under-apex seat (every N=3 formation)."""
    wide = {v: (29, 89) for v in range(4)}
    cx = replace(example_a(), parts=_FOUR, compass=wide, bands=wide, centres=dict.fromkeys(range(4), 50),
                 apex=dict.fromkeys(range(4), 80))
    line = cx.lines[0]
    assert max(realized_midis(line, cx.key, seat(cx=cx, line=line, voice=3, level=0), 0)) > 70


def check_a_home_seat_joins_the_parts_last_pitch() -> None:
    """W-6: among the compass octaves, the one whose first note lies within a sixth of the part's last pitch wins over
    the one nearest the home; with no last pitch the home decides."""
    cx = example_a()
    line = cx.lines[0]
    at_home = home_seat(line=line, key=cx.key, level=0, compass=(29, 89), centre=60, prev=None)
    first = realized_midis(line, cx.key, at_home, 0)[0]
    joined = home_seat(line=line, key=cx.key, level=0, compass=(29, 89), centre=60, prev=first + 12)
    assert realized_midis(line, cx.key, joined, 0)[0] == first + 12


def check_a_far_last_pitch_falls_back_to_the_home() -> None:
    """REJECT: a last pitch no octave of the line can join within a sixth leaves the seat nearest the home."""
    cx = example_a()
    line = cx.lines[0]
    at_home = home_seat(line=line, key=cx.key, level=0, compass=(48, 76), centre=60, prev=None)
    assert home_seat(line=line, key=cx.key, level=0, compass=(48, 76), centre=60, prev=127) == at_home
