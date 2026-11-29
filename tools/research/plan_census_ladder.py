"""plan_census_ladder -- S0 N=2 census item (ii): the register ladder's firings and every plan-time refusal.

Design: docs/Tier3_Design/prelude_voices.md sec 10 S0 item (ii); the S0 build plan's sec 3 (ii). It runs
first among the items because a refused seed has no plan: EVERY plan the census asks for gets one row here,
a refused one too, read off its `PlanRead` (tools/research/nvoice_plan_read) -- the stage reached, the refusal record
and the register lines HEAD itself traced while planning it. Nothing is restated: the columns are HEAD's
own trace lines and HEAD's own branching.

  regime  `run_register_plan`'s branches, in its own order (register_driver_step.py:46-50 and :78): the
          canon lock is the degenerate `legacy` path; a brief with no `register_slice` has no register plan
          at all (`none`); otherwise a plan carrying figuration spans is the gating `script` regime and one
          carrying none the report-only `legacy` regime. Null when the chain stopped before it could decide.
          Cross-checked against the tag HEAD writes on its own R1 line (register_trace.py:32) wherever one
          was traced: a disagreement is this mirror's defect, and it stops the run.
  entry   the `R4 Ladder entry: N violations` line (register_driver_step.py:83-84). It is traced on BOTH
          regimes, so the report-only invention's would-fire count is read too. No line once the entry
          point was passed reads 0; null where the chain never passed it (a refusal before the gate, no
          register plan, or the canon path, which has no ladder). `entry_list` returns the violations the
          line names (S1.1a's reporter reads their kind and bar); no census table stages them.
  rungs   the `R4 Ladder rung K: M residual violations` lines (register_ladder.py:90-92); script only.
  gate    `refused` is the plan-time gate's assert, `register plan is not provable (gating)`
          (plan_invariants_register.py:30); `passed` a script plan that built; `report_only` a legacy plan
          that built; null where no gate was reached. Any other refusal -- the ladder's own terminal assert
          (register_ladder.py:95-97, unreachable from production) included -- is a refusal row with a null
          gate, never `refused`.

A register line that STARTS like an R4 or R1 line and does not parse THROWS: a firing the parser cannot read
is never skipped. Render-time refusals are invisible here -- the census stops before the render. The
registration binds this item to `no_prior.ladder` alone, which the CLI quotes and never compares.
"""
from __future__ import annotations

import dataclasses
import re
from collections import Counter
from typing import Mapping, Sequence

from nvoice_plan_read import DONE, STAGES, TRACE_REGISTER, Item, PlanRead, tally

ARTEFACT = "ladder.yaml"
REGIME_SCRIPT, REGIME_LEGACY, REGIME_NONE = "script", "legacy", "none"   # the S4.6 tags, and no register plan
GATE_PASSED, GATE_REFUSED, GATE_REPORT_ONLY = "passed", "refused", "report_only"
GATE_REFUSAL = "register plan is not provable (gating)"   # the head of the gate assert's message
REGISTER_STAGE = "register"                               # the stage `attach_register_plan` runs in, by name
assert REGISTER_STAGE in STAGES, f"plan_census_ladder: nvoice_plan_read.STAGES {STAGES} names no {REGISTER_STAGE!r}"
_ENTRY_HEAD, _RUNG_HEAD, _FRAME_HEAD = "R4 Ladder entry", "R4 Ladder rung", "R1 Register frame"
_ENTRY = re.compile(r"R4 Ladder entry: (\d+) violations(?: -- (.*))?")
_ENTRY_SEPARATOR = "; "   # register_driver_step joins the entry line's violations with it
_RUNG = re.compile(r"R4 Ladder rung (\d+): (\d+) residual violations(?: -- .*)?")
_FRAME = re.compile(r"R1 Register frame \[(\w+)\]: .*")


def _lines(trace: Sequence[tuple[str, str]], head: str) -> list[str]:
    """The register-channel lines starting with `head`, in trace order (a decision line is never read)."""
    return [line for kind, line in trace if kind == TRACE_REGISTER and line.startswith(head)]


def _parsed(line: str, pattern: re.Pattern[str]) -> re.Match[str]:
    match = pattern.fullmatch(line)
    assert match is not None, (
        f"plan_census_ladder: the register line {line!r} starts like a ladder/frame line but does not read as "
        f"{pattern.pattern!r}. HEAD's trace format moved: update this parser, never skip the line")
    return match


def _single(trace: Sequence[tuple[str, str]], head: str, pattern: re.Pattern[str]) -> re.Match[str] | None:
    lines = _lines(trace, head)
    assert len(lines) <= 1, f"plan_census_ladder: one plan traced {len(lines)} {head!r} lines: {lines}"
    return _parsed(lines[0], pattern) if lines else None


def rungs(trace: Sequence[tuple[str, str]]) -> list[dict[str, int]]:
    """Every ladder rung that fired, `{rung, residual}` in firing order; they must count 1, 2, 3, ..."""
    fired = [{"rung": int(m[1]), "residual": int(m[2])}
             for m in (_parsed(line, _RUNG) for line in _lines(trace, _RUNG_HEAD))]
    assert [f["rung"] for f in fired] == list(range(1, len(fired) + 1)), (
        f"plan_census_ladder: the rungs fired as {[f['rung'] for f in fired]}, not 1, 2, ... in order -- the "
        f"trace is not one ladder run")
    return fired


def entry_violations(trace: Sequence[tuple[str, str]]) -> int | None:
    """The `R4 Ladder entry` count; None when the trace holds no entry line."""
    match = _single(trace, _ENTRY_HEAD, _ENTRY)
    return None if match is None else int(match[1])


def entry_list(trace: Sequence[tuple[str, str]]) -> list[str]:
    """The violations the `R4 Ladder entry` line names, in its order ([] when no entry line); as many as its
    count says, or the line is not one validator report."""
    match = _single(trace, _ENTRY_HEAD, _ENTRY)
    if match is None:
        return []
    named = match[2].split(_ENTRY_SEPARATOR) if match[2] else []
    assert len(named) == int(match[1]), (
        f"plan_census_ladder: the entry line counts {match[1]} violations and names {len(named)}: {named}")
    return named


def traced_regime(trace: Sequence[tuple[str, str]]) -> str | None:
    """The regime tag HEAD wrote on its R1 line; None when no register plan was traced."""
    match = _single(trace, _FRAME_HEAD, _FRAME)
    return None if match is None else match[1]


def regime(read: PlanRead) -> str | None:
    """`run_register_plan`'s branch for this plan, in its order; None when the chain stopped before deciding."""
    if read.brief is None:
        return None
    if read.brief.canon is not None:
        return REGIME_LEGACY
    if not read.brief.register_slice:
        return REGIME_NONE
    if read.plan is None:
        return None
    return REGIME_SCRIPT if read.plan.figurations else REGIME_LEGACY


def gate(read: PlanRead, regime_tag: str | None) -> str | None:
    """The plan-time gate's outcome; None where no gate was reached."""
    if read.refusal is not None:
        refusal = read.refusal
        at_gate = refusal.stage == REGISTER_STAGE and refusal.message_first_line.startswith(GATE_REFUSAL)
        return GATE_REFUSED if at_gate else None
    assert read.stage_reached == DONE and regime_tag is not None, (
        f"plan_census_ladder: stage {read.stage_reached!r}, regime {regime_tag!r} and no refusal -- a built "
        f"plan always decides its regime")
    if regime_tag == REGIME_NONE:
        return None
    return GATE_PASSED if regime_tag == REGIME_SCRIPT else GATE_REPORT_ONLY


def measure(read: PlanRead) -> list[dict[str, object]]:
    """ONE row for every plan, refused or not."""
    tag, fired, entered = regime(read), rungs(read.trace), entry_violations(read.trace)
    traced, verdict, brief = traced_regime(read.trace), gate(read, tag), read.brief
    where = f"plan_census_ladder {read.genre}/{read.seed}"
    assert traced is None or traced == tag, f"{where}: HEAD traced regime {traced!r}; the mirror reads {tag!r}"
    assert not fired or (entered is not None and tag == REGIME_SCRIPT), (
        f"{where}: {len(fired)} rungs fired on regime {tag!r} with entry {entered!r}; HEAD runs the ladder on "
        f"a script plan, after its entry line, only")
    assert verdict != GATE_REFUSED or tag == REGIME_SCRIPT, f"{where}: the gate refused a {tag!r} plan"
    passed_entry = verdict is not None and brief is not None and brief.canon is None
    return [{"genre": read.genre, "seed": read.seed,
             "key": read.home_key if brief is None else brief.home_key,
             "metre": None if brief is None else f"{brief.metre[0]}/{brief.metre[1]}",
             "regime": tag, "stage_reached": read.stage_reached,
             "refusal": None if read.refusal is None else dataclasses.asdict(read.refusal),
             "entry_violations": entered if entered is not None else (0 if passed_entry else None),
             "rungs": fired, "gate": verdict}]


def _genre_summary(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    fired: list[list[dict[str, int]]] = [list(row["rungs"]) for row in rows if row["rungs"]]
    entries: list[int] = [row["entry_violations"] for row in rows if isinstance(row["entry_violations"], int)]
    refusals: list[dict[str, str]] = [dict(row["refusal"]) for row in rows if row["refusal"] is not None]
    cleared = Counter(run[-1]["rung"] for run in fired if run[-1]["residual"] == 0)
    return {"plans": len(rows),
            "stage_reached": tally([row["stage_reached"] for row in rows]),
            "regime": tally([row["regime"] for row in rows]),
            "gate": tally([row["gate"] for row in rows]),
            "refused_seeds": [row["seed"] for row in rows if row["refusal"] is not None],
            "refusal_sites": tally([refusal["raised_at"] for refusal in refusals]),
            "entry_plans": sum(1 for count in entries if count > 0),
            "entry_violations_total": sum(entries),
            "fired_seeds": [row["seed"] for row in rows if row["rungs"]],
            "rung_firings": sum(len(run) for run in fired),
            "cleared_at_rung": dict(sorted(cleared.items()))}


def summarise(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Counts per genre, the genres in the order the rows first name them (the population's order)."""
    genres = list(dict.fromkeys(str(row["genre"]) for row in rows))
    return {"per_genre": {genre: _genre_summary([row for row in rows if row["genre"] == genre])
                          for genre in genres}}


ITEMS: tuple[Item, ...] = (Item(artefact=ARTEFACT, measure=measure, summarise=summarise),)
