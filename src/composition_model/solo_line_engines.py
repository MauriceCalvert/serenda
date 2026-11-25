"""The solo line's LINE ENGINES, chosen by the genre's `line_engine:` (`docs/Tier3_Design/violin_prelude.md`
S7.4 and V1 S11.7).

The `solo_line` Form is ONE technique -- a single sounding line carrying its own harmony -- and more than
one way of planning and drawing that line can stand behind it. Which one a piece takes is DATA, the genre
file's `line_engine:`, and choosing is REGISTRY DISPATCH on that name (A001), never an `if engine == ...`
chain. An unknown or missing name refuses, naming the legal set (L021): there is no default engine.

An engine is the Form's PLAN half: the five hooks that decide a piece -- its metre and key itinerary at
resolve time, its length, its spine and its spans -- under the Form's own hook signatures, so the Form
forwards each call unchanged. What every engine shares stays on the Form: the inert subject hooks (a
solo line states no subject, appends no cadence) and the render, which only emits the planned line.

Registered:
- `passage` (`solo_line_passage_engine`) -- a FRAME of held passages and gestures drawn from the slice's
  rule files and placed on the instrument, the walk conditioned on what its surface can stand on, and each
  passage's figure re-fitted bar by bar (`docs/Tier3_Design/violin_prelude.md` S11). Both preludes take it
  (`docs/Tier3_Design/cello_prelude_passage.md` S5.1); the cello's first engine, the weave, was deleted when
  the cello moved onto it (S5.5).
- `ground_line` (`ground_line_engine`) -- a solo line over an implied harmonic ground, statement after statement:
  every statement's ground drawn and its harmony derived, the plan held against the instrument, then the line
  written left to right (`docs/Tier3_Design/chaconne/_readme.md` S8). The genre file names its engine, and a name
  the registry lacks refuses with the legal set.
"""
from __future__ import annotations

from pathlib import Path
from typing import Protocol

from common.domain import CadenceSpec, DramaturgicArc, GeneratedSubjectPair, ResolvedBrief, Scoring
from composition_model.base import PlanSpans
from composition_model.ground_line_engine import GroundLineEngine
from composition_model.solo_line_passage_engine import PassageEngine
from rng import RngSource
from tracer import Tracer


class LineEngine(Protocol):
    """What the Form forwards to an engine: every hook that plans and draws the line."""

    name: str

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int] | None: ...

    def journey_labels(self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
                       answer_interval: int, seed: int, scope: str) -> list[str]: ...

    def body_bars(self, *, brief: ResolvedBrief) -> int: ...

    def plan_spine(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
                   jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring,
                   metre: tuple[int, int], templates_path: Path, inversion_interval: int,
                   cadence_rng: RngSource,
                   tracer: Tracer) -> tuple[list[tuple[int, str]], list[CadenceSpec]]: ...

    def build_spans(self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring,
                    arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
                    total_bars: int, content_rng: RngSource, tracer: Tracer) -> PlanSpans: ...


# Keyed by each engine's own `name`, as `composition_model.MODELS` is by each Form's.
ENGINES: dict[str, LineEngine] = {engine.name: engine for engine in (PassageEngine(), GroundLineEngine())}


def line_engine(*, name: object) -> LineEngine:
    """The engine `name` selects -- refused, naming the legal set, unless the registry holds it."""
    assert isinstance(name, str) and name in ENGINES, (
        f"a solo line needs `line_engine:` in its genre file, naming the engine that plans and draws "
        f"its line: one of {sorted(ENGINES)}. Got {name!r}. Fix the genre file.")
    return ENGINES[name]
