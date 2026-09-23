"""The solo line's plan layer (S2, cello_prelude.md S8.10): a named model piece becomes a plan.

What S2 promises, each as a check: the model is drawn among the models of the piece's mode (R5 leaves
the major ones), its metre is the piece's, its key itinerary is the key journey bar for bar in the
drawn key, the spans are its phases split at the key changes, and the rest of the architecture --
pedal runs, the dominant block, the apex and climb, the close -- is carried in the drawn key. Every
refusal ships the input it must reject (E007). The model files are the committed promotions; their
own values are proved against the mined data by tests/analysis/cello_prelude_model_test.py.

R10 TOOK THE COMPOSE PATH OFF `model_plan` and the two checks at the foot of this module are what
guard the replacement: the Form's resolve-time hooks now answer from the SYNTHESIS, and a piece's
length is the drawn archetype's own sum. `model_plan` itself is still exercised here and is still
how the analysis gates instantiate a real Bach piece -- see its module docstring.
"""
from __future__ import annotations

import copy
from dataclasses import replace

import pytest

from common.domain import ModelPlan, PlanPhase
from composition_model import get_model
from composition_model.solo_line_form_rules import load_form_rules
from composition_model.solo_line_plan import (drawn_model, model_files, model_labels, model_metre,
                                              model_plan, plan_spans)
from composition_model.solo_line_rules_draw import drawn_form
from composition_model.solo_line_synth import synthesized_plan
from composition_model.solo_line_trace import plan_lines, spans_line
from planner.key_journey_resolver import resolve_journey
from tests.solo_line_fixtures import ENGINE, MODELS

# The merged genre dict the Form's resolve-time hooks read: the slice and the engine that plans it.
_MERGED = {"plan_models": MODELS, "line_engine": ENGINE}


def _model(bwv: str) -> dict:
    """A fresh copy of one committed model file, safe to mutate into a must-reject fixture."""
    return copy.deepcopy(next(m for m in model_files(slice_name=MODELS) if m["identity"]["bwv"] == bwv))


def _plan(model: dict, home_key: str) -> ModelPlan:
    return model_plan(model=model, home_key=home_key,
                      key_path=resolve_journey(home_key, model_labels(model=model)),
                      metre=model_metre(model=model))


def check_the_key_journey_is_the_models_itinerary_in_the_drawn_key() -> None:
    """BWV 1007 in C: its G-major itinerary I 1-4, V 5-10, ii 11-12, I 13-42, moved up a fourth."""
    plan = _plan(_model("1007"), "C")
    assert [(r.first_bar, r.key) for r in plan.regions] == [(1, "C"), (5, "G"), (11, "Dm"), (13, "C")]
    assert (plan.metre, plan.bars) == ((4, 4), 42)


def check_every_pitch_moves_by_the_one_transposition() -> None:
    """BWV 1009 in F: the model's C up 5. A pedal keeps its model MIDI and gains its pitch class in the
    new key; the seat is decided later (S8.3), never here. The apex carries its BARS and no pitch at all:
    its pitch is its own chord's, inside the slice's top band (rules_layer S12.7).

    The rise is not a field on the plan -- a synthesised plan has no source tonic to have risen from
    (S6.3), so the model builder folds its own rise into the pitch classes it reads and states no
    transposition. What the plan must still show is that ONE rise moved every pitch."""
    plan = _plan(_model("1009"), "F")
    assert all(p.pitch_class == (p.model_midi + 5) % 12 for p in plan.pedals)
    assert plan.apex.bars == (48,)   # the model's own apex bar, not its G4


@pytest.mark.parametrize("bwv, home_key", [("1007", "C"), ("1007", "Bb"), ("1009", "F"), ("1009", "Eb")])
def check_the_spans_are_the_phases_split_at_the_key_changes(bwv: str, home_key: str) -> None:
    """Every phase start and every region start opens a span, nothing else does, and each span lies
    inside one phase and one region -- because a span's key is constant (FigurationSpec.from_key)."""
    plan = _plan(_model(bwv), home_key)
    spans = plan_spans(plan=plan)
    assert spans[0][0] == 1 and spans[-1][1] == plan.bars
    assert all(nxt[0] == cur[1] + 1 for cur, nxt in zip(spans, spans[1:])), "the spans tile the piece"
    assert {s[0] for s in spans} == {p.first_bar for p in plan.phases} | {r.first_bar for r in plan.regions}
    for first, last, key, phase in spans:
        (region,) = [r for r in plan.regions if r.first_bar <= first <= r.last_bar]
        assert region.key == key and last <= region.last_bar
        assert any(p.name == phase and p.first_bar <= first and last <= p.last_bar for p in plan.phases)


def check_the_dominant_block_holds_the_apex_at_its_own_end_of_the_tile() -> None:
    """The same device mirrored (S2.10): 1007's D3 ENDS each tile, 1009's G2 OPENS it."""
    for bwv, end in (("1007", "end"), ("1009", "start")):
        plan = _plan(_model(bwv), "C")
        block = plan.pedals[plan.block]
        assert block.block and block.holds_apex and block.degree == "V"
        assert block.first_bar <= plan.apex.bars[0] <= block.last_bar
        assert plan.block_tile_end == end


def check_the_close_ends_the_piece_on_the_models_final_spacing() -> None:
    assert _plan(_model("1007"), "C").close.final_intervals == (16, 24)
    assert _plan(_model("1009"), "F").close.final_intervals == (7, 16, 24)


def check_the_form_takes_its_metre_and_keys_from_the_synthesis() -> None:
    """R10's DETERMINISM GATE (S6.1). A piece's architecture is derived five separate times -- twice
    above the Form and three times inside it -- and the five agree only because every draw behind
    them is a pure, memoized function of `(slice, seed, mode)`. At resolve time the Form now states
    the SYNTHESIS's metre and itinerary; before the wiring it stated a named Bach piece's."""
    form = get_model("solo_line")
    attested = load_form_rules(slice_name=MODELS).metre
    for seed in range(1000, 1012):
        synth = synthesized_plan(slice_name=MODELS, seed=seed, mode="major")
        assert form.pinned_metre(merged=_MERGED, seed=seed, mode="major") == synth.metre
        assert synth.metre in attested, f"seed {seed}: {synth.metre} is not a metre the family wrote"
        assert form.journey_labels(
            merged=_MERGED, mode_key="major", tonic="I", dominant_label="V", answer_interval=5,
            seed=seed, scope="short") == list(synth.itinerary), "scope must not truncate a journey"


def check_the_length_is_the_drawn_archetypes_own_sum() -> None:
    """S9.3: an archetype scales by ADDING phases at its own phase length, so a piece's length is
    the sum of the phases drawn and never a quantity drawn first. `body_bars` and the plan cannot
    disagree about it because ONE memoized draw answers both."""
    for seed in range(1000, 1012):
        archetype, layout = drawn_form(slice_name=MODELS, seed=seed)
        assert layout.bars == sum(p.last_bar - p.first_bar + 1 for p in layout.phases)
        assert drawn_form(slice_name=MODELS, seed=seed)[1] is layout, "the form draw is memoized"
        assert archetype.phase_count[0] <= len(layout.phases) <= archetype.phase_count[1]


def check_every_other_form_pins_no_metre() -> None:
    """The hook is inert off the solo line, so every other genre keeps its palette draw."""
    for name in ("imitative", "periodic", "device_schedule", "prelude_arch", "canon", "canon_engine"):
        assert get_model(name).pinned_metre(merged={}, seed=1000, mode="major") is None


def check_the_trace_states_the_plan() -> None:
    plan = _plan(_model("1007"), "C")
    lines = plan_lines(plan=plan)
    assert "L1 Model keys: I C 1-4 | V G 5-10 | ii Dm 11-12 | I C 13-42" in lines
    assert "L1 Model block: V=G 37-41 pedal block apex, its pedal at the tile's end" in lines
    assert spans_line(spans=plan_spans(plan=plan)).startswith(
        "L1 Spans: 1-4 C tonic_pedal_head | 5 G tonic_pedal_head | 6-9 G spin_in_V")


def check_the_plan_carries_the_models_bass() -> None:
    """S8.13: each chain keeps the class of its bass, a sequence names none, and the model's own count of
    its free anchors' members rides on the plan for the anchor chain."""
    plan = _plan(_model("1009"), "F")
    assert [d.bass for d in plan.devices if d.kind == "chain"] == [
        "root", "held_pedal", "inversion_stepwise", "inversion_stepwise", "root"]
    assert all(d.bass is None for d in plan.devices if d.kind == "sequence")
    assert dict(plan.bass.members) == {"root": 20, "third": 3, "fifth": 2, "seventh": 2}
    devices = next(line for line in plan_lines(plan=plan) if line.startswith("L1 Model devices"))
    assert "chain falling_fifth 9-13 bass root" in devices and "sequence rising_fifth+falling_fifth 1-6 |" in devices


# --- refusals: each ships the input it must reject ---------------------------------------------


@pytest.mark.parametrize("mutate, message", [
    (lambda m: m["chains"]["hand"]["rows"][0].update(bass="walking"), "only a chain names one"),
    (lambda m: m["chains"]["hand"]["rows"][0].pop("bass"), "no `bass`"),
    (lambda m: m.pop("bass"), "no `bass`"),
    (lambda m: m["bass"]["members"].pop("seventh"), "must count each of"),
])
def check_a_malformed_model_bass_block_refuses(mutate, message: str) -> None:
    model = _model("1009")
    mutate(model)
    with pytest.raises(AssertionError, match=message):
        _plan(model, "F")


def check_a_minor_piece_refuses_until_its_model_is_built() -> None:
    """Ruling R5: the 1008 minor model waits for an ear pass, so a minor piece has nothing to follow."""
    with pytest.raises(AssertionError, match="no minor model"):
        drawn_model(slice_name=MODELS, seed=1000, mode="minor")


def check_a_key_path_off_the_models_itinerary_refuses() -> None:
    """A brief `key_journey` would route around the model: the plan refuses it."""
    model = _model("1007")
    with pytest.raises(AssertionError, match="not the model's itinerary"):
        model_plan(model=model, home_key="C", key_path=["C", "G", "C", "C"], metre=(4, 4))


def check_a_metre_off_the_models_refuses() -> None:
    with pytest.raises(AssertionError, match="but the model is in"):
        model_plan(model=_model("1007"), home_key="C", key_path=["C", "G", "Dm", "C"], metre=(3, 4))


@pytest.mark.parametrize("mutate, message", [
    (lambda m: m["pedals"]["rows"][0].update(harmony="held"), "pedal harmony"),
    (lambda m: m["pedals"]["rows"][0].update(pitch="H2"), "not a pitch name"),
    (lambda m: m["pedals"]["rows"][0].update(first_bar=True), "must be int"),
    (lambda m: m["pedals"]["dominant_block"].update(pitch="E3"), "disagrees with pedal row"),
    (lambda m: m["identity"].update(home_mode="minor"), "home_mode disagrees"),
    (lambda m: m["close"]["final_chord"].update(at="41:1"), "must end the piece"),
    (lambda m: m["phases"]["rows"][1].update(first_bar=7), "must tile bars"),
    (lambda m: m["arch"]["rows"].pop(), "must tile bars"),
])
def check_a_malformed_model_file_refuses(mutate, message: str) -> None:
    model = _model("1007")
    mutate(model)
    with pytest.raises(AssertionError, match=message):
        _plan(model, "C")


def check_an_anacrusis_marker_is_not_a_metre() -> None:
    model = _model("1009")
    model["identity"]["metre"] = "1/4"
    with pytest.raises(AssertionError, match="not a composing metre"):
        model_metre(model=model)


def check_a_phase_covering_no_arch_type_refuses() -> None:
    with pytest.raises(AssertionError, match="covers no arch type"):
        replace(_plan(_model("1007"), "C").phases[0], arch=())
    with pytest.raises(AssertionError, match="not a 1-based inclusive range"):
        PlanPhase(name="x", first_bar=5, last_bar=4, arch=("opening",))
