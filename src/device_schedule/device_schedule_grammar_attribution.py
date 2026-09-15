"""WHOSE numbers is this grammar? -- the attribution the refusal gate reads (T5, #0292).

`vm_migration.md` S5.3b settles the criterion, and it is **attribution, not age**. The shared
`figure_recipes.yaml` is current -- byte-identical to the re-run preludes mine -- and that was
never the defect. The defect is that it serves five genres it does not describe, so a dance
routed through the VM would compose on prelude numbers and, in `_overlay_path`'s own phrase,
"look mined when it is not".

So the question a gate must ask is not *how old is this file* but **whose slice, and whose
genre, produced it**. Staleness rides free as a later, separate gate off the same stamp.

**The stamp crosses as DATA.** The realizer may not import `analysis/` (A009), so promotion
copies `data/mined/<slice>/provenance.json`'s `slice.name` and `slice.genre` into the
promoted grammar's `meta:` block, and this module reads that -- exactly as the four inverse-
contract constants crossed via `common/`. Promotion is a manual, deliberate act today (there
is no promotion tool: `analysis/device/extract_type_grammars.py` writes `data/mined/`, never
`data/grammars/`), so the stamp is copied by hand and this module is what makes a missing or
wrong one loud rather than silent.

**This is NEW code, not a copy of `axis_draw/axis_artefact_load.axes_for`** (deleted 2026-09-15
with the refused planner-axis artefact). That function was half the precedent: its refusal SHAPE at brief resolution is the model, and its
no-new-brief-field principle is honoured here. But it performs no attribution check at all --
planner axes are keyed by slice alone and each genre names its own, so the per-genre
misattribution question does not arise there. Do not go looking for this logic in it.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants_root import _ROOT

GRAMMARS_DIR: Path = _ROOT / "data" / "grammars" / "device_schedule"
SHARED_FIGURE_RECIPES: Path = GRAMMARS_DIR / "figure_recipes.yaml"


@dataclass(frozen=True)
class Attribution:
    """Whose measurement a promoted grammar carries. `genre` is the load-bearing half.

    The field is named for the YAML key it mirrors (`meta.genre`), and that key holds the
    slice's OCCASION: the stamp is copied from a mine run as
    `analysis_engine --name preludes --genre prelude`, and `prelude` is an occasion in
    `legality.yaml`, not a preset filename. `describes` is where that reading is applied --
    see its docstring and vm_migration.md S5.6b D3.
    """
    slice_name: str
    genre: str


def read_attribution(path: Path) -> "Attribution | None":
    """The grammar's `meta:` stamp, or None when it carries none.

    None is NOT "fine": it means a promoted file cannot say whose numbers it holds, which is
    the state `figure_recipes.yaml` was in until T5. The caller decides what to do about it,
    because the two call sites owe different messages.
    """
    assert path.is_file(), f"grammar not found: {path}"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path}: top level must be a mapping"
    meta = data.get("meta")
    if not isinstance(meta, dict):
        return None
    slice_name = meta.get("slice")
    genre = meta.get("genre")
    if not isinstance(slice_name, str) or not isinstance(genre, str):
        return None
    return Attribution(slice_name=slice_name, genre=genre)


def describes(attribution: "Attribution | None", *, slice_name: str, occasion: str) -> bool:
    """Does this grammar describe THIS brief's slice?

    Both conjuncts, per S5.3a: the slice must match `brief.schedule_type` and the stamp's
    genre must match the brief's **occasion**. It is the second that the shared fallback
    cannot satisfy for the five genres it does not describe -- which is the whole defect.

    **The second conjunct reads the OCCASION, not `brief.genre`** (vm_migration.md S5.6b D3).
    `brief.genre` is the preset FILENAME -- `vector_resolver` sets `brief["genre"] =
    vectors.preset` -- whereas the stamp names the occasion of the mined corpus slice. The two
    coincide for every preset whose name is its own occasion, which is every VM genre shipped
    before `prelude_arch`, so this was latent rather than wrong. It stops coinciding the moment
    an occasion carries a SECOND Form: `prelude_arch` is occasion `prelude` on slice `preludes`
    and IS described by the preludes mine, while a sarabande declaring `schedule_type: preludes`
    still is not -- which is the refusal that matters.
    """
    if attribution is None:
        return False
    return attribution.slice_name == slice_name and attribution.genre == occasion


def overlay_path(*, schedule_type: str) -> Path:
    """WHICH mined overlay conditions this slice's figures: its own, else the shared fallback.

    One resolver, read by the executor AND by the refusal gate (A007): a gate that computed
    the path differently from the loader could refuse one file while another was rendered.
    A slice that has been figure-mined states `figures:` in its own grammar and that wins
    ENTIRE; a slice that has not falls back to the shared file, which is the PRELUDES slice's
    mine rather than a neutral default -- the whole of #0292.
    """
    if not schedule_type:
        return SHARED_FIGURE_RECIPES
    slice_path: Path = GRAMMARS_DIR / f"{schedule_type}.yaml"
    assert slice_path.is_file(), (
        f"device-schedule grammar not found: {slice_path} (schedule_type={schedule_type!r}); "
        f"known: {sorted(p.stem for p in GRAMMARS_DIR.glob('*.yaml'))}")
    data = yaml.safe_load(slice_path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{slice_path}: top level must be a mapping"
    return slice_path if "figures" in data else SHARED_FIGURE_RECIPES
