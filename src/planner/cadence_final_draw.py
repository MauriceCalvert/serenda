"""The FINAL cadence, drawn before the body from its OWN seeded stream (finding #0346).

The final decides how many bars the close engine APPENDS (`close.close_append`), so a length that
names the PIECE -- `--bars N` (planner_authority_specs.md S4.4) or a mined genre total (S4.3b) -- can
be narrowed to the body only once the final's span is known. That span must therefore be a pure
function of the piece, never of the body it sizes. It was not: the final took its variant off the
interior cadences' shared stream, positioned after however many interiors the body length admitted,
so the body length chose the final that was meant to choose the body length. The final now draws off
`SEED_CADENCE_FINAL_SALT`, and everything it depends on is in `FinalCadenceRequest` -- all of it known
before planning.

`draw_final_cadence` is the ONE draw. `cadence_planner.build_cadence_spec` builds the final spec from
it and the length routes read its span through `appended_close_bars`, so the bars a request is
narrowed by and the bars the close appends cannot diverge. `assert_final_span_agrees` is the
plan-time gate that holds every model's spine to it.
"""
import random
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from cadence.cadence_grammar import load_final_family, load_weight_model, templates_for_metre
from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from cadence.cadence_line_sources import LineSource, row_source
from cadence.cadence_line_walks import walk_finals, widens
from cadence.cadence_retrieval import draw_retrieved_final, seatable_in
from cadence.cadence_select import CadenceDraw, draw_final
from common.constants import (
    CADENCE_FINAL_FAMILY_PATH,
    CADENCE_VARIANT_MAX,
    CADENCE_WEIGHT_GRAND,
    CADENCE_WEIGHT_PATH,
    SEED_CADENCE_FINAL_SALT,
)
from cadence.final_seat import floored_compasses
from common.domain import CadenceSpec, RetrievedFinal
from playability.playability_reach_model import InstrumentReach
from planner.key_planner import is_major
from tracer import NULL_TRACER, Tracer
from theory.harmony import parse_key

# Templates rendered WITHOUT the added cadential suspension: the grande's soprano sits degree-3 on
# the dominant, so a 4-3 prep would re-attack a strong-beat 7th (the 727ea56 trap). The family closes
# carry a `suspension_ok` flag; this set covers the force_template (pinned) path (#0148).
_NO_SUSPENSION_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande"})
# The grand flourish is the one three-bar template close; a pinned template of that span is grand.
_GRAND_TEMPLATE_BARS: int = 3
# A retrieved Bach final closes in two bars, occasionally three.
_RETRIEVED_SPANS: frozenset[int] = frozenset({2, 3})


@dataclass(frozen=True)
class FinalCadenceRequest:
    """Everything the final's identity depends on, all of it known before the body is planned.

    Built by `CompositionModel.final_cadence_request` -- the model owns WHICH kind of final it closes
    with -- and read by both the model's spine and the length routes. `running_subdivision` set draws
    a retrieved Bach final at that surface motion; None draws the genre's `final_family` template
    close. `force_template` PINS a template close (#0148) and wins over both."""

    local_key: str
    metre: tuple[int, int]
    voice_count: int
    final_family: str
    running_subdivision: Fraction | None
    seed: int
    # The Form's (`CompositionModel.final_frame_authentic`): a two-voice retrieved final must then be a
    # root-position V-I in its own two lines (`cadence.finals_clausula`). Part of the IDENTITY: the same
    # seed draws a different final with it, and the span routes must see that too.
    authentic_frame: bool
    # The voices' compasses in CLOSE ORDER (common.close_order: the top line first, the foundation last), as
    # the CHECKER gates on them (`Scoring.voice_compass()`,
    # which unions a keyboard's two hands into their one body). A retrieved gesture shifts by whole
    # octaves, so a compass decides whether it can be seated at all -- and an unseatable one must be
    # rejected HERE, where another final can be walked to, not at the render where it cannot (#0481).
    # Part of the request because it is part of the final's IDENTITY: the same seed in the same key
    # draws a different final on a narrower instrument, and the span routes must see that too.
    compasses: tuple[tuple[int, int], ...] = ()
    force_template: str | None = None
    # The hands of the ONE body that carries every close part (a hand-spanned keyboard body, `close_order.
    # close_body_reach`), None for separate players: a 3-4-line close is then drawn and seated as one body, Bach's own
    # spacing, and drawn only where those hands can hold it (toccata.md S6g, S6g.1). Part of the final's identity, as
    # the compasses are: it decides the row, the seat and the hold the draw checks.
    one_body: InstrumentReach | None = None
    # Whether the close is drawn and seated as ONE body without a hand reach to check (`close_order.close_one_body`:
    # separate players on one keyboard, toccata_implement.md S4h.3); a set `one_body` draws as one body regardless.
    close_one_body: bool = False


@dataclass(frozen=True)
class FinalCadence:
    """The drawn final: a retrieved Bach gesture OR a template draw, never both, and its span."""

    bars: int
    retrieved: RetrievedFinal | None
    draw: CadenceDraw | None

    def __post_init__(self) -> None:
        assert (self.retrieved is None) != (self.draw is None), (
            f"a final cadence is EITHER a retrieved Bach gesture or a template draw; got "
            f"retrieved={self.retrieved is not None}, draw={self.draw is not None}")


def key_tonic_pc(*, key: str) -> int:
    """The pitch class a key's tonic sits on -- the delta a retrieved final is transposed by, and so
    what decides where its gesture lands and whether it can be seated (#0481)."""
    root_pc, _mode = parse_key(key=key)
    return root_pc


def final_variant(*, seed: int) -> int:
    """The final's seeded variant: its own stream, a function of the piece seed alone (A005)."""
    return random.Random(seed + SEED_CADENCE_FINAL_SALT).randint(0, CADENCE_VARIANT_MAX)


def _template_draw(*, request: FinalCadenceRequest, mode: str, templates_path: Path,
                   variant: int) -> CadenceDraw:
    """The template close: the pinned template (#0148) when one is forced -- authentic, its weight
    following the template's own span -- else the genre's final-family draw (voicing, soprano
    clausula, Picardy third)."""
    if request.force_template is None:
        return draw_final(
            family=load_final_family(CADENCE_FINAL_FAMILY_PATH),
            weight_model=load_weight_model(CADENCE_WEIGHT_PATH), profile_name=request.final_family,
            mode=mode, available=templates_for_metre(templates_path, request.metre), variant=variant)
    pinned: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=request.force_template, metre=request.metre)
    return CadenceDraw(
        cadence_type="PAC", template=request.force_template,
        weight=CADENCE_WEIGHT_GRAND if pinned.bars == _GRAND_TEMPLATE_BARS else "full",
        soprano_close="pinned", voicing="octave", third_quality=None,
        suspension_ok=request.force_template not in _NO_SUSPENSION_TEMPLATES,
    )


def draw_final_cadence(*, request: FinalCadenceRequest, templates_path: Path) -> FinalCadence:
    """The piece's final cadence. A running final is a real Bach gesture drawn from the corpus
    vocabulary for the mode, metre, motion and voice count (operator ruling 2026-08-21), seed-picked
    among the fit; any other final is a template close. Neither reads the body, the arc or an
    interior cadence, so the span is known before planning."""
    variant: int = final_variant(seed=request.seed)
    mode: str = "major" if is_major(key=request.local_key) else "minor"
    if request.running_subdivision is not None and request.force_template is None:
        assert len(request.compasses) == request.voice_count, (
            f"the final request carries {len(request.compasses)} compasses for "
            f"{request.voice_count} voices; a retrieved final is filtered for a legal whole-octave "
            f"seat in each voice's compass (#0481), so every caller must pass them in close order "
            f"(common.close_order.close_compasses)")
        retrieved: RetrievedFinal = draw_retrieved_final(
            mode=mode, metre=request.metre, subdivision=request.running_subdivision,
            variant=variant, voice_count=request.voice_count,
            tonic_pc=key_tonic_pc(key=request.local_key), compasses=request.compasses,
            authentic_frame=request.authentic_frame, one_body=request.one_body,
            close_one_body=request.close_one_body)
        assert retrieved.bars in _RETRIEVED_SPANS, f"retrieved final spans {retrieved.bars} bars"
        return FinalCadence(bars=retrieved.bars, retrieved=retrieved, draw=None)
    draw: CadenceDraw = _template_draw(
        request=request, mode=mode, templates_path=templates_path, variant=variant)
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=draw.template, metre=request.metre)
    return FinalCadence(bars=template.bars, retrieved=None, draw=draw)


def refloor_final(
    *, request: FinalCadenceRequest, drawn: RetrievedFinal, body_floor: int | None,
    tracer: Tracer = NULL_TRACER,
) -> RetrievedFinal:
    """The final THE REGISTER PLAN can seat (#0417): *drawn*, or -- when the body's floor leaves it
    no whole-octave seat -- the next final of the SAME seeded walk and the SAME span that has one.

    The final is drawn before the body is planned (#0346: its span sizes the body), so the draw's
    own seatability filter reads the instrument's compass and cannot know the floor the register
    plan later gives the body. When that floor rules the drawn gesture out, the gesture is REJECTED
    and the draw walks on from the same seeded index -- the fix `cadence_gesture_render`'s assert
    names ("the gesture must be rejected and another walked to, never squeezed in under the body")
    -- and never squeezed in, reseated after, or lengthened: a final of another span would change a
    body already sized by this one. No such final is a refusal naming the floor.

    Only a final whose row has the body-floor walk is floored (`floored_compasses`) -- the landing
    frame, whose lines move as one body; the actuator voices seat each line alone (the final's own
    `line_source`, S1.0 C16) --
    and `body_floor` None (a genre with no register script) leaves the draw as it is."""
    if body_floor is None:
        return drawn
    source: LineSource = row_source(row=drawn.line_source)
    if not source.floor_walk:
        return drawn
    tonic_pc: int = key_tonic_pc(key=request.local_key)
    window: tuple[tuple[int, int], ...] = floored_compasses(
        compasses=request.compasses, body_floor=body_floor)
    if seatable_in(final=drawn, tonic_pc=tonic_pc, compasses=window, reach=request.one_body):
        return drawn
    assert request.running_subdivision is not None, (
        "a retrieved final reached the floor walk without a running subdivision -- only a running "
        "final is retrieved (draw_final_cadence)")
    walk: dict = dict(source=source, mode="major" if is_major(key=request.local_key) else "minor",
                      metre=request.metre, subdivision=request.running_subdivision, voice_count=len(drawn.lines),
                      authentic_frame=request.authentic_frame)
    walked: RetrievedFinal | None = next((
        f for f in walk_finals(
            **walk, variant=final_variant(seed=request.seed),
            widened=widens(**walk, tonic_pc=tonic_pc, compasses=request.compasses))
        if f.bars == drawn.bars
        and seatable_in(final=f, tonic_pc=tonic_pc, compasses=request.compasses, reach=request.one_body)
        and seatable_in(final=f, tonic_pc=tonic_pc, compasses=window, reach=request.one_body)), None)
    assert walked is not None, (
        f"no {drawn.bars}-bar two-voice Bach final of this walk has a whole-octave seat above the "
        f"body's floor {body_floor} (window {window}; the drawn {drawn.name} had none): the body sits "
        f"too high for any final of the span it was sized by (#0346, #0417) -- widen the finals "
        f"vocabulary, never a final squeezed under the body (L030)")
    tracer.trace_decision(
        f"L2 Close final {drawn.name} has no seat above the body floor {body_floor}: walked to "
        f"{walked.name}, the next {drawn.bars}-bar final of the same draw (#0417)")
    return walked


def final_span_bars(*, request: FinalCadenceRequest, templates_path: Path) -> int:
    """The bars the final spans -- read off the SAME draw `build_cadence_spec` builds it from."""
    return draw_final_cadence(request=request, templates_path=templates_path).bars


def appended_close_bars(*, request: FinalCadenceRequest | None, templates_path: Path) -> int:
    """The bars the close engine will append past the body: the final's span, or none for a Form
    that stamps no cadence (`request` None, the canon) -- the plan-time twin of
    `close_append.piece_total_bars`."""
    if request is None:
        return 0
    return final_span_bars(request=request, templates_path=templates_path)


def assert_final_span_agrees(*, cadences: list[CadenceSpec], request: FinalCadenceRequest | None,
                             templates_path: Path) -> None:
    """The plan-time gate: the final a model's spine appended spans exactly what the model's request
    draws, so a length narrowed by the request (`--bars`, a mined total) is the length the piece
    has. It fails for a spine that states its final's inputs a second time and states them
    differently, which is the divergence the shared draw exists to make impossible."""
    planned: int = max(cadences, key=lambda c: c.bar).bars if cadences else 0
    expected: int = appended_close_bars(request=request, templates_path=templates_path)
    assert planned == expected, (
        f"the spine appended a {planned}-bar close but the model's final_cadence_request draws a "
        f"{expected}-bar final: a length narrowed by the request would miss the piece by "
        f"{planned - expected} bar(s). Build the final from `final_cadence_request`, never from a "
        f"second statement of its inputs (#0346)")
