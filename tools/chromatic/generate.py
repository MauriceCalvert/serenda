"""Driver: plan a set of chromatic fantasia panels and write them as .mid.

Run from the repo root:
    python tools/chromatic/generate.py
    python tools/chromatic/generate.py --out src/chromatic/out --draws 32

This IS the composition pipeline for the chromatic planner (not a test): it
runs all four layers (grammar -> geometry -> selector -> arc) to select the
best of K seeded candidates per panel, then renders the winner to a listenable
.mid through the shipped figure-over-bass renderer. Each .mid ships with a
.note (mechanical), a .trace (D003), and a .json provenance record (seed +
chosen derivation) so every artifact is reproducible (s10).
"""

import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

import chromatic
from common.domain import Scoring
from common.formation_binding import default_humanise_profile, load_default_binding
from driver import scoring_from_formation

from chromatic.compose import plan_chromatic_panel
from chromatic.constants import (
    CHROMATIC_CANDIDATE_DRAWS,
    PANEL_BAR_LENGTH,
    PANEL_HUMANISE_INTENSITY,
    PANEL_HUMANISE_STYLE,
    PANEL_METRE,
    PANEL_TEMPO_BPM,
)
from chromatic.cp_types import PanelResult, PanelSpec
from chromatic.arc import planned_arc
from chromatic.panel_render import write_panel

_logger: logging.Logger = logging.getLogger(__name__)

# The panel output dir belongs to the chromatic PACKAGE, so it is read off the installed
# package rather than off this script's location (which is tools/, not src/).
_HERE: Path = Path(chromatic.__file__).resolve().parent
_DEFAULT_OUT: Path = _HERE / "out"


@dataclass(frozen=True)
class _PanelJob:
    home_key: str
    budget: int
    seed: int
    figure_family: str


# A small batch spanning keys, budgets, seeds and both figure families, so the
# operator hears the planner's range. Each is deterministic in its seed.
_BATCH: tuple[_PanelJob, ...] = (
    _PanelJob(home_key="C",  budget=10, seed=13,   figure_family="arpeggio"),
    _PanelJob(home_key="C",  budget=12, seed=42,   figure_family="chromatic"),
    _PanelJob(home_key="Am", budget=10, seed=42,   figure_family="arpeggio"),
    _PanelJob(home_key="Am", budget=12, seed=3331, figure_family="chromatic"),
    _PanelJob(home_key="G",  budget=10, seed=13,   figure_family="arpeggio"),
    _PanelJob(home_key="Eb", budget=12, seed=42,   figure_family="chromatic"),
    _PanelJob(home_key="D",  budget=11, seed=3331, figure_family="arpeggio"),
    _PanelJob(home_key="F",  budget=11, seed=7,    figure_family="chromatic"),
)


def produce_panels(out_dir: Path, draws: int = CHROMATIC_CANDIDATE_DRAWS) -> list[Path]:
    """Plan and render the batch; return the written .mid paths."""
    scoring: Scoring = scoring_from_formation(load_default_binding(voice_count=2))
    # The probe composes on the default binding, so it is humanised as that binding's rows' profile.
    humanise: str = default_humanise_profile(style=PANEL_HUMANISE_STYLE)
    written: list[Path] = []
    for job in _BATCH:
        spec: PanelSpec = PanelSpec(home_key=job.home_key, budget=job.budget)
        result: PanelResult = plan_chromatic_panel(
            panel_spec=spec, planned=planned_arc(length=job.budget),
            seed=job.seed, draws=draws,
        )
        name: str = (
            f"fantasia_{job.home_key}_{job.seed}_{job.figure_family}"
        )
        mid_path: Path = write_panel(
            result=result, home_key=job.home_key, scoring=scoring,
            output_dir=out_dir, name=name, bar_length=PANEL_BAR_LENGTH,
            metre=PANEL_METRE, tempo_bpm=PANEL_TEMPO_BPM,
            figure_family=job.figure_family,
            humanise_profile=humanise,
            humanise_intensity=PANEL_HUMANISE_INTENSITY,
        )
        regions: str = " ".join(
            f"{r.numeral}/{r.key}" for r in result.skeleton.regions
        )
        print(
            f"{name}.mid  | {len(result.skeleton.regions)} bars | "
            f"score={result.score:.3f} R={result.r_term:.3f} "
            f"I={result.i_term:.3f} arc={result.arc_cost:.3f}\n    {regions}",
            file=sys.stdout,
        )
        written.append(mid_path)
    return written


def main() -> None:
    logging.basicConfig(level=logging.WARNING)
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Chromatic fantasia panel generator",
    )
    parser.add_argument("--out", type=Path, default=_DEFAULT_OUT, help="output dir")
    parser.add_argument("--draws", type=int, default=CHROMATIC_CANDIDATE_DRAWS,
                        help="candidate derivations per panel (K)")
    args: argparse.Namespace = parser.parse_args()
    written: list[Path] = produce_panels(out_dir=args.out, draws=args.draws)
    print(f"\nwrote {len(written)} .mid files to {args.out}", file=sys.stdout)


if __name__ == "__main__":
    main()
