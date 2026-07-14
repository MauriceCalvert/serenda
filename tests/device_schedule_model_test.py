"""DeviceScheduleModel composes end-to-end (operator 2026-07-14).

Each device gets a complete distinct realisation through the real pipeline (brief -> resolve ->
walk -> tile -> per-device spans -> grid -> render), gate-clean and deterministic. Repeated
spins differ (the descending-fifths cursor), and a plan with D.modulate travels. The per-device
NOTE signatures are asserted by the round-trip test (device_schedule_roundtrip_test.py).
"""
from driver import compose

from composition_model import MODELS, get_model
from composition_model.device_schedule_model import _key_journey, _prog, _tile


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
    figs = sorted(_compose().plan.figurations, key=lambda f: f.start_bar)
    assert len(figs) >= 2, "a schedule prelude should have multiple sections"
    for a, b in zip(figs, figs[1:]):
        assert b.start_bar == a.start_bar + a.bars, f"gap/overlap at bar {a.start_bar}->{b.start_bar}"


def check_repeated_spins_differ():
    # seed 1000's plan revisits sequence.down; the continuous fifths cursor must give the two
    # spins different harmony (no literal repeat) even though both sit in the home key.
    spins = [f for f in sorted(_compose().plan.figurations, key=lambda f: f.start_bar)
             if f.figure_family == "spun_gesture"]
    assert len(spins) >= 2, "seed 1000 should spin at least twice"
    assert len({f.progression for f in spins}) == len(spins), \
        f"two spins share a progression -> literal repeat: {[f.progression for f in spins]}"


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
    free = list(range(1, 20))
    placed = _tile(free_bars=free, devices=["D.sequence.down", "D.trade", "D.pedal"])
    covered = [b for (s, n, _d) in placed for b in range(s, s + n)]
    assert covered == free, f"tiling must cover exactly the free bars once, got {covered}"


def check_key_journey_steps_at_modulate():
    from common.domain import CadenceSpec
    blocks = [(1, 4, "D.sequence.down"), (5, 4, "D.modulate"), (9, 3, "D.pedal")]
    cad = [CadenceSpec(bar=13, cadence_type="PAC", local_key="C", suspension=None, bars=2,
                       octaves={}, template="", slot="final", strength="s5", tells=())]
    j = _key_journey(blocks=blocks, home="C", cadences=cad)
    keys = [k for _b, k in j]
    assert keys[0] == "C" and "G" in keys and keys[-1] == "C", f"journey must C -> G -> home, got {j}"


def check_prog_advances_cursor():
    cur = [0]
    a = _prog(3, cur)
    b = _prog(3, cur)
    assert cur[0] == 6 and a != b, f"cursor must advance so successive spans differ: {a} {b}"
