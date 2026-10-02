"""planner.texture_plan: each figuration span's PLANNED TEXTURE (prelude_voices.md S4.3-S4.6, S10 S1.0 C5).

On a hand-built plan fragment (specs led by formation PARTS, an owner schedule of the same parts, a two-voice
scoring carrying its formation; K2, K3) every expected texture is
written by hand: the runner the span's lead (owner) part, the principal the formation's principal beside it
(`Formation.principal_of`, K3b) and the side between them the formation's (`Formation.partner_side`, stamped as
`SpanTexture.runner_above`; the parts core's K5 -- a keyboard whose body order is reversed shows it is not the part
order), the principal's role, material and strike rule by its family, the family COPIED from the span's
`figure_family`, the cause the owner turn at the span's START, each seat's target its part's seat target (the
shipped seat-target file's values, the principal lifted exactly where it sits above its runner; nvoice_parts.md
S3.3, K4, K5). The stamped spans are then stated per owner turn (`turn_line`, whose own unit fixtures are texture_trace_test's), every line pinned by
hand. Each refusal has a fixture it must
REJECT, matched on its message (E007) -- among them spans that do not cover the owned bars exactly once, and a
scoring carrying no formation.

On REAL plans of every spun-path Form (chosen by `requires_texture`, never by genre name -- M010), built by
compose's own plan prefix (`common.testing.spun_plans`) and stopped before the render: every figuration span
carries a texture that agrees with its family, its owner part, the formation's principal beside it and their
side, and the plan's owner schedule, and every owner
turn's line names exactly the principal materials of the spans it covers. The plans reach hand-written
coverage floors, and the checks are shown doctored plans they must reject.
"""
import dataclasses
import inspect
import re

import pytest

from common.constants_formation import SIDE_ABOVE, SIDE_BELOW
from common.constants_texture import PRINCIPAL_BY_FAMILY
from common.domain import FigurationSpec, FormalPlan, Scoring
from common.domain_formation import Formation
from common.domain_seat_targets import SeatTargets
from common.domain_span_texture import SeatRole, SpanTexture
from common.domain_owner_schedule import OwnerSchedule, of_bars
from common.formation_load import load_formation
from common.testing.dto_builders import a_figuration_spec, a_instrument, a_scoring
from common.testing.spun_plans import spun_path_forms, spun_plans
from common.seat_targets_load import load_seat_target_table
from planner.texture_plan import plan_texture, span_texture, turn_line
from planner.texture_preset_load import texture_seat_targets
from register.span_frame import seat_target
from realizer.realize_companion_draw import draw_companion
from realizer.realize_context import Locus

# The lead / owner PARTS on keyboard_2 (K3: a span's lead IS its bars' owner part).
_S: int = 0   # the first part, the soprano
_B: int = 1   # the foundation, the bass
_SWAP: str = "swap_turn"
_MIGRATION: str = "migration"
_PEDAL: str = "pedal"
_SPIN: str = "spin"
_DEVELOP: str = "develop"
_SOLO: str = "solo"
_DIALOGUE: str = "spun_dialogue"
_PEER_STRIKE: str = "runner_strong_onsets_and_drawn_slots"
_SUBDIVISION: int = 4
_REST: str = "rest"      # a D.solo span's T principal (S1.4 B1)
# The seat targets each seat carries (nvoice_parts.md S3.3, K4): the shipped file's (never restated here), resolved
# on the fragment's formation -- the first part's target, the foundation's, and the first part's lifted as the
# principal above a bass runner.
_TABLE = load_seat_target_table(name="ear_approved_2v")
_SEATS: SeatTargets = _TABLE.on(load_formation("keyboard_2"))
_UP: int = dict(_TABLE.targets)["first_in_order"]
_LO: int = dict(_TABLE.targets)["foundation"]
_LIFTED: int = _UP + _TABLE.principal_lift

# Each family's principal (role, material, strike rule), written by hand from prelude_voices.md S4.6.
_ROWS: dict[str, tuple[str, str, str]] = {
    "spun_dialogue":   ("C", "peer", "runner_strong_onsets_and_drawn_slots"),
    "spun_gesture":    ("H", "held", "strong_beats_and_window_start"),
    "spun_suspension": ("H", "suspension", "strong_beats_and_window_start"),
    "spun_parallel":   ("C", "shadow", "locked_to_runner"),
    "spun_leapbass":   ("C", "leap", "every_beat"),
    "pedal":           ("H", "pedal_holder", "holder_class_per_bar"),
    "spun_corun":      ("R", "corun", "planned_corun_pace"),
}
# The co-run seats only under the swell cause with its material (A3b, `planner.texture_corun`; span_texture_test's
# co-run checks), never on a plain spin span.
_PLAIN_ROWS = {family: row for family, row in _ROWS.items() if family != "spun_corun"}


def _scoring() -> Scoring:
    """The two-voice harpsichord fixture carrying its formation (keyboard_2), as a real scoring does: the texture
    planner seats the owner part as the runner and the formation's principal beside it (K3b, S4.5)."""
    return dataclasses.replace(a_scoring(), formation=load_formation("keyboard_2"))


def _span(*, start: int, bars: int, lead: int, family: str | None) -> FigurationSpec:
    return dataclasses.replace(
        a_figuration_spec(start_bar=start, bars=bars, lead_part=lead), figure_family=family)


def _fragment_owners() -> OwnerSchedule:
    """Bars 1-8: soprano swap 1-2; bass swap 3-4 running into a bass migration 5-6 (one owner, a cause
    change); a soprano pedal 7-8."""
    return of_bars(first_bar=1, owners=[_S, _S, _B, _B, _B, _B, _S, _S],
                   causes=[_SWAP, _SWAP, _SWAP, _SWAP, _MIGRATION, _MIGRATION, _PEDAL, _PEDAL])


def _fragment() -> list[FigurationSpec]:
    """Three spans tiling the fragment's b1-8: the bass span b3-6 crosses the swap/migration cause change."""
    return [_span(start=1, bars=2, lead=_S, family=_DIALOGUE),
            _span(start=3, bars=4, lead=_B, family=_DIALOGUE),
            _span(start=7, bars=2, lead=_S, family="pedal")]


def _seat(voice: int, role: str, klass: str, material: str, cause: str, target: int) -> SeatRole:
    return SeatRole(part=voice, role=role, klass=klass, material=material, cause=cause, target=target)


def _drawn(*, phrase_index: int, start: int, bars: int) -> tuple[str, ...]:
    """A C-major pedal span's holders, bar by bar, drawn at a Locus written out by hand (the render's)."""
    locus = Locus(phrase_index=phrase_index, segment=0, span_start_bar=start, base_subdivision=_SUBDIVISION,
                  is_minor=False)
    return tuple(draw_companion(locus=locus, ordinal=i) for i in range(bars))


# ---- the hand-built fragment ------------------------------------------------------------------

def check_a_soprano_led_dialogue_runs_v0_over_a_v1_peer() -> None:
    """Only `texture` changes on the span: the stamp is a replace, in span order."""
    specs = _fragment()
    stamped = plan_texture(figurations=specs, owners=_fragment_owners(), scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    expected = SpanTexture(
        seats=(_seat(0, "R", "runner", "figure", _SWAP, _UP), _seat(1, "C", "principal", "peer", _SWAP, _LO)),
        principal_family=_DIALOGUE, strike_rule=_PEER_STRIKE, runner_above=True)
    assert stamped[0] == dataclasses.replace(specs[0], texture=expected), stamped[0].texture


def check_a_bass_led_dialogue_runs_v1_under_a_v0_peer() -> None:
    stamped = plan_texture(figurations=_fragment(), owners=_fragment_owners(), scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    assert stamped[1].texture == SpanTexture(
        seats=(_seat(0, "C", "principal", "peer", _SWAP, _LIFTED), _seat(1, "R", "runner", "figure", _SWAP, _LO)),
        principal_family=_DIALOGUE, strike_rule=_PEER_STRIKE, runner_above=False), stamped[1].texture


def check_a_pedal_span_holds_its_principal() -> None:
    stamped = plan_texture(figurations=_fragment(), owners=_fragment_owners(), scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    assert stamped[2].texture == SpanTexture(
        seats=(_seat(0, "R", "runner", "figure", _PEDAL, _UP),
               _seat(1, "H", "principal", "pedal_holder", _PEDAL, _LO)),
        principal_family="pedal", strike_rule="holder_class_per_bar", runner_above=True,
        holder_by_bar=_drawn(phrase_index=2, start=7, bars=2), phrase_index=2, drawn_at_bar=7), stamped[2].texture


def check_a_span_straddling_a_cause_change_takes_the_turn_at_its_start() -> None:
    """Bars 3-6 are all bass-owned, a swap turn then a migration: the b3-6 span starts in the swap turn.
    Split at bar 5, the b5-6 span starts in the migration."""
    stamped = plan_texture(figurations=_fragment(), owners=_fragment_owners(), scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    assert {s.cause for s in stamped[1].texture.seats} == {_SWAP}, stamped[1].texture
    split = [_span(start=1, bars=2, lead=_S, family=_DIALOGUE), _span(start=3, bars=2, lead=_B, family=_DIALOGUE),
             _span(start=5, bars=2, lead=_B, family=_DIALOGUE), _span(start=7, bars=2, lead=_S, family="pedal")]
    late = plan_texture(figurations=split, owners=_fragment_owners(), scoring=_scoring(), base_subdivision=_SUBDIVISION,
                        seat_targets=_SEATS)[2]
    assert late.start_bar == 5 and {s.cause for s in late.texture.seats} == {_MIGRATION}, late.texture


def check_each_family_seats_its_own_principal_row() -> None:
    """The family is COPIED from the span; its row gives the principal's role, material and strike rule.
    The hand table must cover every family the constants name."""
    assert set(_ROWS) == set(PRINCIPAL_BY_FAMILY), sorted(set(_ROWS) ^ set(PRINCIPAL_BY_FAMILY))
    owners = of_bars(first_bar=1, owners=[_S, _S], causes=[_SPIN, _SPIN])
    for family, (role, material, strike) in _PLAIN_ROWS.items():
        spec = _span(start=1, bars=2, lead=_S, family=family)
        texture = plan_texture(figurations=[spec], owners=owners, scoring=_scoring(), base_subdivision=_SUBDIVISION,
                               seat_targets=_SEATS)[0].texture
        pedal = family == "pedal"
        assert texture == SpanTexture(
            seats=(_seat(0, "R", "runner", "figure", _SPIN, _UP), _seat(1, role, "principal", material, _SPIN, _LO)),
            principal_family=family, strike_rule=strike, runner_above=True,
            holder_by_bar=_drawn(phrase_index=0, start=1, bars=2) if pedal else (),
            phrase_index=0 if pedal else None, drawn_at_bar=1 if pedal else None), (family, texture)


def check_plan_texture_takes_no_stream() -> None:
    """Pure (A005): the spans, the schedule, the scoring, the genre grain and the Form's seat targets, keyword-only
    -- no rng, and no second statement of the solo bars (the schedule's `solo` turns are the one, S1.0 C21). The
    one draw it makes, the secondary's role at three parts (KB3.6a), reads its seed from *secondaries*, which a
    two-part piece never passes."""
    parameters = inspect.signature(plan_texture).parameters
    assert list(parameters) == ["figurations", "owners", "scoring", "base_subdivision", "seat_targets", "corun",
                                "secondaries", "handoffs"], list(parameters)
    assert {p.kind for p in parameters.values()} == {inspect.Parameter.KEYWORD_ONLY}


def _solo_owners(*, solo_from: int, pedal_lead: int) -> OwnerSchedule:
    """The fragment's owners with a bass `solo` turn from *solo_from* to bar 6 (the per-piece solo register
    drawn bass), the swap turn before it, and the b7-8 pedal turn owned by *pedal_lead*."""
    causes = [_SWAP] * (solo_from - 1) + [_SOLO] * (7 - solo_from) + [_PEDAL, _PEDAL]
    return of_bars(first_bar=1, owners=[_S, _S, _B, _B, _B, _B, pedal_lead, pedal_lead], causes=causes)


def _bass_pedal_fragment() -> list[FigurationSpec]:
    """The fragment with its b7-8 pedal bass-led: after a b3-6 bass solo the runner keeps the figure, and the
    v0 that rested re-enters as the holder."""
    return [*_fragment()[:2], _span(start=7, bars=2, lead=_B, family="pedal")]


def check_a_span_starting_in_a_solo_turn_rests_its_non_runner() -> None:
    """The b3-6 bass span starts in the schedule's `solo` turn: its principal (v0) is T, `rest`, its family's
    strike rule kept (recorded, not run); the runner is untouched, and so is every other span (S1.0 C7, C21;
    S1.4 B1)."""
    stamped = plan_texture(figurations=_bass_pedal_fragment(), owners=_solo_owners(solo_from=3, pedal_lead=_B),
                           scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)
    assert stamped[1].texture == SpanTexture(
        seats=(_seat(0, "T", "principal", _REST, _SOLO, _LIFTED), _seat(1, "R", "runner", "figure", _SOLO, _LO)),
        principal_family=_DIALOGUE, strike_rule=_PEER_STRIKE, runner_above=False), stamped[1].texture
    assert stamped[1].texture.tacet_parts == frozenset({0})
    assert [s.texture.tacet_parts for s in (stamped[0], stamped[2])] == [frozenset(), frozenset()]


def check_a_span_that_only_overlaps_a_solo_turn_is_kept_whole() -> None:
    """The T seat is keyed on the span's START bar (a solo block is its spans): the b3-6 span, starting in the
    swap turn and running into a b5-6 solo turn, seats no voice T."""
    stamped = plan_texture(figurations=_fragment(), owners=_solo_owners(solo_from=5, pedal_lead=_S),
                           scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)
    assert all(s.texture.tacet_parts == frozenset() for s in stamped)


def _soprano_solo(*, after: int) -> tuple[list[FigurationSpec], OwnerSchedule]:
    """Bars 1-6: a soprano spin b1-2, a soprano `solo` turn b3-4 (the census's shape: v1, the bass walk, rests)
    and an *after*-led spin b5-6 straight after it."""
    spans = [_span(start=1, bars=2, lead=_S, family=_DIALOGUE), _span(start=3, bars=2, lead=_S, family=_DIALOGUE),
             _span(start=5, bars=2, lead=after, family=_DIALOGUE)]
    return spans, of_bars(first_bar=1, owners=[_S] * 4 + [after] * 2,
                          causes=[_SPIN] * 2 + [_SOLO] * 2 + [_SPIN] * 2)


def check_a_voice_resting_through_a_solo_re_enters_as_a_companion() -> None:
    """The soprano solo's T voice (v1) sounds again at b5 as the principal of a soprano-led span: the runner kept
    the figure through the solo, so the resting voice comes back beside it (S1.4 B2)."""
    spans, owners = _soprano_solo(after=_S)
    stamped = plan_texture(figurations=spans, owners=owners, scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    assert stamped[1].texture.tacet_parts == frozenset({1})
    assert (stamped[2].texture.runner, stamped[2].texture.principal, stamped[2].texture.tacet_parts) == (
        0, 1, frozenset()), stamped[2].texture


def check_a_tacet_seat_may_run_the_next_span() -> None:
    """The operator's ruling (2026-09-24): the S4.4 rule "a T seat is never the next runner" is withdrawn from
    S1.4 -- it refused a plan the owner schedule produces -- and owed to the owner schedule at S2. So the soprano
    solo followed directly by a bass-owned turn, which hands the figure to v1, the voice the solo seats T, is
    stamped; so is the fragment's bass solo handing on to its soprano pedal (v0 rested, v0 runs)."""
    spans, owners = _soprano_solo(after=_B)
    for figurations, schedule, bar in ((spans, owners, 5), (_fragment(), _solo_owners(solo_from=3, pedal_lead=_S), 7)):
        stamped = plan_texture(figurations=figurations, owners=schedule, scoring=_scoring(),
                               base_subdivision=_SUBDIVISION, seat_targets=_SEATS)
        (before,) = [s for s in stamped if s.start_bar + s.bars == bar]
        (after,) = [s for s in stamped if s.start_bar == bar]
        assert after.texture.runner in before.texture.tacet_parts, (before.texture, after.texture)


# ---- the stamped spans, stated per owner turn (turn_line) ---------------------------------------

def check_every_turn_of_the_fragment_is_stated_off_its_stamped_spans() -> None:
    """Four turns over three spans: the b3-6 span states both bass turns, each with ITS cause and bars (the
    b5-6 turn starts mid-span); one material holds in every turn, so no turn names bars."""
    owners = _fragment_owners()
    stamped = plan_texture(figurations=_fragment(), owners=owners, scoring=_scoring(), base_subdivision=_SUBDIVISION,
                           seat_targets=_SEATS)
    assert [turn_line(turn=t, spans=stamped) for t in owners.turns] == [
        "turn b1-2  runner v0 (swap_turn) | v1 peer principal",
        "turn b3-4  runner v1 (swap_turn) | v0 peer principal",
        "turn b5-6  runner v1 (migration) | v0 peer principal",
        "turn b7-8  runner v0 (pedal) | v1 pedal_holder principal",
    ]


def check_a_develop_turn_crossing_two_families_states_each_spans_principal() -> None:
    """One soprano develop turn over a held span then a shadow span: the principal is stated span by span."""
    owners = of_bars(first_bar=1, owners=[_S] * 4, causes=[_DEVELOP] * 4)
    stamped = plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family="spun_gesture"),
                                        _span(start=3, bars=2, lead=_S, family="spun_parallel")],
                           owners=owners, scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)
    assert turn_line(turn=owners.turns[0], spans=stamped) == (
        "turn b1-4  runner v0 (develop) | v1 held b1-2, shadow b3-4 principal")


# ---- the refusals (E007) ----------------------------------------------------------------------

def _spin_owners(bars: int) -> OwnerSchedule:
    """Bars 1..*bars*, one soprano spin turn: every soprano-led span is its bars' owner, so a coverage fault
    is the only fault a fixture over it carries."""
    return of_bars(first_bar=1, owners=[_S] * bars, causes=[_SPIN] * bars)


def check_spans_leaving_a_gap_in_the_owned_bars_are_refused() -> None:
    """The schedule owns b1-8; the spans cover b1-2 and b5-8: bars 3-4 have no span."""
    with pytest.raises(AssertionError, match=re.escape(
            "must cover the owned bars 1..8 exactly once; not so at bars [3, 4]")):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE),
                                  _span(start=5, bars=4, lead=_S, family=_DIALOGUE)],
                     owners=_spin_owners(8), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_overlapping_spans_are_refused() -> None:
    """The spans cover b1-4 and b3-8: bars 3-4 have two spans."""
    with pytest.raises(AssertionError, match=re.escape(
            "must cover the owned bars 1..8 exactly once; not so at bars [3, 4]")):
        plan_texture(figurations=[_span(start=1, bars=4, lead=_S, family=_DIALOGUE),
                                  _span(start=3, bars=6, lead=_S, family=_DIALOGUE)],
                     owners=_spin_owners(8), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_a_span_past_the_owned_bars_is_refused_and_named() -> None:
    """The spans cover b1-10 once each; the schedule owns b1-8: bars 9-10 are covered but owned by no turn."""
    with pytest.raises(AssertionError, match=re.escape(
            "must cover the owned bars 1..8 exactly once; not so at bars [9, 10]")):
        plan_texture(figurations=[_span(start=1, bars=8, lead=_S, family=_DIALOGUE),
                                  _span(start=9, bars=2, lead=_S, family=_DIALOGUE)],
                     owners=_spin_owners(8), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_a_family_with_no_row_is_refused_by_name() -> None:
    with pytest.raises(AssertionError, match="runs figure family 'spun_arpeggio', which has no principal row"):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family="spun_arpeggio")],
                     owners=_spin_owners(2), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_a_span_with_no_family_is_refused() -> None:
    with pytest.raises(AssertionError, match="the span at bar 1 carries no figure family"):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=None)],
                     owners=_spin_owners(2), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def _three() -> Scoring:
    return dataclasses.replace(a_scoring(assignments={v: a_instrument(name=f"v{v}") for v in (0, 1, 2)}),
                               formation=load_formation("keyboard_3"))


_HOMES3: SeatTargets = SeatTargets(name="frame_homes", by_part=(72, 65, 52), principal_lift=0)


def check_a_three_part_texture_without_its_secondary_draw_is_refused() -> None:
    """Must-reject (KB3.6a): at three parts each span seats a secondary whose role is drawn on the piece's stream, so a
    Form that passes no SecondaryDraw is refused by name, never planned with the third part left out."""
    with pytest.raises(AssertionError, match="the Form must pass plan_texture its SecondaryDraw"):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE)],
                     owners=_spin_owners(2), scoring=_three(), base_subdivision=_SUBDIVISION, seat_targets=_HOMES3)


def check_a_three_part_span_seats_one_secondary_at_its_home() -> None:
    """KB3.6a: the upper runs, the lower is its principal, the middle sits as the SECONDARY at its frame home, in the
    plan vocabulary {C line, H held}; a solo seats it T, as the principal. The draw is the seed's: two seeds of one plan
    seat the same role."""
    from planner.texture_secondary import SecondaryDraw
    draw = SecondaryDraw(seed=7, devices={1: "D.trade"})
    texture = plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE)], owners=_spin_owners(2),
                           scoring=_three(), base_subdivision=_SUBDIVISION, seat_targets=_HOMES3,
                           secondaries=draw)[0].texture
    secondary = next(s for s in texture.seats if s.klass == "secondary")
    assert (texture.runner, texture.principal, secondary.part, secondary.target) == (0, 2, 1, 65)
    assert (secondary.role, secondary.material) in {("C", "line"), ("H", "held")}, secondary
    again = plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE)], owners=_spin_owners(2),
                         scoring=_three(), base_subdivision=_SUBDIVISION, seat_targets=_HOMES3,
                         secondaries=draw)[0].texture
    assert again == texture


def check_the_turn_line_states_a_seated_secondary_and_no_other() -> None:
    """D003: the turn line states the secondary after the principal -- and a two-part turn states none, so no N=2
    trace moves."""
    from planner.texture_secondary import SecondaryDraw
    owners = _spin_owners(2)
    spans = plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE)], owners=owners,
                         scoring=_three(), base_subdivision=_SUBDIVISION, seat_targets=_HOMES3,
                         secondaries=SecondaryDraw(seed=7, devices={1: "none"}))
    secondary = next(s for s in spans[0].texture.seats if s.klass == "secondary")
    line = turn_line(turn=owners.turns[0], spans=spans)
    assert line.endswith(f"| v2 peer principal | v1 {secondary.material} secondary"), line
    two = plan_texture(figurations=[_span(start=1, bars=2, lead=_S, family=_DIALOGUE)], owners=owners,
                       scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)
    assert "secondary" not in turn_line(turn=owners.turns[0], spans=two)


def check_a_scoring_with_no_formation_is_refused() -> None:
    """Must-reject (K3b, nvoice_parts.md S4.5): the texture seats the formation's PARTS -- the runner the owner
    part, the principal the formation's principal beside it -- so a hand-built scoring carrying no formation is
    refused by name, never planned off a guessed one. The accept half is every fragment check above, on
    `_scoring()`."""
    with pytest.raises(AssertionError, match=re.escape(
            "a spun Form's texture seats the formation's parts, but this scoring carries none")):
        plan_texture(figurations=_fragment(), owners=_fragment_owners(), scoring=a_scoring(),
                     base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_a_formation_of_fewer_parts_than_the_scoring_voices_is_refused() -> None:
    """Must-reject (S1.0 C21; K3b): a keyboard_2 formation on a three-voice scoring seats its two parts -- the bass
    owner part 1 runs, the formation's principal beside it, part 0, walks -- and leaves the scoring's v2 unplanned,
    so the planner refuses it rather than let a voice pass unseated. (Before K3b the span's rank roles refused the
    owner part as an inner seat of the three-voice layout; the texture reads the formation's parts now, not the
    scoring's layout.)"""
    three = dataclasses.replace(
        a_scoring(assignments={v: a_instrument(name=f"v{v}") for v in (0, 1, 2)}),
        formation=load_formation("keyboard_2"))
    with pytest.raises(AssertionError, match=re.escape("the spans at bars [1] seat voices other than the scoring's "
                                                       "parts (0, 1, 2)")):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_B, family=_DIALOGUE)],
                     owners=of_bars(first_bar=1, owners=[_B, _B], causes=[_SPIN, _SPIN]), scoring=three,
                     base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def _inner_run(seats: SeatTargets) -> SpanTexture:
    """A keyboard_3_rh dialogue span owned by its middle part (1), under *seats*."""
    return span_texture(spec=_span(start=1, bars=2, lead=1, family=_DIALOGUE),
                        owners=of_bars(first_bar=1, owners=[1, 1], causes=[_SPIN, _SPIN]), phrase_index=0,
                        base_subdivision=_SUBDIVISION, formation=load_formation("keyboard_3_rh"), seat_targets=seats,
                        secondary_coin=0.5, device="none")


def check_an_inner_owner_part_runs_beside_the_foundation() -> None:
    """K3b (nvoice_parts.md S4.5): the runner is the span's OWNER part wherever it sits, and the principal is the
    formation's principal beside it (`Formation.principal_of`) -- on keyboard_3_rh the middle part (1) runs over
    the foundation (2), which the rank roles could never seat (an inner part names no rank). Falsifiable against
    a planner that still seated through the rank roles: they refuse part 1. The seats carry their parts' seat
    targets (K4) off a resolution that names the inner part one (as its drawn home will, K7/T1): the runner's
    plain, the principal below it plain -- the runner ABOVE it, the body's order (K5). The first part sits as the
    SECONDARY (KB3.6a) at its own target: a middle runner over a C principal backs off to the `mid` level (C .423,
    H .577), so the coin .5 seats it H, held."""
    inner: int = 60
    texture = _inner_run(SeatTargets(name="probe", by_part=(_UP, inner, _LO), principal_lift=_TABLE.principal_lift))
    assert texture == SpanTexture(
        seats=(_seat(0, "H", "secondary", "held", _SPIN, _UP), _seat(1, "R", "runner", "figure", _SPIN, inner),
               _seat(2, "C", "principal", "peer", _SPIN, _LO)),
        principal_family=_DIALOGUE, strike_rule=_PEER_STRIKE, runner_above=True), texture


def check_the_side_is_the_formations_not_the_part_order() -> None:
    """K5 (nvoice_parts.md S4.5; S10.6 items 53-54): the texture stamps the side `Formation.partner_side` gives,
    and the principal's seat target takes the lift exactly when the principal sits ABOVE its runner. keyboard_2 with
    its body order reversed ([lower, upper]) seats part 1 above part 0, so the first part's span runs BELOW its
    principal, which is lifted -- where the part order would stamp the runner above and leave the principal plain."""
    formation = load_formation("keyboard_2")
    (body,) = formation.bodies
    reversed_order = dataclasses.replace(formation, bodies=(dataclasses.replace(body, order=body.order[::-1]),))
    texture = span_texture(spec=_span(start=1, bars=2, lead=_S, family=_DIALOGUE), owners=_spin_owners(2),
                           phrase_index=0, base_subdivision=_SUBDIVISION, formation=reversed_order,
                           seat_targets=_SEATS)
    assert texture == SpanTexture(
        seats=(_seat(0, "R", "runner", "figure", _SPIN, _UP),
               _seat(1, "C", "principal", "peer", _SPIN, _LO + _TABLE.principal_lift)),
        principal_family=_DIALOGUE, strike_rule=_PEER_STRIKE, runner_above=False), texture


def check_an_inner_owner_part_the_form_names_no_seat_target_is_refused() -> None:
    """Must-reject (K4, S10.6 item 49): the shipped file names no target for keyboard_3_rh's middle part (no owner
    selector names it), so a span it owns is refused by name, never seated at a guessed octave."""
    with pytest.raises(AssertionError, match=re.escape(
            "seat targets 'ear_approved_2v' name no target for part 1 (no owner selector names it -- an inner part)")):
        _inner_run(_TABLE.on(load_formation("keyboard_3_rh")))


def check_a_span_whose_lead_disagrees_with_the_schedule_is_refused() -> None:
    with pytest.raises(AssertionError, match=re.escape(
            "the span at bar 1 is led by part 1, but the owner schedule says parts (0, 0)")):
        plan_texture(figurations=[_span(start=1, bars=2, lead=_B, family=_DIALOGUE)],
                     owners=_spin_owners(2), scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


def check_a_span_straddling_an_owner_change_is_refused() -> None:
    """Bars 2-3 are soprano then bass: one lead cannot be both bars' owner. The spans tile b1-8, so the
    coverage holds and only the straddle is refused."""
    with pytest.raises(AssertionError, match=re.escape(
            "the span at bar 2 is led by part 0, but the owner schedule says parts (0, 1)")):
        plan_texture(figurations=[_span(start=1, bars=1, lead=_S, family=_DIALOGUE),
                                  _span(start=2, bars=2, lead=_S, family=_DIALOGUE),
                                  _span(start=4, bars=5, lead=_B, family=_DIALOGUE)],
                     owners=of_bars(first_bar=1, owners=[_S, _S, _B, _B, _B, _B, _B, _B],
                                    causes=[_SWAP] * 8),
                     scoring=_scoring(), base_subdivision=_SUBDIVISION, seat_targets=_SEATS)


# ---- REAL plans of every spun-path Form -------------------------------------------------------

# Compose-free (common.testing.spun_plans): compose's plan prefix, stopped before the render. A small seed
# budget per Form.
_SEEDS: tuple[int, ...] = (1, 2)
# The real plans' coverage floors, written by hand: both leads run the figure somewhere, and the plans
# hold at least this many principal families and owner causes -- so the per-span and per-turn checks are
# not passed vacuously by one kind of span.
_LEADS: frozenset[int] = frozenset({_S, _B})
_MIN_FAMILIES: int = 2
_MIN_CAUSES: int = 3


def _texture_faults(plan: FormalPlan, formation: Formation, seats: SeatTargets) -> list[str]:
    """Where a span's planned texture disagrees with the plan: no texture, a principal family that is not
    the span's `figure_family`, a runner that is not its lead (owner) part or a principal that is not the
    formation's principal beside it (K3b, S4.5), a stamped side that is not the formation's (`partner_side`, K5),
    a seat whose cause is not the owner turn at the span's start, or a seat whose target is not the Form's seat
    target for its part, lifted where the part sits above the runner (*seats*, K4 S3.3)."""
    schedule = plan.owner_schedule
    if schedule is None:
        return ["the plan carries no owner schedule"]
    faults: list[str] = []
    for fg in plan.figurations:
        texture = fg.texture
        if texture is None:
            faults.append(f"span b{fg.start_bar}+{fg.bars} carries no texture")
            continue
        if fg.lead_part is None:
            faults.append(f"span b{fg.start_bar}+{fg.bars} names no lead part")
            continue
        cause = schedule.turn_at(bar=fg.start_bar).cause
        if texture.principal_family != fg.figure_family:
            faults.append(f"span b{fg.start_bar}: texture family {texture.principal_family!r}, "
                          f"span family {fg.figure_family!r}")
        principal = formation.principal_of(fg.lead_part)
        if (texture.runner, texture.principal) != (fg.lead_part, principal):
            faults.append(f"span b{fg.start_bar}: runner/principal v{texture.runner}/v{texture.principal}, "
                          f"owner part {fg.lead_part} and its principal {principal}")
        elif texture.runner_above != (formation.partner_side(fg.lead_part, principal) == SIDE_BELOW):
            faults.append(f"span b{fg.start_bar}: runner_above {texture.runner_above}, the formation's side of "
                          f"v{principal} from v{fg.lead_part} is {formation.partner_side(fg.lead_part, principal)}")
        if {s.cause for s in texture.seats} != {cause}:
            faults.append(f"span b{fg.start_bar}: seat causes {sorted({s.cause for s in texture.seats})}, "
                          f"turn cause {cause!r}")
        targets = [(s.part, s.target) for s in texture.seats]
        expected = [(s.part, seat_target(seats=seats, part=s.part, above_runner=s.part != texture.runner and (
            formation.partner_side(texture.runner, s.part) == SIDE_ABOVE))) for s in texture.seats]
        if targets != expected:
            faults.append(f"span b{fg.start_bar}: seat targets {targets}, the Form's {expected}")
    return faults


def _materials_named(line: str) -> set[str]:
    """The principal materials a turn line names: the items between ` | v<P> ` and ` principal`, each a
    material, followed by its bars when the turn crosses materials."""
    principal = line.split(" | ", 1)[1]
    assert principal.endswith(" principal"), line
    items = principal[:-len(" principal")].split(" ", 1)[1]
    return {item.split(" ")[0] for item in items.split(", ")}


def _turn_faults(plan: FormalPlan) -> list[str]:
    """Where a turn's line does not name exactly the distinct principal materials -- by the hand rows, off
    each covered span's `figure_family` -- of the spans the turn covers."""
    faults: list[str] = []
    for t in plan.owner_schedule.turns:
        covered = [f for f in plan.figurations if f.start_bar < t.start + t.bars and t.start < f.start_bar + f.bars]
        expected = {_REST if f.texture.tacet_parts else _ROWS[str(f.figure_family)][1] for f in covered}
        line = turn_line(turn=t, spans=plan.figurations)
        if _materials_named(line) != expected:
            faults.append(f"{line!r} names {sorted(_materials_named(line))}, its spans hold {sorted(expected)}")
    return faults


def _doctored(plan: FormalPlan, first: FigurationSpec) -> FormalPlan:
    return dataclasses.replace(plan, figurations=[first, *plan.figurations[1:]])


def _refamilied(texture: SpanTexture, family: str) -> SpanTexture:
    """*texture* with its principal re-seated as *family*'s row: a texture that disagrees with its span."""
    role, material, strike = _ROWS[family]
    seats = tuple(dataclasses.replace(s, role=role, material=material) if s.klass == "principal" else s
                  for s in texture.seats)
    return dataclasses.replace(texture, seats=seats, principal_family=family, strike_rule=strike)


def _reseated(texture: SpanTexture, family: str) -> SpanTexture:
    """*texture* with its principal seat given *family*'s role and material, its own family kept."""
    role, material, _strike = _ROWS[family]
    return dataclasses.replace(texture, seats=tuple(
        dataclasses.replace(s, role=role, material=material) if s.klass == "principal" else s for s in texture.seats))


def check_every_span_of_a_real_plan_carries_its_planned_texture() -> None:
    """On real plans of every spun-path Form: every figuration span's texture agrees with its family, its
    owner part and the formation's principal beside it, and the owner schedule, and every owner turn's line
    names exactly the principal materials of the spans it covers; the plans reach the hand-written coverage
    floors, every seat carrying its part's seat target. Then the checks must REJECT a plan with the first span's
    texture stripped, its lead flipped, its side flipped, its cause changed or its seat targets moved, and a turn
    line whose span's principal holds another family's material; the TYPE refuses a family rewritten after the
    stamp and a texture re-seated as another family's (S1.0 C21)."""
    plans = spun_plans(seeds=_SEEDS)
    assert {p.brief.composition_model for p in plans} == set(spun_path_forms())
    for p in plans:
        where = (p.brief.genre, p.brief.seed)
        assert p.plan.figurations and p.scoring.formation is not None, where
        seats = texture_seat_targets(texture=p.brief.texture, scoring=p.scoring, frame=None)
        faults = _texture_faults(p.plan, p.scoring.formation, seats)
        assert faults == [], (where, faults)
        assert _turn_faults(p.plan) == [], (where, _turn_faults(p.plan))
    spans = [f for p in plans for f in p.plan.figurations]
    assert {f.lead_part for f in spans} == _LEADS, sorted({f.lead_part for f in spans})
    assert len({f.figure_family for f in spans}) >= _MIN_FAMILIES, sorted({str(f.figure_family) for f in spans})
    causes = {t.cause for p in plans for t in p.plan.owner_schedule.turns}
    assert len(causes) >= _MIN_CAUSES, sorted(causes)
    plan = plans[0].plan
    first_part: int = plans[0].scoring.formation.first_in_order()
    foundation: int = plans[0].scoring.formation.foundation()
    first = plan.figurations[0]
    texture = first.texture
    # A family whose material no span of the plan holds, so the re-seated first span names a material its
    # turn cannot otherwise hold. Neither is the pedal: a re-seat keeps the span's holders (none on a spun span).
    assert first.figure_family != "pedal", "the plan's first span is spun; the re-seat assumes it"
    held = {_ROWS[str(f.figure_family)][1] for f in plan.figurations}
    other_family = next((f for f in _ROWS if _ROWS[f][1] not in held and f != "pedal"), None)
    assert other_family is not None, "the plan holds every principal material: no family is left to re-seat"
    other_cause = next(c for c in (_SPIN, _MIGRATION) if c != texture.seats[0].cause)
    recaused = dataclasses.replace(texture, seats=tuple(dataclasses.replace(s, cause=other_cause)
                                                        for s in texture.seats))
    retargeted = dataclasses.replace(texture, seats=tuple(dataclasses.replace(s, target=s.target + 1)
                                                          for s in texture.seats))
    seats0 = texture_seat_targets(texture=plans[0].brief.texture, scoring=plans[0].scoring, frame=None)
    flipped = dataclasses.replace(texture, runner_above=not texture.runner_above)
    for doctored in (dataclasses.replace(first, texture=None),
                     dataclasses.replace(first, lead_part=foundation if first.lead_part == first_part else first_part),
                     dataclasses.replace(first, texture=flipped),
                     dataclasses.replace(first, texture=recaused),
                     dataclasses.replace(first, texture=retargeted)):
        assert _texture_faults(_doctored(plan, doctored), plans[0].scoring.formation, seats0), doctored
    # A span and its texture stating two families is now refused by the TYPE (S1.0 C21), before any check runs:
    # the span re-familied under its texture, and the texture re-seated as another family's under its span.
    with pytest.raises(AssertionError, match="but its planned texture records"):
        dataclasses.replace(first, figure_family=other_family)
    with pytest.raises(AssertionError, match="but its planned texture records"):
        dataclasses.replace(first, texture=_refamilied(texture, other_family))
    # The principal re-seated with another family's material under the SAME family -- which the type admits
    # (it checks the strike rule, not the principal seat's row) -- is the turn line's fault to catch.
    reseated = _doctored(plan, dataclasses.replace(first, texture=_reseated(texture, other_family)))
    assert _turn_faults(reseated), "a turn line naming a material its span's family does not hold must be a fault"
