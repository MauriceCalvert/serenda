"""Section 7 (compose) + render integration tests: the pipeline is
deterministic per seed, fills the requested span, returns home to cadence, and
renders a non-empty .mid through the shipped figure-over-bass renderer."""

from pathlib import Path

from common.formation_binding import load_default_binding
from driver import scoring_from_formation

from chromatic.arc import planned_arc
from chromatic.compose import plan_chromatic_panel
from chromatic.constants import PANEL_BAR_LENGTH, PANEL_METRE, PANEL_TEMPO_BPM
from chromatic.cp_types import PanelResult, PanelSpec
from chromatic.panel_render import build_figuration_specs, build_grid, write_panel


def _plan(home_key: str, budget: int, seed: int) -> PanelResult:
    return plan_chromatic_panel(
        panel_spec=PanelSpec(home_key=home_key, budget=budget),
        planned=planned_arc(length=budget), seed=seed, draws=24,
    )


def check_plan_is_deterministic_per_seed() -> None:
    a = _plan("C", 10, 13)
    b = _plan("C", 10, 13)
    assert a.skeleton.regions == b.skeleton.regions
    assert a.score == b.score


def check_panel_fills_requested_span() -> None:
    for budget in (6, 8, 10, 12):
        result = _plan("C", budget, 42)
        assert len(result.skeleton.regions) == budget


def check_panel_returns_home_to_a_cadence() -> None:
    # The locked home-cadence frame: the panel ends on the home tonic.
    for key in ("C", "Am", "Eb", "G"):
        result = _plan(key, 10, 7)
        last = result.skeleton.regions[-1]
        assert last.key == key
        assert last.function == "T"


def check_panel_leaves_home_somewhere() -> None:
    # Over a batch of seeds the planner must actually modulate (it is the
    # CHROMATIC planner): at least one selected panel reaches a remote key.
    reached_remote = any(
        any(r.remoteness > 0 for r in _plan("C", 10, seed).skeleton.regions)
        for seed in (13, 42, 3331, 7)
    )
    assert reached_remote


def check_no_adjacent_verbatim_regions() -> None:
    # Regression guard: adjacent regions identical in (numeral, function, key)
    # render as verbatim bars. The dominating stasis veto must eliminate them
    # whenever the candidate pool contains a moving alternative.
    for key in ("C", "Am", "Eb", "G", "F", "D"):
        for seed in (13, 42, 3331, 7):
            regions = _plan(key, 10, seed).skeleton.regions
            keys = [(r.numeral, r.function, r.key) for r in regions]
            adjacent_dups = [i for i in range(len(keys) - 1) if keys[i] == keys[i + 1]]
            assert not adjacent_dups, (
                f"{key}/{seed}: verbatim adjacency at bars {adjacent_dups}"
            )


def check_render_writes_a_nonempty_mid(tmp_path: Path) -> None:
    result = _plan("C", 8, 13)
    mid = write_panel(
        result=result, home_key="C", scoring=scoring_from_formation(load_default_binding(voice_count=2)),
        output_dir=tmp_path, name="probe", bar_length=PANEL_BAR_LENGTH,
        metre=PANEL_METRE, tempo_bpm=PANEL_TEMPO_BPM, figure_family="arpeggio",
        humanise_profile=None, humanise_intensity=0.0,
    )
    assert mid.exists() and mid.stat().st_size > 0
    note = tmp_path / "probe.note"
    assert note.exists()
    assert len(note.read_text(encoding="ascii").splitlines()) > 1


def check_grid_and_specs_cover_every_bar() -> None:
    result = _plan("C", 10, 13)
    grid = build_grid(regions=result.skeleton.regions, bar_length=PANEL_BAR_LENGTH)
    assert len(grid.slots) == 10
    specs = build_figuration_specs(regions=result.skeleton.regions)
    assert sum(fg.bars for fg in specs) == 10
