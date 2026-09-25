"""The anti-copy VERDICT on a composed line: the HARD runs, and the longest exact interval run per source.

HARD (`docs/Tier3_Design/cello_prelude_passage.md` S7.8; `violin_prelude.md` S6.6): four or more consecutive
bars whose CONTOURS equal a source's consecutive bars AND whose successive downbeat ROOT intervals equal the
source's there -- the figure and the harmony together, which is what the operator heard as plagiarism. Where
the source has no root for a bar of the run the comparison FAILS CLOSED: the run counts as matching and is
reported unrooted (A's D-A10). A clearance needs those source bars hand-read into committed data, never a skip.
A contour run the roots clear is reported too, so the reader sees what the roots decided.

REPORTED: the longest run of identical successive semitone intervals shared with each source, flagged above
13, Bach's own maximum across 45 pairs of different pieces (violin_prelude.md S6.6). OUR roots are read off
the piece's `.trace`: the downbeat `L2h Harmony` slot of every bar, its numeral a degree of the key in force
on that key's natural scale, the walk's own degree convention.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from analysis.anticopy.anticopy_line import Line, contour_runs, intervals, longest_common_run
from analysis.anticopy.anticopy_sources import Source
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

_HARD_BARS = 4           # the plan's HARD length: four consecutive bars (S7.8; the COPIED adjudication, S7.14)
_EXACT_RUN_FLAG = 13     # Bach's own cross-piece maximum exact interval run (violin_prelude.md S6.6)
_HARMONY = re.compile(r"^L2h Harmony bar (\d+) (\S+) (\S+) ")
_NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII")
_APPLIED = "V/"             # the one applied form the passage engine writes: the dominant of a bare degree
_FIFTH = 7                  # an applied dominant's root lies a fifth above its target's


@dataclass(frozen=True)
class Run:
    """Consecutive bars equal in contour: ours from `ours`, the source's from `theirs`, `bars` long. A HARD run is
    `rooted` when the roots confirm it, and not when only a source bar with no root let it through (failed closed);
    a cleared run is always rooted, since only known roots can clear one."""
    source: str
    ours: int
    theirs: int
    bars: int
    rooted: bool


@dataclass(frozen=True)
class Verdict:
    """HARD runs, contour runs the roots cleared, and per source (source, length, our note, their note) of the
    longest exact interval run, notes 1-based."""
    hard: tuple[Run, ...]
    cleared: tuple[Run, ...]
    longest: tuple[tuple[str, int, int, int], ...]

    @property
    def flagged(self) -> tuple[tuple[str, int, int, int], ...]:
        return tuple(row for row in self.longest if row[1] > _EXACT_RUN_FLAG)


def trace_roots(trace: str, *, bars: int) -> tuple[int, ...]:
    """Our downbeat root pitch class for bars 1..`bars`, from the trace's `L2h Harmony bar N KEY NUMERAL` lines: a
    bare degree of KEY, or an applied dominant `V/X`, whose root lies a fifth above X's. Any other form refuses."""
    found: dict[int, int] = {}
    for line in trace.splitlines():
        match = _HARMONY.match(line)
        if not match:
            continue
        numeral = match.group(3)
        applied = numeral.startswith(_APPLIED)
        degree = numeral[len(_APPLIED):] if applied else numeral
        assert degree.upper() in _NUMERALS, (
            f"bar {match.group(1)}: {numeral!r} is neither a bare degree numeral nor {_APPLIED} one (the passage "
            f"engine's applied dominant)")
        tonic, mode = parse_key(match.group(2))
        scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
        root = tonic + scale[_NUMERALS.index(degree.upper())] + (_FIFTH if applied else 0)
        found[int(match.group(1))] = root % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    missing = [bar for bar in range(1, bars + 1) if bar not in found]
    assert not missing, f"the trace states no downbeat L2h Harmony root for bars {missing}; the gate needs every bar's"
    return tuple(found[bar] for bar in range(1, bars + 1))


def _steps(roots: list[int | None]) -> list[int | None]:
    """Successive root intervals, None where either root is unknown."""
    return [None if a is None or b is None else (b - a) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
            for a, b in zip(roots, roots[1:])]


def _judged(*, source: Source, roots: tuple[int, ...], run: tuple[int, int, int]) -> tuple[Run, bool]:
    """The run, and whether some HARD_BARS-long stretch of it also agrees (or cannot be told apart) in roots."""
    ours, theirs, bars = run
    mine = _steps(list(roots[ours - 1:ours - 1 + bars]))
    their = _steps(list(source.roots[theirs - 1:theirs - 1 + bars]))
    agree = [t is None or m == t for m, t in zip(mine, their)]
    stretches = [k for k in range(len(agree) - _HARD_BARS + 2) if all(agree[k:k + _HARD_BARS - 1])]
    confirmed = [k for k in stretches if None not in their[k:k + _HARD_BARS - 1]]
    rooted = bool(confirmed) or not stretches
    return Run(source=source.name, ours=ours, theirs=theirs, bars=bars, rooted=rooted), bool(stretches)


def verdict(*, line: Line, roots: tuple[int, ...], sources: tuple[Source, ...]) -> Verdict:
    """The gate's verdict on our `line` (with our downbeat `roots`) against every source."""
    assert len(roots) == len(line.bars), f"{len(roots)} roots for a line of {len(line.bars)} bars"
    judged = [_judged(source=s, roots=roots, run=r) for s in sources
              for r in contour_runs(line, s.line, least=_HARD_BARS)]
    ours = intervals(line)
    longest = []
    for source in sources:
        size, at_ours, at_theirs = longest_common_run(ours, intervals(source.line))
        longest.append((source.name, size, at_ours + 1, at_theirs + 1))
    return Verdict(hard=tuple(run for run, hit in judged if hit), cleared=tuple(run for run, hit in judged if not hit),
                   longest=tuple(longest))
