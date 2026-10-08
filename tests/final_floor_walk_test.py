"""#0417's walk: a retrieved final the body's floor rules out is rejected and the draw walks on.

The final is drawn before the body is planned (#0346), so the draw cannot know the floor the
register plan gives the body. `refloor_final` re-walks the SAME seeded draw, at the SAME span, to
the first final with a whole-octave seat above that floor -- or refuses."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from cadence.cadence_retrieval import seatable_in
from cadence.finals_clausula import states_authentic_bass
from cadence.final_seat import floored_compasses
from common.constants import CLOSE_ROW_ACTUATOR_VOICES
from planner.cadence_final_draw import (
    FinalCadenceRequest, draw_final_cadence, key_tonic_pc, refloor_final)
from common.constants_cadence import CADENCE_TEMPLATES_PATH

# The keyboard's two hands, top to bottom, as the checker gates on them (their one body's union).
_COMPASSES: tuple[tuple[int, int], ...] = ((29, 89), (29, 89))
# A C-major two-voice draw whose final (BWV 595) has no seat above a body floor of 43 -- first found as invention
# C/1006 under the parked LS11 plan, re-pinned to seed 1016 when the finals pool was regenerated (dcml_programme.md
# S6). Drawn on the PLAIN frame: these checks are the walk's mechanics, and
# `check_the_floor_walk_keeps_the_authentic_frame` below holds the walk to the gate.
_REQUEST: FinalCadenceRequest = FinalCadenceRequest(
    local_key="C", metre=(4, 4), voice_count=2, final_family="authentic",
    running_subdivision=Fraction(1, 16), seed=1016, authentic_frame=False, compasses=_COMPASSES)


def _drawn():
    final = draw_final_cadence(request=_REQUEST, templates_path=CADENCE_TEMPLATES_PATH).retrieved
    assert final is not None, "the fixture's request must draw a retrieved final"
    return final


def check_a_final_the_floor_admits_is_kept() -> None:
    drawn = _drawn()
    assert refloor_final(request=_REQUEST, drawn=drawn, body_floor=None) is drawn
    assert refloor_final(request=_REQUEST, drawn=drawn, body_floor=30) is drawn


def check_a_final_the_floor_rules_out_walks_to_the_next_of_its_span() -> None:
    """Seed 1016: the drawn final has no seat above the floor 43; the walk takes the next final of
    the same draw and the same span that has one -- never a squeezed or a longer gesture."""
    drawn = _drawn()
    window = floored_compasses(compasses=_COMPASSES, body_floor=43)
    tonic = key_tonic_pc(key="C")
    assert not seatable_in(final=drawn, tonic_pc=tonic, compasses=window), (
        "the fixture no longer reproduces seed 1016's unseatable final")
    walked = refloor_final(request=_REQUEST, drawn=drawn, body_floor=43)
    assert walked.bwv != drawn.bwv and walked.bars == drawn.bars
    assert seatable_in(final=walked, tonic_pc=tonic, compasses=window)
    assert seatable_in(final=walked, tonic_pc=tonic, compasses=_COMPASSES)


def check_a_floor_no_final_can_meet_is_refused() -> None:
    """MUST REJECT: a body seated so high that no final of the span can close above it."""
    with pytest.raises(AssertionError, match="has a whole-octave seat above the body's floor"):
        refloor_final(request=_REQUEST, drawn=_drawn(), body_floor=82)


def check_an_n_voice_draw_is_not_floored() -> None:
    """Only the landing frame moves as one body; a three-line draw -- the actuator voices, whose row has no
    floor walk (its own `line_source`, S1.0 C16) -- seats each voice alone and is returned as drawn."""
    drawn = _drawn()
    three = replace(drawn, lines=(*drawn.lines, drawn.lines[-1]), line_source=CLOSE_ROW_ACTUATOR_VOICES)
    assert refloor_final(request=_REQUEST, drawn=three, body_floor=82) is three


def check_the_floor_walk_keeps_the_authentic_frame() -> None:
    """MUST REJECT a floor walk that forgets the Form's gate (`cadence.finals_clausula`): C/1034 draws the
    same final with the plain frame and the authentic one (BWV 205); above a body floor of 56 the plain
    walk re-draws BWV 604, which is no V-I in its own two lines, and the authentic walk passes it by."""
    plain = replace(_REQUEST, seed=1034)
    gated = replace(plain, authentic_frame=True)
    drawn = draw_final_cadence(request=gated, templates_path=CADENCE_TEMPLATES_PATH).retrieved
    assert drawn is not None and drawn == draw_final_cadence(
        request=plain, templates_path=CADENCE_TEMPLATES_PATH).retrieved
    forgot = refloor_final(request=plain, drawn=drawn, body_floor=56)
    assert forgot is not drawn and not states_authentic_bass(
        forgot.lines[1], tonic_pc=forgot.source_tonic_pc, mode="major"), "the fixture no longer walks onto a non-V-I frame"
    walked = refloor_final(request=gated, drawn=drawn, body_floor=56)
    assert walked is not drawn and states_authentic_bass(walked.lines[1], tonic_pc=walked.source_tonic_pc, mode="major")
