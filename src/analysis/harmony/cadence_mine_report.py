"""Hand-rolled YAML rendering of the mined interior-cadence vocabulary (never yaml.dump).

Split out of `tools/mine_prelude_cadence.py` (M008): the CLI reads + aggregates, this renders.
`render` takes the already-aggregated result so it stays pure and small.
"""
from __future__ import annotations

from analysis.harmony.cadence_mine import CADENCE_TYPES
from analysis.io.paths import mined_dir

_OUT_NAME: str = "prelude_interior_cadence.yaml"
_TOP_AREAS: int = 12


def render(*, result: dict, agg: dict) -> str:
    """The whole YAML document as a string, from the mined `result` and its aggregate `agg`."""
    lines = (
        _render_head(result=result, stamp=result["stamp"])
        + _render_stats(agg=agg)
        + _render_movements(pm=result["per_movement"])
    )
    return "\n".join(lines) + "\n"


def _render_head(*, result: dict, stamp: dict) -> list[str]:
    return [
        f"# {mined_dir(result['slice_name'])}/{_OUT_NAME}".replace("\\", "/"),
        "# The INTERIOR-CADENCE vocabulary of the Bach prelude slice, for the interior-cadence",
        "# confirmation design (docs/Tier3_Design/interior_cadence_confirmation.md S5).",
        "# Regenerable:",
        f"#   python tools/mine_prelude_cadence.py --slice {result['slice_name']}",
        "#",
        "# LOWER BOUND. The `degree-arrival` detector under-fires on ELIDED interior cadences",
        "# (~0 in the two-part inventions despite their known midpoint cadence), so these counts",
        "# characterise the SHAPE of Bach's interior confirmation (what type, which area), never",
        "# an absolute per-arrival RATE. Only tCadence.is_final = 0 rows; confidence >= "
        f"{result['confidence_floor']}.",
        "# area tokens are HOME-RELATIVE romans (home = the first key area), cased by mode.",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "population:",
        f"  slice:                {result['slice_name']}",
        f"  works_in_slice:       {result['n_works']}",
        f"  mined:                {len(result['per_movement'])}",
        f"  skipped:              {len(result['skipped'])}",
        f"  interior_cadences:    {agg_total(result)}",
        "skipped_movements:" + (" []" if not result["skipped"] else ""),
        *(f"  - {{work: \"{work}\", reason: \"{reason}\"}}"
          for work, reason in result["skipped"]),
    ]


def agg_total(result: dict) -> int:
    """Total interior cadences mined -- read off the per-movement lists so head and body agree."""
    return sum(len(cadences) for _work, cadences in result["per_movement"])


def _render_stats(*, agg: dict) -> list[str]:
    n: int = agg["n_cadences"]
    pp: dict = agg["per_piece"]
    out: list[str] = [
        "# how many interior cadences one prelude carries (the confirmation DENSITY -- sets the",
        "# budget). zero_pieces = preludes the corpus states no interior cadence for at all.",
        "per_piece_count:",
        f"  median_low: {pp['median_low']}   mean: {pp['mean']:.2f}   "
        f"range: [{pp['min']}, {pp['max']}]   zero_pieces: {pp['zero_pieces']}",
        "# cadence TYPE mix (the EVASION vocabulary -- IAC/HC dominate, PAC is the minority).",
        "type_distribution:",
    ]
    for ctype in CADENCE_TYPES:
        c: int = agg["type_counts"].get(ctype, 0)
        out.append(f"  {ctype + ':':11} {{count: {c}, share: {c / n:.4f}}}")
    out += ["# cadential STRENGTH (1-5) of the interior cadences.", "strength_distribution:"]
    for strength, c in sorted(agg["strength_counts"].items()):
        out.append(f"  {strength}: {{count: {c}, share: {c / n:.4f}}}")
    out += ["# which HOME-RELATIVE area earns an interior cadence (cadence-weighted, a lower",
            "# bound -- see header). This is WHERE Bach confirms beyond tonic/dominant.",
            "confirmed_area:"]
    for token, c in agg["token_counts"].most_common(_TOP_AREAS):
        out.append(f'  "{token}": {{count: {c}, share: {c / n:.4f}}}')
    out += ["# the TYPE mix per area (grade: is the dominant confirmed harder than the mediant?).",
            "type_by_area:"]
    for token, _c in agg["token_counts"].most_common(_TOP_AREAS):
        body = ", ".join(f'"{t}": {cnt}'
                         for t, cnt in agg["type_by_token"][token].most_common())
        out.append(f'  "{token}": {{{body}}}')
    return out


def _render_movements(*, pm: list[tuple[str, list[tuple[int, str, int, str]]]]) -> list[str]:
    out: list[str] = [
        "# every mined prelude: its interior cadences as [bar, type, strength, home_area].",
        "preludes:",
    ]
    for work, cadences in sorted(pm, key=lambda r: r[0]):
        listed = ", ".join(f'[{bar}, {ctype}, {strength}, "{token}"]'
                           for bar, ctype, strength, token in cadences)
        out.append(f'  "{work}": [{listed}]')
    return out
