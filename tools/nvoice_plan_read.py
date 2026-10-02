"""nvoice_plan_read -- ONE plan, built by HEAD's own chain and stopped before the compose's render; and the contract
every S0 N=2 census item reads it through.

prelude_voices.md sec 10 S0's N=2 census measures PLAN data with "HEAD production functions ... no render, no
new code", and HEAD has no plan-only entry point: the plan exists only inside `driver.compose`. So `plan_read`
MIRRORS compose's plan prefix, every call that BUILDS something (driver.py `compose`, from `resolve` to
`attach_register_plan`; its `_write_brief` and `trace_plan` write nothing without an output or a live tracer):
resolve the brief, the tension curve, the scoring, the model, draw the pair (`_draw_pair`, which names the
subject in the trace exactly as compose does), clear `schedule_bars` (no `--bars`), plan, attach the register
plan, plan the principal's line (`plan_spun_lines`, stage `lines`, as compose plans it -- figure_memory.md S3.5), realise
the imitative episodes at plan time (`plan_episode_lines`, stage `episode_lines`, M3a: on a block-path imitative plan
it RENDERS the stamps and every episode, so a body or episode refusal is now a refusal of this stage) -- and stop
before the compose's own render. It never calls `_start_tracer`, which resets the PROCESS-GLOBAL tracer: the chain is traced
into a `Recorder` instead, which keeps the `trace_register` lines (the ladder's rungs, the R4 entry count) and
the `trace_decision` lines (the break plan, the key journey). The mirror is proved by one confirming compose per
genre comparing the plans, not by a test (build plan sec 4 step 2), because a test must never compose: run it
before any staged census run, and again whenever `driver.compose`'s plan prefix changes.

AN OVERLAY builds the plan as if the genre YAML carried extra keys: a brief-key dict merged into the brief AFTER the
forced key, exactly where a brief's own keys overlay the genre file (`resolve`). S1.1a's reporter reads prelude_arch
with `{"register_slice": "preludes"}` beside its legacy plan. It may not name the three keys `plan_read` states
itself (`OVERLAY_REFUSED`: the genre, the seed and the home key), and is refused before the chain runs, so a bad
overlay is a caller's defect and never a counted refusal.

REFUSALS ARE MEASURED. A plan the engine refuses is a census outcome, not a crash: an `AssertionError` (L030,
the engine's refusal) on one seed is recorded with the stage it was raised in and the repo line that raised
it, and every object built before it is kept. Any OTHER exception propagates -- a TypeError is a defect to fix
at source, never a count. That is the one `try` in the census, and it says so on its line.

PRIVATE CROSS-MODULE READS, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`driver_resolve._resolve_scoring` and `driver_pipeline._draw_pair` -- compose's own stages, called here so the
mirror restates nothing.
"""
from __future__ import annotations

import dataclasses
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Mapping, Sequence

from brief.brief_resolver import resolve
from common.domain import FormalPlan, GeneratedSubjectPair, ResolvedBrief, Scoring
from composition_model import get_model
from composition_model.base import CompositionModel
from driver_pipeline import _draw_pair
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
from nvoice_code_state import REPO
from planner import formal_planner
from planner.register_driver_step import attach_register_plan
from planner.episode_lines import plan_episode_lines
from planner.spun_lines import plan_spun_lines
from tracer import NullTracer

# The stage a refusal is raised in, in chain order. The register FRAME is drawn in "plan" since S1.0 C8
# (`formal_planner.plan`, before the spans); "register" is the script, its ledger, gate and ladder; "lines" is the
# line plan's fill 2 (`plan_spun_lines`, figure_memory.md S3.5; fill 1 runs inside "plan").
STAGES = ("resolve", "pair", "plan", "register", "lines", "episode_lines")
DONE = "done"                                      # stage_reached when the whole chain built
TRACE_REGISTER, TRACE_DECISION = "register", "decision"
ENGINE_ROOT = "src"                                # where an engine refusal (L030) is raised
NULL_KEY = "null"                                  # a summary tally's key for a null row value
OVERLAY_REFUSED = ("genre", "seed", "home_key")    # the brief keys plan_read states itself: never overlaid


class Recorder(NullTracer):
    """A `NullTracer` that KEEPS the two channels the census reads, in the order the chain wrote them."""

    def __init__(self) -> None:
        self.lines: list[tuple[str, str]] = []

    def trace_register(self, lines: list[str]) -> None:
        self.lines.extend((TRACE_REGISTER, line) for line in lines)

    def trace_decision(self, line: str) -> None:
        self.lines.append((TRACE_DECISION, line))


@dataclass(frozen=True)
class Refusal:
    stage: str                 # one of STAGES
    type: str                  # the exception's class name
    message_first_line: str    # "" for a bare assert
    raised_at: str             # repo-relative `file:line` of the frame that raised


@dataclass(frozen=True)
class PlanRead:
    genre: str
    seed: int
    home_key: str | None                 # as ASKED (None = seed-drawn); the drawn key is brief.home_key
    stage_reached: str                   # one of STAGES (the stage that refused) or DONE
    refusal: Refusal | None
    brief: ResolvedBrief | None          # each: the last object successfully built, None if not reached
    scoring: Scoring | None
    model: CompositionModel | None
    pair: GeneratedSubjectPair | None
    plan: FormalPlan | None              # post-attach_register_plan when stage_reached == DONE
    trace: tuple[tuple[str, str], ...]   # (TRACE_REGISTER | TRACE_DECISION, line)


@dataclass(frozen=True)
class Item:
    """One census item: its artefact file, its rows for one plan ([] where it does not apply), its summary."""
    artefact: str
    measure: Callable[[PlanRead], list[dict[str, object]]]
    summarise: Callable[[Sequence[Mapping[str, object]]], dict[str, object]]


def tally(values: Iterable[object]) -> dict[str, int]:
    """Occurrences per value, keyed by the value's text (NULL_KEY for a null), keys sorted: every census
    summary's count table, YAML-safe (a key is always text)."""
    return dict(sorted(Counter(NULL_KEY if value is None else str(value) for value in values).items()))


def brief_dict(*, genre: str, seed: int, home_key: str | None,
               overlay: Mapping[str, object] | None) -> dict[str, object]:
    """The brief dict `driver.compose` is handed for this plan -- the one `plan_read` resolves, and the one a caller
    composing the SAME piece passes: the forced key (absent = seed-drawn), then the overlay (None = none), which
    may not name a key stated here (module docstring)."""
    clash = sorted(set(overlay or {}) & set(OVERLAY_REFUSED))
    assert not clash, (
        f"plan_read: the overlay names {clash}, which plan_read states itself -- pass the genre, seed and home "
        f"key as its arguments, never in the overlay")
    forced: dict[str, object] = {} if home_key is None else {"home_key": home_key}
    return {"genre": genre, "seed": seed, **forced, **(overlay or {})}


def plan_read(genre: str, seed: int, home_key: str | None, *,
              overlay: Mapping[str, object] | None = None,
              scoring_hook: Callable[[Scoring], Scoring] | None = None) -> PlanRead:
    """Build one plan as `driver.compose` does, stopping before the render; a refusal is recorded, not raised.
    `overlay` (None = none) is merged into the brief after the forced key (`brief_dict`, BEFORE the chain, so a
    clashing overlay is refused as the caller's defect and never recorded as an engine refusal). `scoring_hook`
    (None = none) replaces the resolved scoring before anything reads it -- a census on a formation no consort binds
    yet (T1's trio census, the `tests/formed_scoring` precedent); compose has no such seam."""
    brief = brief_dict(genre=genre, seed=seed, home_key=home_key, overlay=overlay)
    recorder, built = Recorder(), {"stage": STAGES[0]}
    refusal: Refusal | None = None
    try:  # lawcheck: L001 a census counts refusals: an AssertionError (L030) on one seed is a measured outcome, recorded with its stage; every other exception type propagates
        _chain(brief_dict=brief, tracer=recorder, built=built, scoring_hook=scoring_hook)
    except AssertionError as exc:
        refusal = refusal_of(stage=str(built["stage"]), exc=exc)
    return PlanRead(genre=genre, seed=seed, home_key=home_key, stage_reached=str(built["stage"]), refusal=refusal,
                    brief=built.get("brief"), scoring=built.get("scoring"), model=built.get("model"),
                    pair=built.get("pair"), plan=built.get("plan"), trace=tuple(recorder.lines))


def _chain(*, brief_dict: Mapping[str, object], tracer: Recorder, built: dict[str, object],
           scoring_hook: Callable[[Scoring], Scoring] | None = None) -> None:
    """compose's plan prefix; `built` takes each object as it is made and each stage as it starts."""
    request = dict(brief_dict)   # ONE dict handed to both, as compose hands its own
    built["brief"] = brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=request)
    curve = resolve_tension_curve(brief_dict=request, affect=brief.affect)
    resolved = _resolve_scoring(brief=brief, humanise_profile=None)[0]
    built["scoring"] = scoring = resolved if scoring_hook is None else scoring_hook(resolved)
    built["model"] = model = get_model(brief.composition_model)
    built["stage"] = STAGES[1]
    built["pair"] = pair = _draw_pair(model=model, brief=brief, tracer=tracer)
    built["stage"] = STAGES[2]
    built["brief"] = brief = dataclasses.replace(brief, schedule_bars=None)
    built["plan"] = plan = formal_planner.plan(brief=brief, pair=pair, scoring=scoring, tension_curve=curve,
                                               tracer=tracer, model=model)
    built["stage"] = STAGES[3]
    built["plan"] = plan = attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=tracer, pair=pair,
                                                final_request=model.final_cadence_request(brief=brief, scoring=scoring))
    built["stage"] = STAGES[4]
    built["plan"] = plan = plan_spun_lines(plan=plan, scoring=scoring, brief=brief)
    built["stage"] = STAGES[5]
    built["plan"] = plan_episode_lines(plan=plan, scoring=scoring, brief=brief, pair=pair, model=model, tracer=tracer)
    built["stage"] = DONE


def refusal_of(*, stage: str, exc: AssertionError) -> Refusal:
    """The refusal record: the stage, the class, the message's first line and the innermost raising frame
    (`raised_at`)."""
    assert stage in STAGES, f"refusal_of: stage {stage!r} is not one of {STAGES}"
    return Refusal(stage=stage, type=type(exc).__name__, message_first_line=(str(exc).splitlines() or [""])[0],
                   raised_at=raised_at(exc))


def raised_at(exc: AssertionError) -> str:
    """The repo-relative `file:line` of the innermost frame that raised `exc` -- which must be ENGINE code
    (`src/`). An AssertionError raised anywhere else (a tool, a library in the venv) is not the engine refusing
    (L030) but a defect, and stops the run. Shared by every reader that records an engine refusal (the plan
    chain's, and a render's)."""
    frame = exc.__traceback__
    assert frame is not None, "raised_at: the AssertionError was never raised, so it has no raising frame"
    while frame.tb_next is not None:
        frame = frame.tb_next
    path = Path(frame.tb_frame.f_code.co_filename).resolve()
    assert path.is_relative_to(REPO / ENGINE_ROOT), (
        f"raised_at: the AssertionError was raised at {path}:{frame.tb_lineno}, outside {REPO / ENGINE_ROOT} -- "
        f"not an engine refusal (L030) but a defect; fix it at source")
    return f"{path.relative_to(REPO).as_posix()}:{frame.tb_lineno}"
