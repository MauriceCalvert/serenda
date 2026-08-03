"""DeviceScheduleModel composes end-to-end (operator 2026-07-14).

Each device gets a complete distinct realisation through the real pipeline (brief -> resolve ->
walk -> tile -> per-device spans -> grid -> render), gate-clean and deterministic. Repeated
spins differ (the descending-fifths cursor), and a plan with D.modulate travels. The per-device
NOTE signatures are asserted by the round-trip test (device_schedule_roundtrip_test.py).
"""
from driver import compose

from composition_model import MODELS, get_model
from composition_model.device_schedule_geometry import key_journey, tile


def _compose(genre: str = "prelude_fortspinnung", seed: int = 1000, home_key: str = "C"):
    return compose(
        brief_dict={"genre": genre, "seed": seed, "home_key": home_key},
        output_dir=None, total_bars=None, trace=False, humanise_profile=None,
    )


def check_model_registered():
    assert "device_schedule" in MODELS
    assert get_model("device_schedule").name == "device_schedule"


def check_composes_gate_clean():
    result = _compose()
    assert result.notes, "produced no notes"
    errors = [f for f in result.faults if f.severity == "error"]
    assert not errors, f"gate errors: {[f.detail for f in errors]}"


def check_all_five_types_compose():
    for genre in ("prelude_fortspinnung", "prelude_imitative", "prelude_solo",
                  "prelude_cadential", "prelude_figural"):
        result = _compose(genre=genre)
        errors = [f for f in result.faults if f.severity == "error"]
        assert result.notes and not errors, f"{genre}: {[f.detail for f in errors]}"


def check_form_is_sectional_and_tiles_contiguously():
    # the figuration spans tile without overlap; the ONLY gap between consecutive spans is the
    # final cadence bars (the V->I arrival is the ending; no figuration follows it).
    result = _compose()
    figs = sorted(result.plan.figurations, key=lambda f: f.start_bar)
    assert len(figs) >= 2, "a schedule prelude should have multiple spans"
    cad_bars = {b for c in result.plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    for a, b in zip(figs, figs[1:]):
        gap = set(range(a.start_bar + a.bars, b.start_bar))
        assert gap <= cad_bars, f"unexpected gap {sorted(gap)} between figs at {a.start_bar}->{b.start_bar}"


# `check_repeated_spins_differ` stood here and is DELETED (2026-08-03), not relaxed. It asserted
# that every spin carries a globally unique `(progression, develop)` -- a SPEC-LEVEL PROXY for "no
# two spins render identically", written when the shared fifths cursor was the only thing making
# successive spans differ and a piece had four or five spins.
#
# Both halves of it are now false. The count: a 33-bar ground device cut into 1-2 bar exchanges
# gives twenty-odd spins over seven diatonic degrees, so uniqueness fails by pigeonhole before any
# defect does. And the proxy: two 2-bar spans thirty bars apart sharing roots `(6, 7)` do NOT
# render identically -- the figure is seated per bar from the planner's register trajectory and
# the cell's rotation phase differs, neither of which is in the tuple. Measured on
# prelude_fortspinnung C/1000, four such tuples recur while the piece checker reports no repeat.
#
# The property itself is not lost, and is enforced where it belongs: `checker.repetition` in hard
# mode (an identical note-set 3+ times in a row is an ERROR, `piece_checker._check_literal_repeats`)
# reads the NOTES rather than a spec tuple, and `check_composes_gate_clean` above asserts the piece
# raises no such error. `check_successive_spans_get_different_harmony` keeps the harmonic half.


def check_modulate_seed_travels():
    # seed 1001's plan contains D.modulate -> the piece must reach a second key.
    figs = _compose(seed=1001).plan.figurations
    assert len({f.from_key for f in figs}) >= 2, "a plan with D.modulate must change key"


def check_deterministic():
    assert _compose().notes == _compose().notes


def check_length_is_emergent_and_credible():
    n_bars = max(f.start_bar + f.bars - 1 for f in _compose().plan.figurations)
    assert 8 <= n_bars <= 60, f"emergent length {n_bars} outside the credible prelude band"


# --- pure helpers -------------------------------------------------------------------------

def check_tile_covers_exactly_the_free_bars():
    from composition_model.device_schedule_geometry import recipes
    free = list(range(1, 20))
    placed = tile(free_bars=free, devices=["D.sequence.down", "D.trade", "D.pedal"],
                  bars_of=recipes().span_bars)
    covered = [b for (s, n, _d) in placed for b in range(s, s + n)]
    assert covered == free, f"tiling must cover exactly the free bars once, got {covered}"


def check_key_journey_steps_at_modulate():
    from common.domain import CadenceSpec
    blocks = [(1, 4, "D.sequence.down"), (5, 4, "D.modulate"), (9, 3, "D.pedal")]
    cad = [CadenceSpec(bar=13, cadence_type="PAC", local_key="C", suspension=None, bars=2,
                       octaves={}, template="", slot="final", strength="s5", tells=())]
    j = key_journey(blocks=blocks, home="C", cadences=cad)
    keys = [k for _b, k in j]
    assert keys[0] == "C" and "G" in keys and keys[-1] == "C", f"journey must C -> G -> home, got {j}"


def check_total_bars_is_sum_of_span_bars():
    # length is EMERGENT: total bars == sum of each walked device's span (S1.2) PLUS the one
    # model-authored framing bar (the opening head), floored. The piece ends on the walk's final
    # PAC -- there is no trailing tag. The span read here is `span_bars_of`, the SAME resolver the
    # model uses -- the slice's own mined length where it has one, else the shared base recipe --
    # so this falsifies any path where length ignores the spans, the intro bar, or a slice's mine.
    from composition_model.device_schedule_geometry import (
        INTRO_BARS, plan_devices, span_bars_of)
    from composition_model.device_schedule_model import _MIN_TOTAL_BARS
    r = _compose()
    model = get_model("device_schedule")
    chain = plan_devices(brief=r.brief)
    bars_of = span_bars_of(brief=r.brief)
    expected = max(_MIN_TOTAL_BARS + INTRO_BARS,
                   sum(bars_of(d) for d in chain) + INTRO_BARS)
    assert model.resolve_total_bars(brief=r.brief, requested=None) == expected


def check_R_is_the_length_knob():
    # R is the SOLE length knob: over many seeds the mean length at a low R is strictly less than
    # at a high R (falsifies any path where length ignores R).
    import dataclasses
    model = get_model("device_schedule")
    base = _compose().brief

    def mean_len(r):
        return sum(model.resolve_total_bars(
            brief=dataclasses.replace(base, seed=s, schedule_r=r), requested=None,
        ) for s in range(1000, 1040)) / 40

    assert mean_len(0.3) < mean_len(0.95), "R must drive length: low R must be shorter than high R"


def check_successive_spans_get_different_harmony():
    """The contract the fifths cursor used to carry, restated for what replaced it.

    `next_progression` advanced a shared `_FIFTHS_CYCLE` cursor so successive spans got a
    different harmonic PHASE -- no literal repeat. That cursor is gone (harmonic_grammar_campaign
    step 3): the body's roots are planned once for the whole walk and sliced per device, so
    successive spans differ because the walk moved on, not because a phase counter did.

    Asked of spans of TWO BARS OR MORE, which is where the question has content. It used to be
    asked of every adjacent pair, and that stopped discriminating when the carrier-swap escalation
    began cutting the second half of a trade block into ONE-bar exchanges: two adjacent one-bar
    spans sharing `(1,)` is the tonic held for two bars, the most ordinary thing in music, and a
    check that forbids it forbids prolongation rather than repetition. At two bars and up an
    identical slice really does mean the harmony did not move between the spans, which is the
    regression named above.

    Falsifiable: a regression to a tiled constant (the old `_tiled(_SPIN_STATIONS, n)` shape)
    makes every multi-bar slice identical and fails on the first pair."""
    r = _compose()
    spans = [f for f in sorted(r.plan.figurations, key=lambda s: s.start_bar)
             if f.spun_cell is not None]
    assert len(spans) >= 3, f"need several spun spans to test, got {len(spans)}"
    repeats = [(a.start_bar, b.start_bar, a.progression)
               for a, b in zip(spans, spans[1:])
               if len(a.progression) >= 2
               and a.progression == b.progression]
    assert not repeats, (
        f"adjacent multi-bar spun spans repeat their progression verbatim: {repeats}. Successive "
        f"spans must get different harmony -- that is what the fifths cursor bought and what the "
        f"planned walk must keep.")
