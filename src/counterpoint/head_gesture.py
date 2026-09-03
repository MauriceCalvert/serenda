# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Character-first head SELECTION (gesture-first design, subject_gesture_first.md sec 10 step 1).

Selects the opening head from the corpus SHOULDER, not its frequency peak: a RESOLVED-LEAP shape
(a diatonic 4th+ with a step-back recovery -- the (0,3,2)/(0,7,6)/(0,-3,-2) class) on a DISTINCTIVE
(non-uniform) opening rhythm, both read from subject_geometry.yaml's head_source. This is the
"select FOR character" the ear asked for, against Stage-G2's frequency-draw (which sampled the
bland mode and was ear-refuted). kopfmotiv_interest RANKS the resolved-leap shapes (never a gate).

Additive behind SG_HEAD_SOURCE (default 'enumerated'; set once at the CLI, inherited by the DCP
worker processes). The pool ASSEMBLY (count round-robin + net-direction alternation) is head_pool's.
"""
import ast
import os
import random
from fractions import Fraction
from functools import lru_cache

import yaml

from common.constants import _ROOT
from counterpoint.duration_window import DurationWindow
from counterpoint.head import Head
from counterpoint.head_pool import _direction_queues, _next_shape
from counterpoint.select import kopfmotiv_interest
from theory.sg_constants import KOPFMOTIV_MIN_POOL

_ENV: str = "SG_HEAD_SOURCE"
_GEOM = _ROOT / "data" / "counterpoint" / "subject_geometry.yaml"
_LEAP: int = 3   # a diatonic 4th+ (|delta pitch-level| >= 3) is a leap (design subject_gesture_first sec 2b)


def head_source_mode() -> str:
    """The active head source ('enumerated' default), read per unit so a DCP worker inherits it."""
    mode: str = os.environ.get(_ENV, "enumerated")
    assert mode in ("enumerated", "gesture"), (
        f"{_ENV} must be 'enumerated' or 'gesture', got {mode!r}")
    return mode


def set_head_source_mode(mode: str) -> None:
    """Select the head source for this process AND its future worker children (sets the env)."""
    assert mode in ("enumerated", "gesture"), (
        f"head source must be 'enumerated' or 'gesture', got {mode!r}")
    os.environ[_ENV] = mode


@lru_cache(maxsize=1)
def _load() -> tuple[dict[int, list[tuple[int, ...]]], dict[int, list[tuple[Fraction, ...]]]]:
    """(shapes per note count, opening rhythms per note count) from head_source; parsed once."""
    assert _GEOM.is_file(), f"missing {_GEOM}; run tools/corpus/build_subject_geometry.py"
    src = yaml.safe_load(_GEOM.read_text(encoding="utf-8")).get("head_source")
    assert src, f"{_GEOM} has no head_source section; regenerate it"
    shapes = {int(k.removeprefix("head")): [tuple(ast.literal_eval(s)) for s in t["distribution"]]
              for k, t in src["head_shape_top"].items()}
    rhythms = {int(k.removeprefix("first")):
               [tuple(Fraction(x) for x in r.split("|")) for r in t["distribution"] if "irregular" not in r]
               for k, t in src["opening_rhythm_firstN"].items()}
    return shapes, rhythms


def _resolved_leap(levels: tuple[int, ...]) -> bool:
    """A leap (a diatonic 4th+) with a step-back recovery on the next interval -- the spec's
    'characteristic leap + recovery', falsifiable on pitch-levels (design sec 2b, fork 1)."""
    iv = [b - a for a, b in zip(levels, levels[1:])]
    for i, x in enumerate(iv):
        if abs(x) >= _LEAP and i + 1 < len(iv):
            nxt = iv[i + 1]
            if 1 <= abs(nxt) <= 2 and (nxt > 0) != (x > 0):
                return True
    return False


def _distinctive(rhythm: tuple[Fraction, ...]) -> bool:
    """A non-uniform opening rhythm (not the all-equal mode) -- the 'surprising rhythm' shoulder."""
    return len(set(rhythm)) > 1


def _character_queues(
    window: DurationWindow, contour: str,
) -> tuple[dict[int, dict[int, list[tuple[int, ...]]]], dict[int, list[tuple[Fraction, ...]]]]:
    """Per note count: the resolved-leap shapes as direction-split queues (kopfmotiv_interest order),
    and the distinctive window-legal opening rhythms. Counts with neither are absent."""
    shapes, rhythms = _load()
    legal = frozenset(window.legal_durations)
    rhy = {n: [r for r in rhythms.get(n, []) if _distinctive(r) and all(d in legal for d in r)]
           for n in shapes}
    queues: dict[int, dict[int, list[tuple[int, ...]]]] = {}
    for n in sorted(shapes):
        chars = sorted((s for s in shapes[n] if _resolved_leap(s)),
                       key=lambda s: -kopfmotiv_interest(list(s), contour=contour))
        if chars and rhy[n]:
            queues[n] = _direction_queues(chars)
    assert queues, "no resolved-leap head has a distinctive window-legal rhythm -- widen the window"
    return queues, rhy


def gesture_head_pool(
    *, window: DurationWindow, start_degree: int, contour: str = "mixed",
    pool_size: int = KOPFMOTIV_MIN_POOL, rng: random.Random,
) -> list[Head]:
    """The character head pool: resolved-leap shapes x distinctive rhythms, ranked by
    kopfmotiv_interest (a rank key), assembled with head_pool's count round-robin + direction
    alternation. *rng* is accepted for signature parity with head_pool (selection is deterministic)."""
    assert 1 <= start_degree <= 7, f"start_degree {start_degree} outside [1,7]"
    queues, rhy = _character_queues(window=window, contour=contour)
    counts = sorted(queues)
    pool: list[Head] = []
    prefer = {n: 1 for n in counts}
    ix = {n: 0 for n in counts}
    while len(pool) < pool_size:
        added = False
        for n in counts:
            if len(pool) >= pool_size:
                break
            shape = _next_shape(queues[n], prefer[n])
            if shape is None:
                continue
            prefer[n] = -prefer[n]
            rhythm = rhy[n][ix[n] % len(rhy[n])]
            ix[n] += 1
            degrees = tuple(((start_degree - 1 + pl) % 7) + 1 for pl in shape)
            pool.append(Head(degrees=degrees, pitch_levels=shape, durations=rhythm))
            added = True
        if not added:
            break
    assert pool, "the gesture head pool is empty -- no resolved-leap head, which cannot happen"
    return pool
