"""figure_memory_report_out -- the dark reporter's OUTPUT (docs/Tier3_Design/figure_memory.md S7.2, S7.4): the pooled
row over a folder's composed pieces, the readable markdown table, and the COMPARE of two reports (per piece and pooled,
every numeric column that moved, as (before, after, delta)).

POOLED sums every count over the composed pieces; its ratios are recomputed from the pooled counts (`RATIOS`), never
averaged per piece. Lists (sites, members) are per-piece evidence and are not pooled.
"""
from __future__ import annotations

from typing import Mapping

Path_ = tuple[str, ...]
# ratio column -> (numerator, denominator, scale, places), recomputed on the pooled counts
RATIOS: dict[Path_, tuple[Path_, Path_, int, int]] = {
    ("root", "rate"): (("root", "hit"), ("root", "read"), 1, 3),
    ("weak", "held_unresolved_per_100_bars"): (("weak", "held_unresolved"), ("weak", "bars"), 100, 2)}
# the markdown table: (header, column path), a column a piece lacks reads "-"
COLUMNS: tuple[tuple[str, Path_], ...] = (
    ("err", ("errors",)), ("warn", ("warnings",)), ("D013 spun", ("d013", "spun")), ("->close", ("d013", "to_close")),
    ("alt open", ("openings", "runner_altered")), ("alt bar", ("openings", "barline_altered")),
    ("alt later", ("openings", "later_altered")), ("bl P5/8", ("openings", "perfect")),
    ("root", ("root", "rate")), ("held unres", ("weak", "held_unresolved")), ("replays", ("replays", "pairs")),
    ("class", ("metric", "class")), ("reported", ("metric", "reported")), ("bl<=2", ("runner", "barline", "le2")), ("bl>=8", ("runner", "barline", "ge8")),
    ("bl read", ("runner", "barline", "read")), ("mono3", ("runner", "monotone", "ge3_monotone")),
    ("hand>8va", ("handover", "over_octave")), ("echo", ("echo", "echo")), ("hand-offs", ("echo", "handoffs")),
    ("sp->ped", ("pedal_seams", "spun_pedal")), ("ped seam memb", ("pedal_seams", "members")),
    ("L dep", ("line", "departures")), ("L res", ("line", "residuals")))


def numbers(row: Mapping[str, object], prefix: Path_ = ()) -> dict[Path_, float]:
    """Every numeric leaf of a piece's row by its path (a bool is no number here; lists are evidence, skipped)."""
    out: dict[Path_, float] = {}
    for key, value in row.items():
        path = prefix + (key,)
        if isinstance(value, Mapping):
            out |= numbers(value, path)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            out[path] = value
    return out


def pooled(pieces: Mapping[str, Mapping[str, object]]) -> dict[str, float]:
    """The pooled counts over the composed pieces, and the ratios recomputed on them; keys are dotted paths."""
    sums: dict[Path_, float] = {}
    for row in (r for r in pieces.values() if r["status"] == "composed"):
        for path, value in numbers(row).items():
            sums[path] = sums.get(path, 0) + value
    sums = {p: round(v, 2) if isinstance(v, float) else v for p, v in sums.items()}   # a summed length, e.g. bars
    for path, (num, den, scale, places) in RATIOS.items():
        sums[path] = round(scale * sums[num] / sums[den], places) if sums.get(den) else None
    return {".".join(p): v for p, v in sorted(sums.items())}


def _cell(row: Mapping[str, object], path: Path_) -> str:
    value: object = row
    for key in path:
        value = value.get(key) if isinstance(value, Mapping) else None
    return "-" if value is None else str(len(value)) if isinstance(value, list) else str(value)


def markdown(*, title: str, pieces: Mapping[str, Mapping[str, object]], pool: Mapping[str, object]) -> str:
    """The readable table: one row per piece (a refused one with its message), then the pooled row."""
    head = "| piece | " + " | ".join(h for h, _p in COLUMNS) + " |"
    lines = [f"# {title}", "", head, "|" + "---|" * (len(COLUMNS) + 1)]
    for name, row in sorted(pieces.items()):
        cells = [_cell(row, p) for _h, p in COLUMNS] if row["status"] == "composed" else (
            [f"REFUSED: {row['refusal']}"] + [""] * (len(COLUMNS) - 1))
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines.append("| POOLED | " + " | ".join(str(pool.get(".".join(p), "-")) for _h, p in COLUMNS) + " |")
    erred = sorted(name for name, row in pieces.items() if row["status"] == "composed" and row["errors"])
    lines += ["", f"E010 (S8.4 step 5): pieces with a checker error: {erred or 'none'}"]
    return "\n".join(lines) + "\n"


def _moved(x: float | None, y: float | None) -> list[float | None]:
    """[before, after, delta]; no delta where one side has no such column."""
    return [x, y, None if x is None or y is None else round(y - x, 3)]


def compare(before: Mapping[str, object], after: Mapping[str, object]) -> dict[str, object]:
    """Per piece and pooled, every numeric column that differs, as [before, after, delta]; pieces on one side only."""
    a, b = before["pieces"], after["pieces"]
    moved: dict[str, object] = {}
    for name in sorted(set(a) & set(b)):
        x, y = ({".".join(p): v for p, v in numbers(row).items()} for row in (a[name], b[name]))
        delta = {k: _moved(x.get(k), y.get(k)) for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)}
        moved |= {name: delta} if delta or a[name]["status"] != b[name]["status"] else {}
    pa, pb = before["pooled"], after["pooled"]
    pool = {k: _moved(pa.get(k), pb.get(k)) for k in sorted(set(pa) | set(pb)) if pa.get(k) != pb.get(k)}
    return {"before": before["folder"], "after": after["folder"],
            "only_before": sorted(set(a) - set(b)), "only_after": sorted(set(b) - set(a)), "pieces": moved,
            "pooled": pool}
