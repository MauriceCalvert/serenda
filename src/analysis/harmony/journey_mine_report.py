"""Hand-rolled YAML rendering of the mined prelude-journey vocabulary (S10.2 -- never yaml.dump).

Split out of tools/research/mine_prelude_journey.py (M008): the CLI reads + aggregates, this renders. `render`
takes the already-aggregated result so it stays pure and small; the three section helpers keep each
under the statement cap.
"""
from __future__ import annotations

from analysis.harmony.journey_mine import STATIONS

_OUT_NAME: str = "prelude_journey.yaml"
# How many of each ranked table to write; the full per-movement itineraries follow the summaries.
_TOP: int = 12


def render(*, result: dict, agg: dict) -> str:
    """The whole YAML document as a string, from the mined `result` and its aggregate `agg`."""
    lines = (
        _render_head(result=result, agg=agg, stamp=result["stamp"])
        + _render_approach(agg=agg)
        + _render_stats(agg=agg)
        + _render_preludes(pm=result["per_movement"])
    )
    return "\n".join(lines) + "\n"


def _render_head(*, result: dict, agg: dict, stamp: dict) -> list[str]:
    pm = result["per_movement"]
    size = agg["size"]
    head: list[str] = [
        # REPO-RELATIVE, never the writing checkout's absolute path: a pointer into
        # someone else's filesystem points nowhere (analysis.io.mined_report).
        f"# data/mined/{result['slice_name']}/{_OUT_NAME}",
        "# The HARMONIC JOURNEY vocabulary of the Bach prelude slice, for the planned-journey",
        "# spine (docs/Tier3_Design/harmonic_journey_spine.md S6.1/S6.2). Regenerable:",
        f"#   python tools/research/mine_prelude_journey.py --slice {result['slice_name']}",
        "#",
        "# key_area tokens are HOME-RELATIVE romans (home = the FIRST key area), cased by the",
        "# area's own mode; consecutive duplicates run-length-collapsed with bars summed.",
        "# station proportions are fractions of whole-note harmonic time = bar-proportions.",
        "# 'typical' = statistics.median_low throughout (a real sample member).",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "population:",
        f"  slice:            {result['slice_name']}",
        f"  works_in_slice:   {result['n_works']}",
        f"  mined:            {len(pm)}",
        f"  skipped:          {len(result['skipped'])}",
    ]
    head.append("skipped_movements:" + (" []" if not result["skipped"] else ""))
    for work, reason in result["skipped"]:
        head.append(f"  - {{work: \"{work}\", reason: \"{reason}\"}}")
    head += [
        "size:",
        f"  key_areas_per_prelude_median_low: {size['n_areas_rle_median_low']}   "
        f"# collapsed itinerary length",
        f"  key_areas_per_prelude_range:      [{size['n_areas_rle_min']}, "
        f"{size['n_areas_rle_max']}]",
        f"  raw_tKeyArea_rows_median_low:     {size['n_areas_raw_median_low']}",
        f"  bars_per_area_median_low:         {size['bars_per_area_median_low']}",
        f"  bars_per_area_range:              [{size['bars_per_area_min']}, "
        f"{size['bars_per_area_max']}]",
    ]
    return head


def _render_approach(*, agg: dict) -> list[str]:
    """How each key-area arrival is approached (`analysis.harmony.journey_approach`): of the chords before an
    arrival, how many stand on the incoming dominant's root, and how many are its APPLIED dominant."""
    arrivals, dominant_root, applied = agg["approach"]
    assert arrivals > 0, "no key-area arrival in the slice: the approach shares would divide by zero"
    return [
        "# the chord BEFORE each key-area arrival (harmonic_journey_spine.md S9): on the incoming",
        "# dominant's root, and the incoming key's APPLIED dominant (a pitch class foreign to the",
        "# outgoing key: a raised third, a seventh). An arrival is a local_key change in tHarmony.",
        "arrival_approach:",
        f"  arrivals:       {arrivals}",
        f"  dominant_root:  {{n: {dominant_root}, share: {dominant_root / arrivals:.4f}}}",
        f"  applied:        {{n: {applied}, share: {applied / arrivals:.4f}}}",
    ]


def _render_stats(*, agg: dict) -> list[str]:
    out: list[str] = [
        "# fraction of harmonic time per station-type, across the mined preludes.",
        "station_proportions:",
    ]
    for station in STATIONS:
        st = agg["prop_stats"][station]
        out.append(
            f"  {station + ':':15} {{median_low: {st['median_low']:.4f}, "
            f"mean: {st['mean']:.4f}, p10: {st['p10']:.4f}, p90: {st['p90']:.4f}}}")
    out += ["# local degree each station-type opens on (count of stations), top forms.",
            "station_degrees:"]
    for station in STATIONS:
        top = agg["station_degrees"][station].most_common(6)
        body = ", ".join(f'"{tok}": {cnt}' for tok, cnt in top)  # quote: sharp romans (#vii) break flow YAML
        out.append(f"  {station + ':':15} {{{body}}}")
    out += ["# bars-weighted dwell per home-relative key-area token (does it visit ii/iv?).",
            "key_area_dwell_bars:"]
    total = agg["dwell_total"]
    for token, bars in agg["dwell"].most_common():
        out.append(f'  "{token}": {{bars: {bars}, share: {bars / total:.4f}}}')
    out += ["# most common key-area itinerary SHAPES (backbone: interior tonic returns dropped).",
            "itinerary_backbones:"]
    for shape, count in agg["backbone_counts"].most_common(_TOP):
        out.append(f"  - {{count: {count}, shape: \"{' -> '.join(shape)}\"}}")
    out += ["# most common FULL run-length-collapsed itineraries (no interior collapse).",
            "itinerary_full_rle:"]
    for shape, count in agg["itin_counts"].most_common(_TOP):
        out.append(f"  - {{count: {count}, shape: \"{' -> '.join(shape)}\"}}")
    return out


def _render_preludes(*, pm: list[dict]) -> list[str]:
    out: list[str] = [
        "# every mined prelude: its collapsed key-area itinerary [token, bars] and its",
        "# functional-station itinerary [function, whole_note_span, local_degree].",
        "preludes:",
    ]
    for m in sorted(pm, key=lambda r: r["work"]):
        itin = ", ".join(f'["{t}", {b}]' for t, b in m["itinerary"])
        stns = ", ".join(f'[{fn}, {span:g}, "{deg}"]' for fn, span, deg in m["stations"])
        out.append(f"  \"{m['work']}\":")
        out.append(f"    key_area:  [{itin}]")
        out.append(f"    backbone:  \"{' -> '.join(m['backbone'])}\"")
        out.append(f"    stations:  [{stns}]")
    return out
