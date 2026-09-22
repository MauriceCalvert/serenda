"""Hand-rolled YAML of a slice's mined interior-cadence vocabulary (never yaml.dump).

Split out of the mining CLI (M008): the tool reads and aggregates, this renders. It is
SLICE-NEUTRAL -- a tool never names a genre or a slice (M010), so nothing here says
"prelude"; the slice is a value that arrives in `result`.

The document carries the RAW series and the CLEANED one side by side. The raw aggregate
keeps the three TOP-LEVEL block names it has always had (`per_piece_count`,
`type_distribution`, `confirmed_area`), because a reader outside this package finds them by
looking for exactly one top-level line with each name; the cleaned aggregate repeats the
same names one level down, under `cleaned:`.
"""
from __future__ import annotations

from analysis.io.mined_report import render_flow, render_head, render_mapping
from common.constants import CORPUS_CADENCE_TYPES

_OUT_NAME: str = "interior_cadence.yaml"
_TOP_AREAS: int = 12


def out_name() -> str:
    """The artefact's filename -- one home, read by the tool that writes it."""
    return _OUT_NAME


def render(*, result: dict, agg: dict, cleaned: dict) -> str:
    """The whole YAML document, from the mined `result`, its raw `agg` and the cleaned one."""
    lines = (
        _head(result=result, agg=agg)
        + _stats(agg=agg, indent=0)
        + _movements(pm=result["per_movement"], key="raw", indent=0)
        + ["cleaned:",
           "  hygiene: " + render_flow(cleaned["hygiene"]),
           "  by_station:"]
        + render_mapping(cleaned["by_station"], indent=4)
        + _stats(agg=cleaned["agg"], indent=2)
        + _movements(pm=cleaned["per_movement"], key="per_work", indent=2)
    )
    return "\n".join(lines) + "\n"


def _head(*, result: dict, agg: dict) -> list[str]:
    return render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "The INTERIOR-CADENCE vocabulary of a slice, for the interior-cadence",
            "confirmation design (docs/Tier3_Design/interior_cadence_confirmation.md S5):",
            "the type mix, the per-piece density, which home-relative area earns a",
            "confirmation, and -- under `cleaned:` -- the same four after the hygiene passes",
            "of src/analysis/harmony/cadence_hygiene.py, with the station each kept cadence",
            "sits at on the movement's key journey. Area tokens are HOME-RELATIVE romans",
            "(home = the first key area), cased by mode.",
        ],
        regenerate=result["regenerate"],
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "mined": len(result["per_movement"]),
                    "skipped": len(result["skipped"]),
                    "confidence_floor": result["confidence_floor"],
                    "raw_interior_cadences": agg["n_cadences"],
                    "cleaned_interior_cadences": agg_total(result["cleaned_per_movement"])},
        caveats=[
            "LOWER BOUND. An interior arrival is stated by the detector's arrest arm (a "
            "strong-beat repose) or its elided arm (#0326), and the elided arm is PAC-only: "
            "an imperfect or half close spun through without a repose is counted by neither. "
            "So these counts characterise the SHAPE of Bach's interior confirmation -- what "
            "type, which area -- never an absolute per-arrival RATE, and in a running texture "
            "the type mix leans toward PAC.",
            "The arrest and elided arms of the detector are INDISTINGUISHABLE in tCadence: "
            "there is no arm field, and interior_arrivals drops an elided arrival only where "
            "an arrest sits at the same onset. No row here says which arm fired.",
            "Only tCadence rows with is_final = 0 are read, at or above the stated confidence "
            "floor. The cleaned series removes four counted artefacts and is reported BESIDE "
            "the raw one, never instead of it: a reader who disagrees with a pass can add "
            "its count back.",
            "A station is read off the corpus's tKeyArea rows, which are stated at BAR "
            "granularity: a movement whose opening area is one bar long has a one-bar "
            "exposition station. That is the detector's resolution, not a form claim.",
        ])


def agg_total(per_movement: list) -> int:
    """Total interior cadences in a per-movement series -- read off the lists themselves."""
    return sum(len(cadences) for _work, cadences in per_movement)


def _counted(count: int, total: int) -> dict:
    """A count with its share; a zero total gives a null share rather than a division."""
    return {"count": count, "share": round(count / total, 4) if total else None}


def _stats(*, agg: dict, indent: int) -> list[str]:
    pad: str = " " * indent
    n: int = agg["n_cadences"]
    pp: dict = agg["per_piece"]
    out: list[str] = [
        f"{pad}# how many interior cadences one movement carries (the confirmation DENSITY).",
        f"{pad}per_piece_count: " + render_flow(
            {"median_low": pp["median_low"], "mean": round(pp["mean"], 4),
             "min": pp["min"], "max": pp["max"], "zero_pieces": pp["zero_pieces"]}),
        f"{pad}# cadence TYPE mix (raw series; read the counts, not a claimed winner).",
        f"{pad}type_distribution:",
    ]
    out += [f"{pad}  {ctype}: " + render_flow(_counted(agg["type_counts"].get(ctype, 0), n))
            for ctype in CORPUS_CADENCE_TYPES]
    out += [f"{pad}strength_distribution:"]
    out += [f"{pad}  {strength}: " + render_flow(_counted(count, n))
            for strength, count in sorted(agg["strength_counts"].items())]
    out += [f"{pad}# which HOME-RELATIVE area earns an interior cadence (a lower bound).",
            f"{pad}confirmed_area:"]
    out += [f'{pad}  "{token}": ' + render_flow(_counted(count, n))
            for token, count in agg["token_counts"].most_common(_TOP_AREAS)]
    out += [f"{pad}type_by_area:"]
    out += [f'{pad}  "{token}": ' + render_flow(dict(agg["type_by_token"][token].most_common()))
            for token, _count in agg["token_counts"].most_common(_TOP_AREAS)]
    return out


def _movements(*, pm: list, key: str, indent: int) -> list[str]:
    pad: str = " " * indent
    out: list[str] = [
        f"{pad}# every mined movement: its interior cadences as [bar, type, strength, area].",
        f"{pad}{key}:",
    ]
    for work, cadences in sorted(pm, key=lambda row: row[0]):
        listed = ", ".join(f'[{bar}, {ctype}, {strength}, "{token}"]'
                           for bar, ctype, strength, token in cadences)
        out.append(f'{pad}  "{work}": [{listed}]')
    return out
