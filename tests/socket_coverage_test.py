"""Coverage for the socket components the follower tests left unexercised (line_engine_socket.md S8).

The audit confirmed walk/tacet/drone, `companion_of` dispatch, `bar_windows`, the follower's `sparse`
branch, and the `dialogue_notes` render path were built + live-dispatchable but untested. CLAUDE.md
("write tests for what you build") + S8 ("each engine on the socket ships the E004 quartet") apply
whether or not a production path consumes them yet. These are hand-built isolation fixtures (ms, no
pipeline).
"""
from fractions import Fraction

import pytest

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import HarmonicGrid, HarmonicSlot, Instrument, Note, Scoring
from realizer.realize_carrier import CarrierToken, fresh_token
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_table import companion_of, drone, tacet
from realizer.realize_dialogue import dialogue_notes
from realizer.realize_follower import echo_follower
from realizer.realize_roles import LineRoles
from realizer.realize_walk import walk_companion
from register.chord_window import bar_windows

from tests.socket_fixtures import dialogue_stretch, simple_runner

_HALF = Fraction(1, 2)
_C = HarmonicSlot(
    start=Fraction(0), end=_HALF, local_key="C", function="T", numeral="I", root_pc=0,
    chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
)


def _roles(*, voice: int, is_upper: bool, partner: int) -> LineRoles:
    return LineRoles(voice=voice, is_upper=is_upper, partner_voices=(partner,), tradeable=True, yields_on_parallel=True)


def _ctx(*, roles: LineRoles, placed: dict, carry: CarrierToken, intensity: str, slot: HarmonicSlot = _C) -> CompanionCtx:
    return CompanionCtx(
        slot=slot, win_start=Fraction(0), win_end=_HALF, roles=roles, placed=placed, carry=carry,
        intensity=intensity,
    )


def _hpsd2() -> Scoring:
    def inst(name):
        return Instrument(name=name, sounding_low=29, sounding_high=89, written_low=29, written_high=89,
                          transposition=0, monophonic=False, body="harpsichord", stem="harpsichord",
                          gm_program=6)
    return Scoring(assignments={0: inst("rh"), 1: inst("lh")}, preferences={0: "high", 1: "low"})


# ---- companion_of dispatch --------------------------------------------------------------

def check_companion_of_binds_all_four_holders() -> None:
    assert companion_of("follower") is echo_follower
    assert companion_of("walk") is walk_companion
    assert companion_of("drone") is drone
    assert companion_of("tacet") is tacet


def check_companion_of_rejects_an_unbound_name() -> None:
    with pytest.raises(AssertionError, match="no holder"):
        companion_of("nonesuch")


# ---- tacet + drone ----------------------------------------------------------------------

def check_tacet_is_silent() -> None:
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: ()}, carry=fresh_token(), intensity="tacet")
    assert tacet(ctx) == []


def check_drone_holds_the_pinned_low_seat() -> None:
    carry = CarrierToken(prev_foll=None, prev_lead=None, lead_seat=None, low_seat=43, seam_lead=None, seam_foll=None)
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: ()}, carry=carry, intensity="drone")
    notes = drone(ctx)
    assert notes and all(m == 43 for _o, _d, m, _g in notes), "the drone re-strikes the pinned low seat (G2=43)"


def check_drone_without_a_pinned_seat_is_rejected() -> None:
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: ()}, carry=fresh_token(), intensity="drone")
    with pytest.raises(AssertionError, match="low_seat"):
        drone(ctx)


# ---- walk companion (positive + negative) -----------------------------------------------

def check_walk_seats_a_clean_own_side_chord_tone() -> None:
    # A low walk under a high lead: it must land a C-triad tone BELOW the lead, voice-led from low_seat.
    lead = ((Fraction(0), _HALF, 72, 1),)      # C5 lead
    carry = CarrierToken(prev_foll=None, prev_lead=None, lead_seat=None, low_seat=48, seam_lead=None, seam_foll=None)
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: lead}, carry=carry, intensity="moving")
    notes = walk_companion(ctx)
    assert len(notes) == 1
    _o, _d, m, _g = notes[0]
    assert m % 12 in _C.chord_pcs and m < 72, f"walk seated {m}, not a C-triad tone below the lead"


def check_walk_rejects_an_over_constrained_register() -> None:
    # A C-unison chord; the lead FELL an octave (C4->C3) below the walk's seat, so the walk's own seat
    # (C4) is no longer on its own side and every reachable C below the lead forms a parallel octave as
    # it descends -- the widen-or-throw filter must throw, never emit a parallel (mirror of the follower).
    unison = HarmonicSlot(start=Fraction(0), end=_HALF, local_key="C", function="T", numeral="I", root_pc=0,
                          chord_pcs=frozenset({0}), raised_natural_pcs=frozenset(), is_dominant_prep=False)
    lead = ((Fraction(0), _HALF, 48, 1),)       # C3 lead, having fallen an octave from C4
    carry = CarrierToken(prev_foll=60, prev_lead=60, lead_seat=60, low_seat=60, seam_lead=60, seam_foll=60)
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: lead}, carry=carry, intensity="moving", slot=unison)
    with pytest.raises(AssertionError, match="ParallelUnavoidable"):
        walk_companion(ctx)


# ---- follower `sparse` branch -----------------------------------------------------------

def check_sparse_follower_emits_a_voice_led_dyad() -> None:
    # The lead MOVES within the window (E5 then G5); a sparse follower answers with a 2-note dyad, each
    # note independently voice-led and clean, on its own side (below, since it is the low voice here).
    lead = ((Fraction(0), Fraction(1, 4), 76, 3), (Fraction(1, 4), Fraction(1, 4), 79, 5))
    carry = CarrierToken(prev_foll=60, prev_lead=72, lead_seat=72, low_seat=60, seam_lead=72, seam_foll=60)
    ctx = _ctx(roles=_roles(voice=1, is_upper=False, partner=0), placed={0: lead}, carry=carry, intensity="sparse")
    notes = echo_follower(ctx)
    assert len(notes) == 2, f"a sparse follower is a 2-note dyad; got {len(notes)}"
    assert all(m % 12 in _C.chord_pcs and m < 76 for _o, _d, m, _g in notes), "both notes clean chord tones below the lead"
    faults = find_pair_parallels(
        [Note(pitch=m, onset=o, duration=d, voice=0, degree=g) for o, d, m, g in lead],
        [Note(pitch=m, onset=o, duration=d, voice=1, degree=g) for o, d, m, g in notes], 0, 1,
    )
    assert faults == [], f"the voice-led dyad must be parallel-free; got {faults}"


# ---- bar_windows (multi-slot bar + length-1 degenerate) ---------------------------------

def check_bar_windows_splits_a_bar_the_harmony_changes_midway() -> None:
    grid = HarmonicGrid(slots=(
        HarmonicSlot(start=Fraction(0), end=_HALF, local_key="C", function="T", numeral="I", root_pc=0,
                     chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=_HALF, end=Fraction(1), local_key="C", function="D", numeral="V", root_pc=7,
                     chord_pcs=frozenset({7, 11, 2}), raised_natural_pcs=frozenset(), is_dominant_prep=False),
    ))
    windows = bar_windows(bar=1, bar_length=Fraction(1), grid=grid)
    assert len(windows) == 2
    assert windows[0].win_start == Fraction(0) and windows[0].win_end == _HALF
    assert windows[1].win_start == _HALF and windows[1].win_end == Fraction(1)


def check_bar_windows_length_one_is_the_degenerate_whole_bar() -> None:
    grid = HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=Fraction(2), local_key="C", function="T", numeral="I", root_pc=0,
        chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False),))
    windows = bar_windows(bar=2, bar_length=Fraction(1), grid=grid)
    assert len(windows) == 1 and windows[0].win_start == Fraction(1) and windows[0].win_end == Fraction(2)


# ---- dialogue_notes render path (parity with render_surface) ----------------------------

def check_dialogue_notes_emits_spelled_in_range_notes() -> None:
    grid = HarmonicGrid(slots=tuple(
        dw.window.slot for dw in dialogue_stretch()
    ))
    notes, _token = dialogue_notes(
        windows=dialogue_stretch(), lead_of=simple_runner, scoring=_hpsd2(), harmonic_grid=grid,
    )
    assert notes and {n.voice for n in notes} == {0, 1}, "the dialogue emits two spelled voices"
    assert all(29 <= n.pitch <= 89 for n in notes), "every emitted note is born in the harpsichord compass"
    high = [n for n in notes if n.voice == 0]
    low = [n for n in notes if n.voice == 1]
    assert find_pair_parallels(high, low, 0, 1) == [], "the spelled dialogue carries no parallel perfect"
