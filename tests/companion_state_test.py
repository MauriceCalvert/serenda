"""realizer.companion_state: the N-voice companion state's one rule (prelude_voices.md S10 S1.5a, build plan D1-D4, D9).

Pinned on hand-built two-bar spun spans (dto_builders; no compose) seated, laned and root-pinned as the planner stamps
them, every expected value by hand:

- SEEDED in the same key: the principal's close from the adjacent span, of class principal, inside the first window's
  lane, seeds at its own position;
- a KEY SEAM re-expresses the close exactly: F4 (MIDI 65) closing an A#-major span seeds an F-major span at F4's
  F-major position (28), not its A#-major one (25);
- declined (NONE): a swap between two real specs (the principal's close had class runner), a T span, a gap (the close
  not from the bar before), a pedal predecessor (the EMPTY state) and a span with no spun cell;
- declined and traced: NOT_DEGREE (MIDI 63 into F major -- D#, no degree of it; never snapped, L025) and OUT_OF_LANE
  (a close one semitone past the lane's top, which seeds at the top itself);
- through `realize_span` with two real consecutive specs: the span's state closes each sounding voice at its last
  bar with its last natural pitch, a same-class seam seeds the next span (which renders seeded), a swap does not.

Must-reject (E007): `companion_after` on a runner-alone render closing its principal; a state holding one voice twice
or out of order; a seed carrying a position unless SEEDED (and SEEDED without one); a seeded start with no lane for
its first window. The seed threads the TEXTURE's principal, never the rank roles' walk (L021, K3b): a texture seating
its principal off the rank roles threads that principal.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_CLASS_RUNNER
from common.domain import FigurationSpec, GestureCell
from common.domain_lane import WindowLane
from common.domain_span_texture import seated_texture
from common.peer_grammar import PeerBarGrammar
from common.domain import Scoring
from common.testing.dto_builders import a_figuration_spec, a_grid, a_seat_targets, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from common.voice_layout import from_scoring
from planner.root_pin import stamp_root_pins
from realizer.companion_state import (EMPTY_COMPANION_STATE, NO_SEED, NOT_DEGREE, OUT_OF_LANE, SEEDED,
                                      CompanionClose, CompanionSeed, CompanionState, companion_after,
                                      companion_label, companion_seed)
from realizer.realize_plan import build_resolved_plan
from realizer.realize_span import realize_span
from realizer.seam_carry import empty_carry
from realizer.spun_request import SpunSpanRender
from register.skeleton import key_midi_pos, key_pos_midi
from register.span_frame import seat_target, span_roles

_BAR: Fraction = Fraction(1)
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
_RATES_44: tuple[float, ...] = (
    0.87, 0.13, 0.43, 0.19, 0.71, 0.13, 0.47, 0.16,
    0.75, 0.13, 0.42, 0.17, 0.71, 0.14, 0.45, 0.17)
_PEER = PeerBarGrammar(patterns=((0, 4, 8, 12), (0, 4, 8, 12)), rates=_RATES_44)
# Four tonic bars of C major, one chord window each.
_GRID = a_grid(slots=tuple(a_slot(start=Fraction(bar), end=Fraction(bar + 1)) for bar in range(4)))
# The two-part keyboard (the default binding): part 0 the soprano (RH 53-89), part 1 the bass (LH 29-65). A lane as
# wide as both hands' compass, so it bounds no close but the ones a fixture narrows it for; led by part 0 the walk's
# seat is C3 (48) under a C5 figure, led by part 1 C5 (72) over C3.
_SCORING: Scoring = a_keyboard_scoring()
_WIDE_LO, _WIDE_HI = 29, 89
_SEATS: dict[int, tuple[int, int]] = {0: (72, 48), 1: (48, 72)}   # lead part -> (figure root, walk lane)


def _span(*, start: int, lead_part: int = 0, key: str = "C", lane: tuple[int, int] | None = None,
          tacet: bool = False, laned: bool = True) -> FigurationSpec:
    """A two-bar spun dialogue span at bars *start*..*start*+1 in *key*, root-pinned as the planner stamps it, its walk
    laned on both bars (the seat at *lane* = (lo, hi), the wide window by default; none where not *laned*), seated as
    `plan_texture` stamps it: runner and principal by rank roles, the principal T on a *tacet* solo."""
    fig_root, walk_seat = _SEATS[lead_part]
    variant = a_variant(register_targets=(fig_root,) * 4)
    spec = replace(a_figuration_spec(start_bar=start, bars=2, from_key=key, lead_part=lead_part, gait_variant=variant),
                   figure_family="spun_dialogue", spun_cell=_CELL, peer_grammar=_PEER)
    roles = span_roles(spec=spec, layout=from_scoring(scoring=_SCORING))
    lo, hi = lane if lane is not None else (_WIDE_LO, _WIDE_HI)
    lanes = {roles.walk_voice: {(bar, 0): WindowLane(target=walk_seat, lo=lo, hi=hi, derived=False)
                                for bar in (start, start + 1)}} if laned else {}
    (pinned,) = stamp_root_pins(figurations=[replace(spec, gait_variant=replace(variant, lanes=lanes))],
                                scoring=_SCORING)
    return a_textured(spec=pinned, scoring=_SCORING, tacet=tacet)


def _closed(*, bar: int = 2, walk_midi: int = 48, key: str = "C") -> CompanionState:
    """The state a soprano-led span ending at *bar* hands on: its runner v0 closing on E5, its principal v1 on
    *walk_midi*."""
    return companion_after(spec=_span(start=bar - 1, key=key),
                           render=SpunSpanRender(notes=[], closes={0: 76, 1: walk_midi}))


def _seed(*, state: CompanionState, spec: FigurationSpec) -> CompanionSeed:
    return companion_seed(state=state, spec=spec, scoring=_SCORING)


# ---- the seed -------------------------------------------------------------------------------------------------

def check_a_same_class_close_from_the_bar_before_seeds_at_its_own_position() -> None:
    state = _closed()
    assert state.closes == (CompanionClose(voice=0, klass=SEAT_CLASS_RUNNER, bar=2, midi=76),
                            CompanionClose(voice=1, klass=SEAT_CLASS_PRINCIPAL, bar=2, midi=48))
    assert _seed(state=state, spec=_span(start=3)) == CompanionSeed(decision=SEEDED, pos=21), "C3 is position 21 in C"


def check_a_key_seam_re_expresses_the_close_exactly_in_the_new_key() -> None:
    """A#/Bb F4 into F major F4: position 28 in F (F4 = F major's tonic, octave 4), not A#'s 25 (its fifth, octave
    3) -- the natural pitch is carried, never the old key's position."""
    seed = _seed(state=_closed(walk_midi=65, key="A#"), spec=_span(start=3, key="F"))
    assert seed == CompanionSeed(decision=SEEDED, pos=28)
    assert key_pos_midi(key="F")(28) == 65 and key_midi_pos(key="A#")(65) == 25


@pytest.mark.parametrize("case", ["swap", "tacet", "gap", "pedal_predecessor", "no_spun_cell"])
def check_a_start_with_no_threadable_close_is_not_seeded(case: str) -> None:
    """NONE: the principal's close had class runner (a carrier swap between two real specs: soprano-led, then
    bass-led), the span's principal is T, the close is not from the bar before, the span before was a pedal (no
    close), and the span has no spun cell."""
    state, spec = {
        "swap": (_closed(), _span(start=3, lead_part=1)),
        "tacet": (_closed(), _span(start=3, tacet=True)),
        "gap": (_closed(), _span(start=4)),
        "pedal_predecessor": (EMPTY_COMPANION_STATE, _span(start=3)),
        "no_spun_cell": (_closed(), replace(_span(start=3), spun_cell=None)),
    }[case]
    assert _seed(state=state, spec=spec) == NO_SEED


def check_a_close_that_is_no_degree_of_the_new_key_is_declined() -> None:
    """MIDI 63 (D#, sharp-internal) is no degree of F major: declined, never snapped to D or E (L025)."""
    assert _seed(state=_closed(walk_midi=63, key="A#"), spec=_span(start=3, key="F")) == CompanionSeed(
        decision=NOT_DEGREE, pos=None)


def check_a_close_outside_the_first_lane_is_declined_and_one_at_its_edge_seeds() -> None:
    """Lane [41, 52] (F2-E3): a close at F3 (53) lies one semitone past its top and is declined; one at E3 (52),
    the top itself, seeds (the accept half)."""
    spec = _span(start=3, lane=(41, 52))
    assert _seed(state=_closed(walk_midi=53), spec=spec) == CompanionSeed(decision=OUT_OF_LANE, pos=None)
    assert _seed(state=_closed(walk_midi=52), spec=spec) == CompanionSeed(decision=SEEDED, pos=23)


def check_the_label_states_every_decision_but_none() -> None:
    assert companion_label(seed=NO_SEED, voice=1) == ""
    assert companion_label(seed=CompanionSeed(decision=SEEDED, pos=21), voice=1) == "v1 seeded"
    assert companion_label(seed=CompanionSeed(decision=OUT_OF_LANE, pos=None), voice=0) == "v0 unseeded (out_of_lane)"
    assert companion_label(seed=CompanionSeed(decision=NOT_DEGREE, pos=None), voice=1) == "v1 unseeded (not_degree)"


# ---- through realize_span ----------------------------------------------------------------------------------------

def check_through_realize_span_a_same_class_seam_seeds_and_a_swap_does_not() -> None:
    """Two real consecutive specs rendered by the VM: the first span's state closes each sounding voice at its last
    bar on its last natural pitch (C major: the spelled pitch is the natural one); that close seeds the soprano-led
    span after it, which renders seeded, and seeds nothing in a bass-led one (the swap)."""
    first, same, swap = _span(start=1), _span(start=3), _span(start=3, lead_part=1)
    resolved = build_resolved_plan(figurations=(first, same), recipes={}, base_subdivision=16)
    render = dict(resolved=resolved, scoring=_SCORING, bar_length=_BAR, metre=(4, 4), harmonic_grid=_GRID,
                  carry=empty_carry(voice_count=2))
    notes, state = realize_span(spec=first, seed=NO_SEED, **render)
    last = {voice: max((n for n in notes if n.voice == voice), key=lambda n: n.onset).pitch for voice in (0, 1)}
    assert state.closes == (CompanionClose(voice=0, klass=SEAT_CLASS_RUNNER, bar=2, midi=last[0]),
                            CompanionClose(voice=1, klass=SEAT_CLASS_PRINCIPAL, bar=2, midi=last[1]))
    seed = _seed(state=state, spec=same)
    assert seed == CompanionSeed(decision=SEEDED, pos=key_midi_pos(key="C")(last[1]))
    seeded, after = realize_span(spec=same, seed=seed, **render)
    assert seeded and [c.bar for c in after.closes] == [4, 4]
    assert _seed(state=state, spec=swap) == NO_SEED


# ---- must-reject -------------------------------------------------------------------------------------------------

def check_a_runner_alone_render_closing_its_principal_is_refused() -> None:
    solo = _span(start=1, tacet=True)
    assert companion_after(spec=solo, render=SpunSpanRender(notes=[], closes={0: 76})) == EMPTY_COMPANION_STATE
    with pytest.raises(AssertionError, match="closes its T principal v1"):
        companion_after(spec=solo, render=SpunSpanRender(notes=[], closes={0: 76, 1: 48}))


def check_a_state_holding_a_voice_twice_or_out_of_order_is_refused() -> None:
    close = CompanionClose(voice=1, klass=SEAT_CLASS_PRINCIPAL, bar=2, midi=48)
    for closes in ((close, close), (close, replace(close, voice=0))):
        with pytest.raises(AssertionError, match="at most one close per voice, in voice order"):
            CompanionState(closes=closes)


@pytest.mark.parametrize("decision, pos", [(SEEDED, None), ("none", 21), (OUT_OF_LANE, 21), ("sown", None)])
def check_a_seed_carrying_a_position_unless_seeded_is_refused(decision: str, pos: int | None) -> None:
    with pytest.raises(AssertionError):
        CompanionSeed(decision=decision, pos=pos)


def check_the_seed_threads_the_textures_principal_not_the_rank_roles_walk() -> None:
    """L021, K3b (the harvested S2.14): the seed threads the voice the planned TEXTURE seats principal, read off it
    (`span_frame.texture_roles`), never the rank roles' walk. A span led by part 0 -- whose rank roles would walk
    v1 -- carrying a texture that seats v0 principal (runner v1) threads v0's principal close, laned on v0.
    Falsifiable against a seed that still read the rank roles: v1's close is a runner's, so it would not seed."""
    state = CompanionState(closes=(CompanionClose(voice=0, klass=SEAT_CLASS_PRINCIPAL, bar=2, midi=72),
                                   CompanionClose(voice=1, klass=SEAT_CLASS_RUNNER, bar=2, midi=48)))
    spec = _span(start=3, laned=False)
    lanes = {0: {(bar, 0): WindowLane(target=72, lo=_WIDE_LO, hi=_WIDE_HI, derived=False) for bar in (3, 4)}}
    seats = a_seat_targets()
    flipped = replace(spec, gait_variant=replace(spec.gait_variant, lanes=lanes), texture=seated_texture(
        runner=1, principal=0, family="spun_dialogue", cause="spin", principal_tacet=False,
        runner_target=seat_target(seats=seats, part=1, runner=1), principal_target=seat_target(seats=seats, part=0,
                                                                                               runner=1)))
    assert _seed(state=state, spec=flipped) == CompanionSeed(decision=SEEDED, pos=key_midi_pos(key="C")(72))


def check_a_seeded_start_with_no_first_lane_is_refused() -> None:
    with pytest.raises(AssertionError, match="carries no lane for v1 at its first chord window"):
        _seed(state=_closed(), spec=_span(start=3, laned=False))
