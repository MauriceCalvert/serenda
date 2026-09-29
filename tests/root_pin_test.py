"""The canonical root-statement fix (docs/Tier3_Design/root_pin.md): the per-slot ``RootPin``,
the per-span ``RootPinRule``, and the planner that emits them.

``plan_root_pins`` (the every-slot policy) stays additive -- computed and validated, never
consumed -- so its checks are on the COMMITMENT (which voice, which onset, which pitch class).
``stamp_root_pins`` is the WIRED half (#0381, operator ruling 2026-09-21): it carries each spun
family's own onset rule as planner data, which is what retired the four inline ``state_root``
spellings in the executor. Per CLAUDE.md every check ships beside a fixture the planner or the
type MUST reject: a malformed pin, a root the chord does not contain, an empty grid, an unknown
window rule.
"""
from fractions import Fraction

import pytest

from dataclasses import replace

from common.constants import (
    ROOT_PIN_WINDOW_BAR_START,
    ROOT_PIN_WINDOW_EVERY,
    ROOT_PIN_WINDOW_NONE,
)
from common.domain import GestureCell, RootPin, RootPinRule
from common.domain_harmony import HarmonicGrid
from common.domain_lane import WindowLane
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from planner.root_pin import _FAMILY_WINDOW_RULE, plan_root_pins, stamp_root_pins
from realizer.seam_carry import empty_carry
from realizer.spun_gesture import _render_spun_gesture_span


def check_low_voice_carries_the_root() -> None:
    """The pin's voice is the register bass -- the lowest seat (index 1 of a two-voice
    keyboard scoring), the bare-octave-safe carrier."""
    pins = plan_root_pins(grid=a_grid(), scoring=a_scoring())
    assert len(pins) == 1
    assert pins[0].voice == 1


def check_pin_anchors_on_the_slot_onset_and_root() -> None:
    """Each pin carries its slot's own onset and root pitch class."""
    slot = a_slot(start=Fraction(3), end=Fraction(4), root_pc=0)
    (pin,) = plan_root_pins(grid=a_grid(slots=(slot,)), scoring=a_scoring())
    assert pin.onset == Fraction(3)
    assert pin.root_pc == 0


def check_one_pin_per_slot_each_its_own_root() -> None:
    """A multi-slot grid yields one pin per slot, each anchored on that slot's root and onset --
    a moving harmony is pinned chord by chord, not once for the bar."""
    tonic = a_slot(start=Fraction(0), end=Fraction(1), root_pc=0, chord_pcs=frozenset({0, 4, 7}))
    dominant = a_slot(
        start=Fraction(1), end=Fraction(2), function="D", numeral="V",
        root_pc=7, chord_pcs=frozenset({7, 11, 2}),
    )
    pins = plan_root_pins(grid=a_grid(slots=(tonic, dominant)), scoring=a_scoring())
    assert [(p.onset, p.root_pc) for p in pins] == [(Fraction(0), 0), (Fraction(1), 7)]


def check_root_absent_from_the_chord_is_rejected() -> None:
    """REJECT: a slot whose root_pc is not among its own chord_pcs is a malformed plan -- the pin
    cannot commit to a root the chord never sounds, so the planner throws rather than emit it."""
    rootless = a_slot(root_pc=2, chord_pcs=frozenset({0, 4, 7}))
    with pytest.raises(AssertionError, match="root must be a chord tone"):
        plan_root_pins(grid=a_grid(slots=(rootless,)), scoring=a_scoring())


def check_empty_grid_is_rejected() -> None:
    """REJECT: an empty grid is an upstream planner bug, not a piece with no harmony."""
    with pytest.raises(AssertionError, match="at least one slot"):
        plan_root_pins(grid=HarmonicGrid(slots=()), scoring=a_scoring())


def check_a_pitch_class_out_of_range_is_rejected() -> None:
    """REJECT: root_pc is a chromatic pitch class in [0, 12) -- a MIDI note (60) or a degree slips
    through only if the type does not guard it."""
    with pytest.raises(AssertionError, match="pitch class in"):
        RootPin(voice=1, onset=Fraction(0), root_pc=60)


def check_a_negative_voice_is_rejected() -> None:
    """REJECT: a pin names a seated voice index, never a sentinel."""
    with pytest.raises(AssertionError, match="seated voice index"):
        RootPin(voice=-1, onset=Fraction(0), root_pc=0)


# --- the per-span RULE: the per-family onset rule as planner data (#0381) ---------------------

def check_every_spun_family_is_stamped_with_its_own_window_rule() -> None:
    """The wire's whole point: each spun family's onset rule arrives as DATA on its span, so the
    executor reads one fact instead of re-deriving it in four places (L017). The held support, the
    suspension support and the leaping bass pin EVERY window; the moving peer pins only a window
    that starts its bar (the B3 refit (f)); the locked parallel shadow pins none."""
    spans = [replace(a_figuration_spec(), figure_family=family)
             for family in sorted(_FAMILY_WINDOW_RULE)]
    stamped = stamp_root_pins(figurations=spans, scoring=a_scoring())
    by_family = {s.figure_family: s.root_pin for s in stamped}
    assert all(rule is not None for rule in by_family.values()), by_family
    assert {f: r.windows for f, r in by_family.items()} == {
        "spun_dialogue":   ROOT_PIN_WINDOW_BAR_START,
        "spun_gesture":    ROOT_PIN_WINDOW_EVERY,
        "spun_leapbass":   ROOT_PIN_WINDOW_EVERY,
        "spun_parallel":   ROOT_PIN_WINDOW_NONE,
        "spun_suspension": ROOT_PIN_WINDOW_EVERY,
    }
    assert {r.voice for r in by_family.values()} == {1}, (
        "the rule pins the register bass -- index 1 of a two-voice keyboard scoring")


def check_a_non_spun_span_is_left_unstamped() -> None:
    """REJECT the over-reach: only a spun span takes a root-pin rule. A pedal/arpeggio span has no
    second-voice family that reads one, and stamping it would be a fact nothing owns."""
    (span,) = stamp_root_pins(
        figurations=[replace(a_figuration_spec(), figure_family="pedal")], scoring=a_scoring())
    assert span.root_pin is None
    (unfamilied,) = stamp_root_pins(figurations=[a_figuration_spec()], scoring=a_scoring())
    assert unfamilied.root_pin is None, "a span with no family named is not a spun span"


def check_the_stamp_changes_nothing_else_about_the_span() -> None:
    """The stamp is ADDITIVE: it sets one field and touches no other, which is why carrying the
    rule is note-identical. Falsifiable: rebuilding the span from scratch instead of `replace`
    would drop a drawn field (the cell, the relief schedule) and move notes."""
    before = replace(a_figuration_spec(bars=3, lead_part=1), figure_family="spun_gesture")
    (after,) = stamp_root_pins(figurations=[before], scoring=a_scoring())
    assert replace(after, root_pin=None) == before


def check_an_unknown_window_rule_is_rejected() -> None:
    """REJECT: the rule vocabulary is closed. A value outside ROOT_PIN_WINDOW_RULES would reach
    the span renderer's resolve, which cannot answer it -- so the type refuses it at construction."""
    with pytest.raises(AssertionError, match="windows must be one of"):
        RootPinRule(voice=1, windows="downbeat")


def check_a_rule_naming_no_seated_voice_is_rejected() -> None:
    """REJECT: the rule names the voice that owes the root, never a sentinel."""
    with pytest.raises(AssertionError, match="seated voice index"):
        RootPinRule(voice=-1, windows=ROOT_PIN_WINDOW_EVERY)


def check_an_unstamped_spun_span_is_refused_at_render() -> None:
    """REJECT, and this is the guard that makes the wire safe: a spun span the planner did not
    stamp would silently owe NO root statement -- a degrade dressed as a default (L030). The span
    renderer refuses it by name instead, so adding a spun family without teaching
    `_FAMILY_WINDOW_RULE` fails on the first compose rather than quietly thinning the harmony.

    Falsifiable both ways: the same span renders once it is stamped. The span carries its walk voice's
    lane, as every spun span does since S1.1a, its figure register trajectory (flat at its runner's seat
    target: the seat refuses a span with none since K4), and its planned texture (the render reads its runner
    and walk off it, `span_frame.texture_roles`), so the only thing the stamp adds is the root-pin rule. The scoring
    carries its formation (the two-part keyboard), which a rendered spun span names its figure's part by."""
    scoring = a_keyboard_scoring()
    cell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
    bare = a_textured(spec=replace(a_figuration_spec(bars=1), figure_family="spun_gesture", spun_cell=cell),
                      scoring=scoring)
    walk = bare.texture.principal
    lanes = {walk: {(1, 0): WindowLane(target=48, lo=29, hi=65, derived=False)}}
    spec = replace(bare, gait_variant=replace(a_variant(register_targets=(bare.texture.runner_target,)), lanes=lanes))
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)),))
    with pytest.raises(AssertionError, match="carries no root-pin rule"):
        _render_spun_gesture_span(spec=spec, scoring=scoring, bar_length=Fraction(1), metre=(4, 4),
                                  harmonic_grid=grid, seed_pos=None, carry=empty_carry(voice_count=2))
    (stamped,) = stamp_root_pins(figurations=[spec], scoring=scoring)
    assert _render_spun_gesture_span(spec=stamped, scoring=scoring, bar_length=Fraction(1), metre=(4, 4),
                                     harmonic_grid=grid, seed_pos=None, carry=empty_carry(voice_count=2)).notes, (
        "the stamped span must render -- the refusal is about the missing stamp, nothing else")
