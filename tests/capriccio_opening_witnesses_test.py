"""The free opening's witness loader and draw (planner.opening_witnesses, planner.opening_draw;
docs/Tier3_Design/toccata.md S6c.2, S6d.2)."""
from __future__ import annotations

from pathlib import Path

from fractions import Fraction

import pytest
import yaml

from planner.opening_draw import draw_opening
from planner.opening_witnesses import load_opening_witnesses, opening_witnesses_path

_REAL: str = "manualiter_toccata/t1.yaml"


def _write(tmp_path: Path, mutate) -> Path:
    doc = yaml.safe_load(opening_witnesses_path(named=_REAL, source="test").read_text(encoding="utf-8"))
    mutate(doc)
    path = tmp_path / "t1.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return path


def check_the_mined_witnesses_load() -> None:
    w = load_opening_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    assert w.free_line and w.handover and w.adagio_opening
    assert all(h.into in ("bass", "top") for h in w.handover), "an inner landing is measured, never drawn"


@pytest.mark.parametrize("named", ["../manualiter_toccata/t1.yaml", "manualiter_toccata\\t1.yaml",
                                   "manualiter_toccata//t1.yaml", "manualiter_toccata/none.yaml"])
def check_a_bad_witness_path_is_refused(named: str) -> None:
    with pytest.raises(AssertionError):
        opening_witnesses_path(named=named, source="test")


@pytest.mark.parametrize("mutate,match", [
    (lambda d: d["free_line"][0].pop("metre"), "keys"),
    (lambda d: d["free_line"][0].update(metre="4-4"), "metre"),
    (lambda d: d["handover"][0].update(start_root_degree="b6"), "chromatic root"),
    (lambda d: d["handover"][0].update(step=0), "non-zero"),
    (lambda d: d["adagio_opening"][0].update(struck_sizes=[4]), "one size"),
    (lambda d: d["adagio_opening"][0].update(inner_value="3/8"), "no note value"),
    (lambda d: d["adagio_opening"][0].update(runner_apex_at=1.5), "share"),
    (lambda d: d["adagio_opening"][0].pop("inner_value"), "keys"),
    (lambda d: d.update(extra=1), "keys"),
])
def check_a_malformed_witness_file_is_refused(tmp_path: Path, mutate, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        load_opening_witnesses(_write(tmp_path, mutate))


def check_the_draw_lands_in_the_bass_from_a_low_ending_line() -> None:
    """T1 strikes one-hand chords, so it draws bass landings only (a top landing's chord is two hands wide)."""
    for seed in range(1000, 1030):
        sweep, support = draw_opening(named=_REAL, genre="capriccio", metre=(4, 4), seed=seed)
        assert sweep.landing == "bass" and sweep.end_height < 0.5
        assert support.runner_gap_max == 18, "the runner's largest gap is the population's (58/58 attacks)"


def check_every_free_line_runs_at_the_fastest_value_its_note_count_kept() -> None:
    """His "speed up" (2026-10-07, toccata.md S6e.2): every drawn free line runs at its pool's fastest value, the 32nd,
    over proportionally fewer bars -- 913's six bars of 16ths become three of 32nds, 911's four of 32nds stay."""
    seen: dict[str, int] = {}
    for seed in range(1000, 1030):
        sweep, _support = draw_opening(named=_REAL, genre="capriccio", metre=(4, 4), seed=seed)
        assert sweep.currency == Fraction(1, 32)
        seen[sweep.witness] = sweep.bars
    assert seen.get("BWV 913/1") == 3 and seen.get("BWV 911/1") == 4, seen


def check_a_metre_no_opening_was_measured_in_is_refused() -> None:
    with pytest.raises(AssertionError, match="metre"):
        draw_opening(named=_REAL, genre="capriccio", metre=(6, 8), seed=1000)
