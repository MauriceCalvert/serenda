"""nvoice_code_state -- which code and data a staged S0 run read, and whether any of it was uncommitted.

MOVED, not copied (A007), out of `nvoice_finals_census`, which imports it back: `import_closure`,
`porcelain_paths` and `code_state` are shared by every S0 tool that measures the ENGINE rather than the corpus.
`code_state` takes its scan roots as arguments -- the finals census passes its own code roots and draw-path data
trees -- because which trees a run reads is the caller's knowledge, not this module's. ONE CHANGE to the finals
census's report came with the move: the dirty scan (`dirty_paths`) now lists an untracked folder FILE BY FILE
(`--untracked-files=all`), where the old scan named the folder alone. That is a fix: an untracked module inside
an untracked folder can now meet the import closure, which a bare folder name never could, so its `dirty_*`
lists name each untracked file rather than the folder.

THE DIRTY CHECK covers the REAL import closure (every repo file `sys.modules` was loaded from when it runs),
not a hand-listed prefix set: a draw imports src/theory, src/register and src/realizer transitively, and an
uncommitted file there changes the numbers a report states. Data files carry no module, so every dirty file
under a data root is reported.

`write_plan_provenance` is the plan census's record (prelude_voices.md sec 10 S0, N=2 census). Its draw path is
`src/` (the production chain the plans are built by) plus ALL of `data/` except the census's own folders (the
topic it writes, and any registration home the caller names) -- the plan chain reads data/genres, affects,
consorts, instruments, grammars, cadences, mined slices and counterpoint, and a hand-listed subset misses whatever
it reads next; it never reads the census's folders, whose inputs the record pins by sha256. A topic is a folder
under `data/` (a staged run) or under the gitignored `output/` (a trial run, outside every scan root). A dirty
draw path means the run is not HEAD, so it is ASSERTED clean (`plan_draw_state`), TWICE: before the run, a
preflight over the closure imported so far (the closure only grows, so a refusal then is a true one and costs no
plan), and after it, over the whole closure, BEFORE a single artefact is written (`plan_provenance` builds the
record; `write_plan_provenance` only writes it, last). A refused run therefore leaves the topic as the previous
run left it, its tables and its provenance still one run. The census's own modules under `tools/` are the
measurement, committed with the artefacts they write, so they are REPORTED (`dirty_measurement_files`), not
asserted. It is not `nvoice_provenance.write_provenance`: that record is corpus-shaped (populations of movements,
a corpus stamp).
"""
from __future__ import annotations

import datetime
import json
import subprocess
import sys
from pathlib import Path
from typing import Mapping, Sequence

from nvoice_settings import PROVENANCE_FILE

REPO = Path(__file__).resolve().parents[2]
PORCELAIN_RENAME = " -> "        # `git status --porcelain` spells a rename "XY old -> new"
PORCELAIN_PATH_AT = 3            # ... and the path starts after the two status letters and one space
PLAN_DRAW_CODE_ROOTS = ("src",)       # the production chain a plan is built by: asserted clean
PLAN_MEASUREMENT_ROOTS = ("tools",)   # the census's own code: reported, committed with its artefacts
PLAN_DATA_ROOTS = ("data",)           # every data tree, less the census's own folders
PLAN_TOPIC_ROOTS = ("data", "output")  # where a census topic lives: staged under data/, or a trial under output/


def import_closure() -> list[str]:
    """Every repo file the loaded modules were imported from, repo-relative POSIX. This is the REAL draw path:
    a hand-listed package prefix set misses whatever the draw imports transitively (src/theory, src/register,
    src/realizer are all in it), and an uncommitted file there changes the numbers this report states."""
    out: set[str] = set()
    for module in list(sys.modules.values()):
        raw = getattr(module, "__file__", None)
        resolved = None if raw is None else Path(raw).resolve()
        if resolved is not None and resolved.is_relative_to(REPO):
            out.add(resolved.relative_to(REPO).as_posix())
    return sorted(out)


def porcelain_paths(lines: Sequence[str]) -> list[str]:
    """The repo-relative paths `git status --porcelain` named. A rename states `old -> new`: the NEW path is
    the working-tree file, and a quoted path (a space or a non-ASCII byte in it) is unquoted."""
    out: list[str] = []
    for line in lines:
        assert len(line) > PORCELAIN_PATH_AT, f"porcelain_paths: {line!r} is not a `git status --porcelain` line"
        path = line[PORCELAIN_PATH_AT:]
        path = path.split(PORCELAIN_RENAME)[-1] if PORCELAIN_RENAME in path else path
        out.append(path[1:-1] if path.startswith('"') and path.endswith('"') else path)
    return out


def dirty_paths(roots: Sequence[str]) -> list[str]:
    """The uncommitted paths under `roots`, an untracked folder listed FILE BY FILE (git's default names the
    folder alone, which no import-closure file can match). Never an empty root list: git reads no pathspec
    as the whole tree."""
    assert roots, "dirty_paths: name the roots to scan"
    command = ["git", "status", "--porcelain", "--untracked-files=all", "--", *roots]
    return porcelain_paths(subprocess.run(command, cwd=REPO, capture_output=True, text=True,
                                          check=True).stdout.splitlines())


def code_record(*, head: str, dirty: Sequence[str], closure: Sequence[str], scan_roots: Sequence[str],
                data_roots: Sequence[str], data_exclude: Sequence[str] = ()) -> dict[str, object]:
    """The code-state record: the dirty files the import closure loaded, and the dirty files under the data
    roots less `data_exclude` (a folder prefix ending in `/`, e.g. the topic the run writes into)."""
    assert all(p.endswith("/") for p in data_exclude), f"code_record: {list(data_exclude)} must be folder prefixes"
    code = sorted(set(dirty) & set(closure))
    data = sorted(p for p in dirty if p.startswith(tuple(data_roots)) and not p.startswith(tuple(data_exclude)))
    return {"head": head, "import_closure_files": len(closure), "import_closure_scan_roots": list(scan_roots),
            "dirty_draw_path_files": sorted(set(code) | set(data)),
            "dirty_import_closure_files": code, "dirty_draw_path_data_files": data}


def code_state(*, code_roots: Sequence[str], data_roots: Sequence[str],
               data_exclude: Sequence[str] = ()) -> dict[str, object]:
    """HEAD, and every uncommitted file the run's draw path reads: the intersection of the live import closure
    with the dirty files under `code_roots`, plus the dirty files under `data_roots` (less `data_exclude`)."""
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True,
                          check=True).stdout.strip()
    scan = (*code_roots, *data_roots)
    return code_record(head=head, dirty=dirty_paths(scan), closure=import_closure(), scan_roots=scan,
                       data_roots=data_roots, data_exclude=data_exclude)


def assert_head(state: Mapping[str, object]) -> None:
    """A dirty draw path means the plans were not built by HEAD: refused."""
    assert state["dirty_draw_path_files"] == [], (
        f"plan provenance: uncommitted draw-path files {state['dirty_draw_path_files']} -- the plans were not "
        f"built by HEAD. Commit or revert them, then re-run")


def plan_provenance_record(*, state: Mapping[str, object], measurement: Sequence[str], tool: str,
                           registration_sha256: str, population_sha256: str, plans: Sequence[Mapping[str, object]],
                           refused: Sequence[Mapping[str, object]], cross_checks: Mapping[str, object],
                           extra: Mapping[str, object] | None = None) -> dict[str, object]:
    """The plan census's provenance record. Refuses a dirty draw path (the run is not HEAD), a digest that is
    not a sha256, no plans, and an `extra` key that would overwrite a stamped one."""
    assert_head(state)
    digests = (registration_sha256, population_sha256)
    assert all(isinstance(d, str) and len(d) == 64 and set(d) <= set("0123456789abcdef") for d in digests), (
        f"plan provenance: {digests} are not sha256 hex digests")
    assert tool and plans, "plan provenance: name the tool and at least one plan"
    record: dict[str, object] = {
        "tool": tool, "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "registration_sha256": registration_sha256, "population_sha256": population_sha256,
        "plans": [dict(p) for p in plans], "refused": [dict(r) for r in refused], "cross_checks": dict(cross_checks),
        "code": dict(state), "dirty_measurement_files": list(measurement)}
    clash = sorted(set(record) & set(extra or {}))
    assert not clash, f"plan provenance: extra keys {clash} would overwrite the provenance record"
    return {**record, **(extra or {})}


def _inside(folder: Path, roots: Sequence[str]) -> bool:
    """Whether `folder` lies strictly inside one of the repo's `roots` (a root itself is not a folder in it)."""
    resolved = folder.resolve()
    return any(resolved.is_relative_to(REPO / r) and resolved != REPO / r for r in roots)


def plan_draw_state(out_dir: Path, *, exclude: Sequence[Path] = ()) -> dict[str, object]:
    """The plan census's code state, ASSERTED clean (`assert_head`). `out_dir` is the topic folder, under `data/`
    or `output/`; it and every `exclude` folder (a census folder under `data/` the plan chain never reads) are
    left out of the data scan. Call it before the run (the preflight) and after it, before anything is written."""
    assert _inside(out_dir, PLAN_TOPIC_ROOTS), (
        f"plan_draw_state: {out_dir} is not a topic folder under {list(PLAN_TOPIC_ROOTS)} of {REPO}")
    assert all(_inside(folder, PLAN_DATA_ROOTS) for folder in exclude), (
        f"plan_draw_state: excluded folders {list(exclude)} must be folders under {list(PLAN_DATA_ROOTS)}")
    census = [folder.resolve() for folder in (out_dir, *exclude) if _inside(folder, PLAN_DATA_ROOTS)]
    state = code_state(code_roots=PLAN_DRAW_CODE_ROOTS, data_roots=PLAN_DATA_ROOTS,
                       data_exclude=tuple(sorted({f"{f.relative_to(REPO).as_posix()}/" for f in census})))
    assert_head(state)
    return state


def plan_provenance(out_dir: Path, *, tool: str, registration_sha256: str, population_sha256: str,
                    plans: Sequence[Mapping[str, object]], refused: Sequence[Mapping[str, object]],
                    cross_checks: Mapping[str, object], exclude: Sequence[Path] = (),
                    extra: Mapping[str, object] | None = None) -> dict[str, object]:
    """The provenance record of a finished plan census run, built AFTER every plan (so the import closure is
    the whole draw path) and BEFORE any artefact is written (a dirty draw path refuses with the topic untouched)."""
    state = plan_draw_state(out_dir, exclude=exclude)
    measurement = sorted(set(dirty_paths(PLAN_MEASUREMENT_ROOTS)) & set(import_closure()))
    return plan_provenance_record(state=state, measurement=measurement, tool=tool,
                                  registration_sha256=registration_sha256, population_sha256=population_sha256,
                                  plans=plans, refused=refused, cross_checks=cross_checks, extra=extra)


def write_plan_provenance(out_dir: Path, record: Mapping[str, object]) -> Path:
    """`<out_dir>/provenance.json`: the record `plan_provenance` built, written LAST, after every table."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / PROVENANCE_FILE
    path.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return path
