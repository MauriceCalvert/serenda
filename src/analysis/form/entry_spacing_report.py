"""Hand-rolled YAML of the mined entry spacing (never yaml.dump).

Split out of `tools/research/mine_entry_spacing.py` (M008): the CLI reads and measures, this renders.
Two series are always written -- `exact` (the corpus's exact head restatements) and `all`
(those plus the contour rows) -- and the piles, stretches and links are drawn from the one
the artefact's `population_ruling` names, so a reader can see both distributions and still
know which one the campaign committed to.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from analysis.form.entry_population import Entry, bar_of
from analysis.form.entry_spacing import (bin_shares, classify, gaps_in_bars,
                                         gaps_whole_notes, histogram, piles)
from analysis.form.journey_stations import station_at
from analysis.form.sample_spread import per_work_spread
from analysis.io.mined_report import render_flow, render_head, render_mapping
from common.constants import JOURNEY_STATIONS

SERIES: tuple[str, ...] = ("exact", "all")


def _series(data: dict, *, exact_only: bool) -> dict:
    """One confidence population's gaps, binned and classed."""
    entries: tuple[Entry, ...] = data["entries"]
    chosen = [e for e in entries if e.exact] if exact_only else list(entries)
    bars = gaps_in_bars(entries=entries, bar_length=data["bar_length"], exact_only=exact_only)
    return {"n_entries": len(chosen),
            "in_sequence": sum(1 for e in chosen if e.in_sequence),
            "gaps_bars": list(bars),
            "histogram": histogram(gaps_bars=bars),
            "classes": list(classify(
                gaps_whole_notes=gaps_whole_notes(entries=entries, exact_only=exact_only),
                subject_whole_notes=data["subject"]))}


def _station_of(data: dict, offset: Fraction) -> str:
    """The journey station of an offset, through the movement's own bar length."""
    return station_at(areas=data["areas"],
                      bar=bar_of(off_lo=offset, bar_length=data["bar_length"]))


def _stations(data: dict, *, exact_only: bool) -> dict:
    """The piles, the stretches and the link gaps of the RULED population, with stations."""
    entries: tuple[Entry, ...] = data["entries"]
    chosen = [e for e in entries if e.exact] if exact_only else list(entries)
    bar = data["bar_length"]
    names = classify(gaps_whole_notes=gaps_whole_notes(entries=entries, exact_only=exact_only),
                     subject_whole_notes=data["subject"])
    return {
        "piles": [[size, lo, hi, _station_of(data, lo)] for size, lo, hi
                  in piles(entries=entries, subject_whole_notes=data["subject"],
                           exact_only=exact_only)],
        "stretches": [[(chosen[i + 1].off_lo - chosen[i].off_lo) / bar, _station_of(data, chosen[i].off_lo)]
                      for i, name in enumerate(names) if name == "stretch"],
        "links_in_ground": [(chosen[i + 1].off_lo - chosen[i].off_lo) / bar
                            for i, name in enumerate(names) if name == "link"]}


def _pooled(per_work: dict, *, exact_only: bool, ruled: bool) -> dict:
    """The per-WORK envelope: p10/p50/p90 of each work's own numbers, never one mean."""
    totals: Counter = Counter()
    medians: list[Fraction] = []
    shares: dict[str, list[float]] = {}
    sizes: Counter = Counter()
    stations: Counter = Counter()
    for data in per_work.values():
        series = _series(data, exact_only=exact_only)
        totals.update(series["histogram"])
        if not series["gaps_bars"]:
            continue
        medians.append(sorted(series["gaps_bars"])[(len(series["gaps_bars"]) - 1) // 2])
        for name, share in bin_shares(gaps_bars=tuple(series["gaps_bars"])).items():
            shares.setdefault(name, []).append(share)
        if not ruled:
            continue
        for size, _lo, _hi, station in _stations(data, exact_only=exact_only)["piles"]:
            sizes[size] += 1
            stations[station] += 1
    out: dict = {"histogram": dict(totals),
                 "per_work_median_gap_bars": per_work_spread(medians) if medians else [],
                 "per_work_bin_shares": {name: [round(v, 4) for v in per_work_spread(values)]
                                         for name, values in sorted(shares.items())}}
    if ruled:
        out["pile_sizes"] = {n: sizes[n] for n in sorted(sizes)}
        out["pile_stations"] = {name: stations.get(name, 0) for name in JOURNEY_STATIONS}
        out["station_bar_shares"] = _station_bar_shares(per_work)
    return out


def _station_bar_shares(per_work: dict) -> dict[str, float]:
    """What share of the slice's BARS each station covers -- the denominator without which a
    pile-station count cannot be read. The far point is by construction ONE key area, often
    one or two bars, so few piles landing there may mean only that few bars are there."""
    bars: Counter = Counter()
    for data in per_work.values():
        for area in data["areas"]:
            bars[station_at(areas=data["areas"], bar=area.bar_lo)] += (
                area.bar_hi - area.bar_lo + 1)
    total: int = sum(bars.values())
    assert total, "no bars in the slice to take station shares over"
    return {name: round(bars.get(name, 0) / total, 4) for name in JOURNEY_STATIONS}


def render(*, result: dict, usage: str) -> str:
    """The whole YAML document."""
    per_work: dict = result["per_work"]
    ruling: str = result["population_ruling"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/entry_spacing.yaml",
        purpose=[
            "Entry spacing per movement, in bars of the movement's OWN metre. `exact` counts",
            "the corpus's exact head restatements; `all` adds the contour rows. A gap is",
            "classed against that movement's subject length: pile (<= subject), stretch",
            "(>= 2x subject), link otherwise. Stations are the movement's key-area journey",
            "(src/analysis/form/journey_stations.py). Cores: entry_population, entry_spacing.",
        ],
        regenerate=f"{usage.split(' [')[0].replace('<name>', result['slice_name'])} "
                   f"--population {ruling}",
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "refused": len(result["refused"]),
                    "population_ruling": ruling,
                    "merged_same_offset": sum(d["merged"] for d in per_work.values())},
        caveats=[
            "The entry population is the corpus's `tTheme` head restatements, not a score "
            "reading: a sequential invertible passage can read as a block of entries, and a "
            "head restatement inside running figuration can too. `in_sequence` counts the "
            "entries the sequence detector places inside a run, at a two-bar floor.",
            "Two rows at one offset in two actuators are ONE entry (parallel thirds, not two "
            "entries); `merged_same_offset` counts the merges.",
            "A station is read off the corpus's `tKeyArea` rows, which are stated at BAR "
            "granularity: a movement whose opening area is one bar long has a one-bar "
            "exposition station. That is the detector's resolution, not a form claim.",
        ])
    lines += ["refused:" + (" []" if not result["refused"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["refused"]]
    lines += ["pooled:"]
    for name in SERIES:
        lines += [f"  {name}:"]
        lines += render_mapping(
            _pooled(per_work, exact_only=name == "exact", ruled=name == ruling), indent=4)
    lines += ["per_work:"]
    for work, data in per_work.items():
        lines += [f"  {work}:"]
        lines += render_mapping(
            {"metre": data["metre"], "subject_whole_notes": data["subject"],
             "subject_source": data["subject_source"]}, indent=4)
        for name in SERIES:
            lines += [f"    {name}: {render_flow(_series(data, exact_only=name == 'exact'))}"]
        lines += render_mapping(_stations(data, exact_only=ruling == "exact"), indent=4)
    return "\n".join(lines) + "\n"
