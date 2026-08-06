"""The artefact's top-level parse: validation rules 1-3 and the span dispatch (S6.2).

One layer above the two rule modules and importing all three (S6.2a). Every failure
names *source* and the legal shape: external YAML is assumed faulty, and a message that
does not make the fix obvious is a defect in itself.
"""
from axis_draw.axis_artefact import PlannerAxes, parse_corpus_stamp
from axis_draw.axis_artefact_axes import parse_axes, parse_movements, parse_multipliers
from axis_draw.axis_artefact_stats import parse_stats
from common.constants import BAR_CONTEXTS

_TOP_KEYS: frozenset[str] = frozenset({
    "meta", "axes", "movements", "context_multipliers", "autocorrelation", "within_sd",
})
_META_KEYS: frozenset[str] = frozenset({"slice", "population", "corpus"})


def parse_planner_axes(*, data: object, source: str) -> PlannerAxes:
    """Pure parse+validate of a loaded planner-axes mapping (no filesystem).

    Rule 1's key set is EXACT: an unknown top-level span is rejected, not absorbed -- a
    misspelled span would otherwise make the file look mined when it is not. It also
    rejects `close_length`, which is corpus-wide and lives in close_shape.yaml, so a
    stale per-slice copy cannot creep back.
    """
    assert isinstance(data, dict), f"{source}: planner axes must be a mapping"
    assert set(data) == _TOP_KEYS, (
        f"{source}: unknown or missing top-level span(s) {sorted(set(data) ^ _TOP_KEYS)}; "
        f"legal set is exactly {sorted(_TOP_KEYS)}")
    meta = data["meta"]
    assert isinstance(meta, dict) and _META_KEYS <= set(meta), (
        f"{source}: meta needs {sorted(_META_KEYS)}, have "
        f"{sorted(meta) if isinstance(meta, dict) else type(meta).__name__}")
    for span in ("axes", "movements", "context_multipliers", "autocorrelation", "within_sd"):
        assert data[span], f"{source}: span {span!r} is empty"
    axes = parse_axes(raw=data["axes"], source=source)
    slice_name = str(meta["slice"])
    movements = parse_movements(raw=data["movements"], axes=axes, slice_name=slice_name,
                                source=source)
    population = int(meta["population"])
    autocorrelation, within_sd = parse_stats(
        data=data, axes=axes, movements=movements, population=population,
        slice_name=slice_name, source=source)
    return PlannerAxes(
        slice_name=slice_name, population=population,
        corpus=parse_corpus_stamp(raw=meta["corpus"], source=source), axes=axes,
        movements=movements,
        context_multipliers=parse_multipliers(raw=data["context_multipliers"],
                                              contexts=BAR_CONTEXTS, source=source),
        autocorrelation=autocorrelation, within_sd=within_sd)
