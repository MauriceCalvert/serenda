"""Tests for the #0018 tessitura planning ceiling (v1_4 M3, OD-4)."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain import Instrument, Scoring
from episode.episode_planner import _compute_register
from exordium.exordium_octave import shared_body_frame
from exordium.exordium_writer import (
    _Event,
    _find_safe_octave,
)
from planner.arc_planner import plan_arc, register_target
from tests.formed_scoring import formed
from theory.harmony import degrees_to_midi_or_none, degrees_to_midi_with_octave

# The fixtures below price register and MIDI, not the compass or the register order (#0408's own
# fixtures live in exordium_register_order_test): the whole MIDI range as the compass, and no voice
# sharing the line's body, so neither screen takes part.
_MIDI_COMPASS: tuple[int, int] = (0, 127)


def _inst(
    name: str, lo: int, hi: int, tessitura: int | None,
    floor: int | None = None,
) -> Instrument:
    return Instrument(
        name=name, sounding_low=lo, sounding_high=hi,
        written_low=lo, written_high=hi, transposition=0,
        monophonic=True, tessitura_high=tessitura, tessitura_low=floor,
        body=name, stem=name, gm_program=6,
    )


def _scoring(
    tessitura: int | None, floor: int | None = None,
) -> Scoring:
    """Two single-line players, each its own body -- so the scoring carries `duo_2`, whose two bodies partition
    the parts as the instruments do (the episode register reads the formation's order, the parts core's K10)."""
    return formed(Scoring(
        assignments={
            0: _inst(name="rh", lo=53, hi=89, tessitura=tessitura),
            1: _inst(name="lh", lo=29, hi=65, tessitura=None, floor=floor),
        },
        preferences={0: "high", 1: "low"},
    ), formation="duo_2")


class CheckInstrumentTessitura:
    def check_planning_high_defaults_to_sounding(self) -> None:
        assert _inst(name="x", lo=29, hi=65, tessitura=None).planning_high() == 65

    def check_planning_high_uses_tessitura(self) -> None:
        assert _inst(name="x", lo=53, hi=89, tessitura=84).planning_high() == 84

    def check_tessitura_outside_range_rejected(self) -> None:
        with pytest.raises(AssertionError, match="tessitura_high"):
            _inst(name="x", lo=53, hi=89, tessitura=92)


class CheckPlanningFloor:
    def check_planning_low_defaults_and_uses_floor(self) -> None:
        assert _inst(name="x", lo=29, hi=65, tessitura=None).planning_low() == 29
        assert _inst(
            name="x", lo=29, hi=65, tessitura=None, floor=41,
        ).planning_low() == 41

    def check_floor_outside_range_rejected(self) -> None:
        with pytest.raises(AssertionError, match="tessitura_low"):
            _inst(name="x", lo=29, hi=65, tessitura=None, floor=28)

    def check_register_floor_never_breached(self) -> None:
        scoring: Scoring = _scoring(tessitura=84, floor=41)
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=scoring)
        for bar in range(1, 33):
            lo, _hi = register_target(
                arc=arc, voice=1, bar=bar, scoring=scoring, total_bars=32,
            )
            assert lo >= 41, f"bar {bar} register floor {lo} < tessitura"
            register = _compute_register(
                arc=arc, scoring=scoring, total_bars=32,
                voice_count=2, bar=bar,
            )
            assert register[1][0] >= 41, (
                f"bar {bar} episode register {register[1]} below floor"
            )


class CheckArcRespectsTessitura:
    def check_apex_budgets_against_tessitura(self) -> None:
        with_t = plan_arc(total_bars=32, curve_name="arch", scoring=_scoring(tessitura=84))
        without_t = plan_arc(total_bars=32, curve_name="arch", scoring=_scoring(tessitura=None))
        assert with_t.register_apex[0] == 53 + round(0.8 * (84 - 53))
        assert with_t.register_apex[0] < without_t.register_apex[0]

    def check_register_target_never_exceeds_tessitura(self) -> None:
        scoring: Scoring = _scoring(tessitura=84)
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=scoring)
        for bar in range(1, 33):
            _lo, hi = register_target(
                arc=arc, voice=0, bar=bar, scoring=scoring, total_bars=32,
            )
            assert hi <= 84, f"bar {bar} register ceiling {hi} > tessitura"

    def check_episode_register_never_exceeds_tessitura(self) -> None:
        scoring: Scoring = _scoring(tessitura=84)
        arc = plan_arc(total_bars=32, curve_name="arch", scoring=scoring)
        for bar in range(1, 33):
            register = _compute_register(
                arc=arc, scoring=scoring, total_bars=32,
                voice_count=2, bar=bar,
            )
            assert register[0][1] <= 84, (
                f"bar {bar} episode register {register[0]} > tessitura"
            )


class CheckExordiumPickerPrefersTessitura:
    def check_breach_no_longer_beats_collision(self) -> None:
        # A two-octave line: every octave either collides (events one
        # semitone off the line at the two low octaves) or breaches
        # the ceiling by ~12. The old 50/st linear excess made the
        # breach the cheapest dodge (#0008 class 1, the G6 squeak);
        # the superlinear pricing must keep the line off the top keys.
        degrees: list[int] = [1, 1]
        pls: list[int] = [0, 14]
        durations: list[Fraction] = [Fraction(1, 4), Fraction(1, 4)]
        base4: int = degrees_to_midi_with_octave(
            degrees=[1], pitch_levels=[0], home_key="C",
            opening_degree=1, opening_octave=4,
        )[0]
        events: list[_Event] = [
            _Event(onset=Fraction(0), duration=Fraction(1, 2),
                   pitch=base4 + 1, channel=1, velocity=80),
            _Event(onset=Fraction(0), duration=Fraction(1, 2),
                   pitch=base4 - 13, channel=1, velocity=80),
        ]
        chosen: int | str = _find_safe_octave(
            degrees=degrees, pitch_levels=pls, durations=durations,
            other_events=events, home_key="C", default_octave=4,
            compass=_MIDI_COMPASS, events_above=[], events_below=[],
            floor=shared_body_frame()[0], ceiling=shared_body_frame()[1],
        )
        assert isinstance(chosen, int), chosen
        midi: list[int] = degrees_to_midi_with_octave(
            degrees=degrees, pitch_levels=pls, home_key="C",
            opening_degree=1, opening_octave=chosen,
        )
        assert max(midi) <= shared_body_frame()[1] + 3, (
            f"picker still camps above the tessitura: octave {chosen}, "
            f"max midi {max(midi)}"
        )


def check_degrees_to_midi_or_none_screens_out_of_range() -> None:
    """The screening converter matches the strict one when the line seats, and
    returns None (never asserts) when an octave drives a note out of MIDI
    [0, 127] -- the octave-fit probes rely on this to skip non-viable octaves."""
    degrees: list[int] = [1, 2, 3]
    pitch_levels: list[int] = [0, 1, 2]
    strict: list[int] = degrees_to_midi_with_octave(
        degrees=degrees, pitch_levels=pitch_levels, home_key="C",
        opening_degree=1, opening_octave=4,
    )
    assert degrees_to_midi_or_none(
        degrees=degrees, pitch_levels=pitch_levels, home_key="C",
        opening_degree=1, opening_octave=4,
    ) == strict
    # An absurdly low opening octave underflows MIDI -> None (the strict variant
    # would assert here; the probe screens it out instead).
    assert degrees_to_midi_or_none(
        degrees=degrees, pitch_levels=pitch_levels, home_key="C",
        opening_degree=1, opening_octave=-2,
    ) is None


def check_octave_dodge_skips_a_candidate_whose_line_leaves_midi() -> None:
    """#0395: the dodge prices EVERY octave of its sweep (it exits early only on a
    penalty of exactly 0.0), so a far candidate whose line leaves MIDI [0, 127] used to
    reach the STRICT converter and abort the whole compose -- duetto G/1005, the
    counter-subject transported against the answer, probed at octave 7. A non-viable
    octave is now screened out (L003), so the search returns a seat that can sound.

    Falsifiable: this very fixture raises AssertionError on the old code, from
    degrees_to_midi_with_octave inside the pricing."""
    degrees: list[int] = [1, 1]
    # A six-octave span, so octaves 5 and up drive the top note past MIDI 127. The
    # pitch level is a MULTIPLE OF 7 so it still reads degree 1: the degree/pitch-level
    # agreement is a real invariant and is asserted in BOTH converters -- only the MIDI
    # range screens -- so an inconsistent fixture would never reach the screen at all.
    pls: list[int] = [0, 42]
    durations: list[Fraction] = [Fraction(1, 4), Fraction(1, 4)]
    base4: int = degrees_to_midi_with_octave(
        degrees=[1], pitch_levels=[0], home_key="C",
        opening_degree=1, opening_octave=4,
    )[0]
    # A collision at the default seat, so the sweep cannot stop at a zero penalty and
    # must walk out to the far octaves -- the path that used to crash.
    events: list[_Event] = [
        _Event(onset=Fraction(0), duration=Fraction(1, 2),
               pitch=base4 + 1, channel=1, velocity=80),
    ]
    chosen: int | str = _find_safe_octave(
        degrees=degrees, pitch_levels=pls, durations=durations,
        other_events=events, home_key="C", default_octave=4,
        compass=_MIDI_COMPASS, events_above=[], events_below=[],
        floor=shared_body_frame()[0], ceiling=shared_body_frame()[1],
    )
    assert isinstance(chosen, int), chosen
    assert degrees_to_midi_or_none(
        degrees=degrees, pitch_levels=pls, home_key="C",
        opening_degree=1, opening_octave=chosen,
    ) is not None, f"the dodge seated octave {chosen}, whose line leaves valid MIDI"


def check_octave_dodge_refuses_when_no_octave_seats_the_line() -> None:
    """The other half of the must-reject: when EVERY octave drives the line out of MIDI
    there is no seat to return. Screening must not become a fallback that hands back an
    unplayable octave -- the search returns the refusal, naming the seat (L003/L021)."""
    refusal: int | str = _find_safe_octave(
        # 203 = 29 * 7, so the second note still reads degree 1 (the invariant the
        # converters assert) while leaving MIDI at every octave of the sweep.
        degrees=[1, 1], pitch_levels=[0, 203],
        durations=[Fraction(1, 4), Fraction(1, 4)],
        other_events=[], home_key="C", default_octave=4,
        compass=_MIDI_COMPASS, events_above=[], events_below=[],
        floor=shared_body_frame()[0], ceiling=shared_body_frame()[1],
    )
    assert isinstance(refusal, str) and "no opening octave" in refusal, refusal


def check_register_apex_is_per_voice_over_three_instruments() -> None:
    """plan_arc gives EACH voice an apex at the 80th percentile of its OWN
    instrument band; a stepped 3-instrument scoring seats three DISTINCT,
    strictly-descending apices, so the middle voice is neither the top nor the
    bottom apex. (The former binary upper/lower gave voices 1 and 2 the same
    apex -- the register-overlap crash this test rejects.)"""
    scoring: Scoring = Scoring(
        assignments={
            0: _inst(name="flute", lo=60, hi=91, tessitura=None),
            1: _inst(name="mid", lo=53, hi=76, tessitura=None),
            2: _inst(name="bassoon", lo=34, hi=69, tessitura=None),
        },
        preferences={0: "high", 1: "mid", 2: "low"},
    )
    arc = plan_arc(total_bars=16, curve_name="arch", scoring=scoring)
    assert set(arc.register_apex) == {0, 1, 2}
    assert arc.register_apex[0] == 60 + round(0.8 * (91 - 60))
    assert arc.register_apex[1] == 53 + round(0.8 * (76 - 53))
    assert arc.register_apex[2] == 34 + round(0.8 * (69 - 34))
    assert arc.register_apex[0] > arc.register_apex[1] > arc.register_apex[2]
