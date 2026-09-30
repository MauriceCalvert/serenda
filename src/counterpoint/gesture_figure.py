# Duration convention: whole-note units; a currency DENOMINATOR d means the note value 1/d.

"""Mined figure currencies and run-length bands (data/mined/inventions/figure_recipes.yaml).

The spin operators draw their note VALUE (currency) and RUN LENGTH from the mined figure
distributions rather than fixed constants (sg_engaging_subjects_solution.md section 4.2). Only
`currency` is a mined pick-from distribution (#0293); the shape fields under `evidence` are
classifier diagnostics, never sampled -- except `notes_per_run`, the figure's corpus run length,
which bounds how long one run of the figure lasts. A low-n figure records `currency_censored`
instead of `currency`; both are read. No fallback: a figure missing what a caller needs throws.

`CLASS_FIGURE` names the figure a head class spins in. It is public because two composers read it: the
canons' (gesture_compose) and the library's restatement operations (subject_quality_first.md P5).
"""
from functools import lru_cache

import yaml

from common.constants import MINED_DIR
from counterpoint.gesture_source import ARPEGGIO, HAMMER, NEIGHBOUR, OCTAVE_FRAME, RESOLVED_LEAP, SCALE

_RECIPES = MINED_DIR / "inventions" / "figure_recipes.yaml"
# head class -> the mined spin figure whose currency the tail draws (F.scale 16ths, F.arpeggio
# 8ths, V.neighbour 16ths) -- so a triadic head spins in 8ths, a scalar one in 16ths.
CLASS_FIGURE: dict[str, str] = {
    SCALE: "F.scale", RESOLVED_LEAP: "F.scale", NEIGHBOUR: "V.neighbour",
    HAMMER: "V.neighbour", ARPEGGIO: "F.arpeggio", OCTAVE_FRAME: "F.arpeggio",
}


@lru_cache(maxsize=1)
def _figures() -> dict:
    assert _RECIPES.is_file(), f"missing {_RECIPES}; run tools/analysis/mine_figure_recipes.py"
    doc = yaml.safe_load(_RECIPES.read_text(encoding="utf-8"))
    figs = doc.get("figures")
    assert figs, f"{_RECIPES} has no figures section; regenerate it"
    return figs


def currency(figure: str) -> dict[int, float]:
    """Note-value share of a figure as {denominator: fraction} (16 == a 1/16 note), normalised.
    Reads `currency`, or `currency_censored` for a low-n figure."""
    figs = _figures()
    assert figure in figs, f"no mined figure {figure!r} in {_RECIPES}"
    # a bare `currency` is top-level; a low-n figure records `currency_censored` under `evidence`.
    dist = figs[figure].get("currency") or figs[figure].get("evidence", {}).get("currency_censored")
    assert dist, f"figure {figure!r} records no currency in {_RECIPES}"
    total = sum(dist.values())
    return {int(d): weight / total for d, weight in dist.items()}


def run_band(figure: str) -> tuple[int, int]:
    """The figure's notes-per-run band (lo, hi) -- the corpus length of one run of the figure
    (evidence.classifier_diagnostics.notes_per_run). Throws if the figure records none."""
    figs = _figures()
    assert figure in figs, f"no mined figure {figure!r} in {_RECIPES}"
    band = figs[figure].get("evidence", {}).get("classifier_diagnostics", {}).get("notes_per_run")
    assert band, f"figure {figure!r} records no notes_per_run band in {_RECIPES}"
    return (int(band[0]), int(band[-1]))
