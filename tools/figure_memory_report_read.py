"""figure_memory_report_read -- the dark reporter's READER (docs/Tier3_Design/figure_memory.md S7.2): one compose of
a batch folder (`runtime/baseline_batch.py`'s layout: one sub-folder per compose, holding its `.note`, `.trace` and
`.brief`, or only its logs where the compose refused) read as the surface every column measures, plus the request the
plan mirror rebuilds its plan from.

THE REQUEST. A sub-folder holding `_input_brief.yaml` composed that brief (set B's 006 bundle): the brief minus its
genre and home key is the overlay, and the seed is the composed `.brief`'s. Every other sub-folder is named by the
batch `<genre>_<home key | drawn>_<seed>[_<consort>]`, the consort an overlay. Any other name is refused: the reporter
never guesses which piece it reads.

THE SURFACE. The `.note` through `repetition_load.load_note` (its metre is ignored: the `.brief` states it), the
`.trace` lines, its fault lines (`  bar 8 beat 3: [warning] metric_parallels -- ...`, either trace mode), asserted to
number the fault-count line's errors plus warnings, and `probe_bar_repeats.read_piece`'s reading.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import Note
from probe_bar_repeats import Piece, read_piece
from repetition_load import load_note
from theory.metre import bar_length

BUNDLE_BRIEF = "_input_brief.yaml"     # baseline_batch.py's projected bundle brief
STDERR = "_stderr.txt"
_FOLDER = re.compile(r"^(prelude_arch|praeludium|prelude)_(drawn|[A-G][#b]?m?)_(\d+)(?:_([a-z0-9_]+))?$")
_FAULT = re.compile(r"^  (bar (\d+)(?: beat [0-9.]+)?): \[(\w+)\] (\w+) -- ")
_REFUSAL = re.compile(r"^\w*(Error|Exception)\b")   # the raising line of a refused compose's stderr


@dataclass(frozen=True)
class Request:
    genre: str
    seed: int | None              # None only where a refused bundle left no .brief to read it from
    home_key: str | None          # None = seed-drawn
    overlay: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class TraceFault:
    at: str        # the checker's own address, `bar 8 beat 3`
    bar: int
    tier: str
    kind: str


@dataclass(frozen=True)
class Composed:
    folder: str
    request: Request
    brief: dict[str, object]
    metre: tuple[int, int]
    bar_len: Fraction
    voices: dict[int, list[Note]]
    trace: tuple[str, ...]
    faults: tuple[TraceFault, ...]
    probe: Piece

    @property
    def stem(self) -> str:
        return self.probe.name


def request_of(folder: Path, *, seed: int | None) -> Request:
    """The compose request a batch sub-folder holds (module docstring)."""
    bundle = folder / BUNDLE_BRIEF
    if bundle.is_file():
        brief = json.loads(bundle.read_text(encoding="utf-8"))
        return Request(genre=brief.pop("genre"), seed=seed, home_key=brief.pop("home_key"), overlay=brief)
    found = _FOLDER.match(folder.name)
    assert found is not None, (
        f"{folder}: a batch sub-folder is named <genre>_<home key|drawn>_<seed>[_<consort>] or holds {BUNDLE_BRIEF}; "
        f"this one is neither, so the reporter cannot rebuild its plan -- point it at a baseline_batch.py folder")
    genre, home, number, consort = found.groups()
    return Request(genre=genre, seed=int(number), home_key=None if home == "drawn" else home,
                   overlay={} if consort is None else {"consort": consort})


def refusal_of(folder: Path) -> str:
    """A refused compose's own message: the last raising line of its stderr."""
    lines = [ln for ln in (folder / STDERR).read_text(encoding="utf-8").splitlines() if _REFUSAL.match(ln)]
    assert lines, f"{folder}: no .note and no raising line in {STDERR}; neither a compose nor a refusal"
    return lines[-1]


def trace_faults(lines: tuple[str, ...], *, errors: int, warnings: int, where: Path) -> tuple[TraceFault, ...]:
    """Every fault line of the trace, refused unless they number its fault-count line's errors and warnings."""
    found = tuple(TraceFault(at=m.group(1), bar=int(m.group(2)), tier=m.group(3), kind=m.group(4))
                  for m in map(_FAULT.match, lines) if m is not None)
    assert len(found) == errors + warnings, (
        f"{where}: {len(found)} fault lines against a fault-count line of {errors} errors and {warnings} warnings -- "
        f"the trace's fault block changed format; teach figure_memory_report_read._FAULT it")
    return found


def read_composed(folder: Path) -> Composed:
    """One composed sub-folder: exactly one `.note` with its `.trace` and `.brief` beside it."""
    notes = sorted(p for p in folder.glob("*.note") if not p.stem.endswith(".human"))
    assert len(notes) == 1, f"{folder}: {len(notes)} .note files; a batch sub-folder holds one compose"
    brief: dict[str, object] = yaml.safe_load(notes[0].with_suffix(".brief").read_text(encoding="utf-8"))
    metre = (int(brief["metre"][0]), int(brief["metre"][1]))
    probe = read_piece(note=notes[0])
    lines = tuple(notes[0].with_suffix(".trace").read_text(encoding="utf-8").splitlines())
    voices: dict[int, list[Note]] = {}
    for n in load_note(notes[0])[0]:
        voices.setdefault(n.voice, []).append(n)
    assert sorted(voices) == [0, 1], f"{notes[0]}: tracks {sorted(voices)}; the M1 reporter reads two voices"
    request = request_of(folder, seed=int(brief["seed"]))
    composed = (brief["genre"], brief["seed"], brief["home_key"])
    assert (request.genre, request.seed) == composed[:2] and request.home_key in (None, composed[2]), (
        f"{folder}: its name or bundle asks {request}, its .brief composed {composed} -- not this folder's compose")
    return Composed(folder=folder.name, request=request, brief=brief, metre=metre, bar_len=bar_length(metre=metre),
                    voices={v: sorted(ns, key=lambda n: n.onset) for v, ns in voices.items()}, trace=lines,
                    faults=trace_faults(lines, errors=probe.errors, warnings=probe.warnings, where=folder),
                    probe=probe)
