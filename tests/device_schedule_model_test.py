"""DeviceScheduleModel composes end-to-end (operator 2026-07-14).

The mined device schedule drives a TRAVELING sectional prelude through the real pipeline
(brief -> resolve -> walk -> tile -> grid -> render), gate-clean, deterministic, with NO literal
repeat: a device revisited in a new key renders differently. Plus the pure tiling helpers.
"""
from driver import compose

from composition_model import MODELS, get_model
from composition_model.device_schedule_model import _split_by_key, _tile


def _compose(seed: int = 1000, home_key: str = "C"):
    return compose(
        brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": home_key},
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


def check_form_is_sectional_and_tiles_contiguously():
    figs = sorted(_compose().plan.figurations, key=lambda f: f.start_bar)
    assert len(figs) >= 2, "a schedule prelude should have multiple sections"
    for a, b in zip(figs, figs[1:]):
        assert b.start_bar == a.start_bar + a.bars, f"gap/overlap at bar {a.start_bar}->{b.start_bar}"


def check_piece_travels_with_no_literal_repeat():
    figs = sorted(_compose().plan.figurations, key=lambda f: f.start_bar)
    assert len({f.from_key for f in figs}) >= 2, "the piece must travel (modulate), not sit in one key"
    signatures = [(f.figure_family, f.bars, f.from_key, f.progression) for f in figs]
    assert len(signatures) == len(set(signatures)), (
        f"two spans share a signature -> identical realisation (literal repeat): {signatures}"
    )


def check_deterministic():
    assert _compose().notes == _compose().notes


def check_length_is_emergent_and_credible():
    figs = _compose().plan.figurations
    n_bars = max(f.start_bar + f.bars - 1 for f in figs)
    assert 8 <= n_bars <= 60, f"emergent length {n_bars} outside the credible prelude band"


# --- pure tiling helpers ------------------------------------------------------------------

def check_tile_covers_exactly_the_free_bars():
    free = list(range(1, 20))
    placed = _tile(free_bars=free, devices=["D.sequence.down", "D.trade", "D.pedal"])
    covered = [b for (s, n, _d) in placed for b in range(s, s + n)]
    assert covered == free, f"tiling must cover exactly the free bars once, got {covered}"


def check_split_by_key_breaks_at_boundary():
    runs = _split_by_key(start_bar=1, bars=8, key_journey=[(1, "C"), (5, "G")])
    assert len(runs) == 2, f"expected two single-key runs, got {runs}"
    assert runs[0][0] == "C" and runs[-1][0] == "G"
    assert sum(b for (_k, _s, b) in runs) == 8
    assert runs[0][1] == 1 and runs[-1][1] + runs[-1][2] - 1 == 8   # contiguous, covers 1..8
