r"""Count Python LOC/SLOC and YAML LOC across the Serenda tree, grouped by module.

Run from the repository root:  .venv\Scripts\python.exe tools\LinesOfCode.py

Grouping is two levels deep under the source and data roots, so every src/<package>
and data/<kind> gets its own row; everything else groups by its top folder. Per-group
rows omit zero counts and the comment/blank tallies; the grand [TOTAL] carries them.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

try:  # lawcheck: L001 optional third-party dependency; fail with an actionable install hint
    from radon.raw import analyze
except ImportError as e:
    raise SystemExit(
        "radon is not installed in this interpreter. Run: "
        ".venv/Scripts/python.exe -m pip install radon"
    ) from e

DEFAULT_EXCLUDE_DIRS: tuple[str, ...] = (
    ".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".pytest_cache",
    "htmlcov", ".claude", "build", "dist", "archive", "tests", "docs", "corpus",
    "output", "publish", "samples", "samples_full", "validation", "briefs",
)

# Folders whose immediate children are the grouping unit (a package / a data kind).
GROUP_TWO_LEVEL: tuple[str, ...] = ("src", "data")

# (heading label, Totals attribute). The last two are printed only in the grand total.
METRIC_FIELDS: tuple[tuple[str, str], ...] = (
    ("Python files", "files_py"), ("YAML files", "files_yaml"),
    ("Python LOC", "loc_py"), ("Python SourceLOC", "sloc_py"), ("YAML LOC", "loc_yaml"),
)
TOTAL_ONLY_FIELDS: tuple[tuple[str, str], ...] = (("Comments", "comments"), ("Blank", "blank"))

@dataclass(frozen=True, slots=True)
class Totals:
    blank: int
    comments: int
    files_py: int
    files_yaml: int
    loc_py: int
    sloc_py: int
    loc_yaml: int

EMPTY: Totals = Totals(0, 0, 0, 0, 0, 0, 0)

def is_excluded(path: Path, exclude_dirs: tuple[str, ...]) -> bool:
    return any(d in path.parts for d in exclude_dirs)

def iter_files(root: Path, suffix: str, exclude_dirs: tuple[str, ...]) -> Iterable[Path]:
    for path in root.rglob(f"*{suffix}"):
        if not is_excluded(path=path, exclude_dirs=exclude_dirs):
            yield path

def safe_int(obj: object, name: str) -> int:
    return int(getattr(obj, name, 0) or 0)

def group_key(root: Path, path: Path) -> str:
    """Two levels deep under a GROUP_TWO_LEVEL root, the top folder otherwise."""
    parts: tuple[str, ...] = path.relative_to(root).parts
    if parts[0] in GROUP_TWO_LEVEL and len(parts) >= 3:
        return f"{parts[0]}/{parts[1]}"
    return parts[0] if len(parts) > 1 else "."

def add_totals(a: Totals, b: Totals) -> Totals:
    return Totals(
        blank=a.blank + b.blank,
        comments=a.comments + b.comments,
        files_py=a.files_py + b.files_py,
        files_yaml=a.files_yaml + b.files_yaml,
        loc_py=a.loc_py + b.loc_py,
        sloc_py=a.sloc_py + b.sloc_py,
        loc_yaml=a.loc_yaml + b.loc_yaml,
    )

def py_delta(path: Path) -> Totals:
    metrics = analyze(path.read_text(encoding="utf-8", errors="replace"))
    return Totals(
        blank=safe_int(obj=metrics, name="blank"),
        comments=safe_int(obj=metrics, name="comments"),
        files_py=1,
        files_yaml=0,
        loc_py=safe_int(obj=metrics, name="loc"),
        sloc_py=safe_int(obj=metrics, name="sloc"),
        loc_yaml=0,
    )

def yaml_delta(path: Path) -> Totals:
    text: str = path.read_text(encoding="utf-8", errors="replace")
    return Totals(0, 0, 0, 1, 0, 0, text.count("\n") + 1 if text else 0)

def scan(
    root: Path, suffix: str, exclude_dirs: tuple[str, ...],
    delta_of: Callable[[Path], Totals], per_dir: dict[str, Totals], failed: list[Path],
) -> None:
    for path in iter_files(root=root, suffix=suffix, exclude_dirs=exclude_dirs):
        key: str = group_key(root=root, path=path)
        try:  # lawcheck: L001 radon or a vanishing file can raise; collect and report it
            delta: Totals = delta_of(path)
        except Exception:
            failed.append(path)
            continue
        per_dir[key] = add_totals(a=per_dir.get(key, EMPTY), b=delta)

def print_group(title: str, totals: Totals, fields: tuple[tuple[str, str], ...]) -> None:
    print(f"\n[{title}]")
    for label, attr in fields:
        if (value := int(getattr(totals, attr))) != 0:
            print(f"\t{label}: {value}")

def report(root: Path, exclude_dirs: tuple[str, ...], per_dir: dict[str, Totals]) -> None:
    print(f"Root: {root}")
    print(f"Excluded dirs: {', '.join(exclude_dirs)}")
    grand: Totals = EMPTY
    for key in sorted(per_dir.keys()):
        totals: Totals = per_dir[key]
        grand = add_totals(a=grand, b=totals)
        print_group(title=key, totals=totals, fields=METRIC_FIELDS)
    print_group(title="TOTAL", totals=grand, fields=METRIC_FIELDS + TOTAL_ONLY_FIELDS)

def main() -> int:
    root: Path = Path.cwd()
    exclude_dirs: tuple[str, ...] = DEFAULT_EXCLUDE_DIRS
    per_dir: dict[str, Totals] = {}
    failed: list[Path] = []
    scan(root=root, suffix=".py", exclude_dirs=exclude_dirs,
         delta_of=py_delta, per_dir=per_dir, failed=failed)
    scan(root=root, suffix=".yaml", exclude_dirs=exclude_dirs,
         delta_of=yaml_delta, per_dir=per_dir, failed=failed)
    report(root=root, exclude_dirs=exclude_dirs, per_dir=per_dir)
    if failed:
        print("\nFailed to analyze:")
        for path in failed:
            print(f"  {path}")
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
