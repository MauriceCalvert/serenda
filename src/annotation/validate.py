"""The annotation validator (annotation.md S9): the label must match the music.

Per project law a validator ships with fixtures it must reject
(`annotation_validate_test.py`): a `Mod` with no supporting harmony, a `PAC` on
a bar the plan closes with a half cadence, a span on a voice the piece does not
have -- each is refused. A checker that has never failed proves nothing. The
checker returns the list of violations (empty == valid); `assert_annotation_valid`
raises on the first, with a message that names the offending label.
"""

from annotation import tonal
from annotation.model import Annotation, LAYER_TONAL, Mark
from common.domain import FormalPlan, ResolvedBrief

_MOD_PREFIX: str = "Mod "
_FINAL_SUFFIX: str = " (final)"
# The cadence types the Tonal channel may carry (definitions.md S"Cadences").
_CADENCE_TYPES: frozenset[str] = frozenset({"PAC", "HC", "IAC", "DC", "PHRYGIAN"})


def _cadence_type(text: str) -> str:
    return text[:-len(_FINAL_SUFFIX)] if text.endswith(_FINAL_SUFFIX) else text


def _check_mark(mark: Mark, plan: FormalPlan) -> str | None:
    """Verify one Tonal mark against the harmonic grid / the plan's cadences."""
    if mark.text.startswith(_MOD_PREFIX):
        key: str = mark.text[len(_MOD_PREFIX):]
        grid_keys: frozenset[str] = tonal.grid_keys_at_bar(
            plan.harmonic_grid, mark.bar, plan.bar_length,
        )
        cadence_keys: frozenset[str] = frozenset(
            c.local_key for c in plan.cadences if c.bar == mark.bar
        )
        if key in grid_keys or key in cadence_keys:
            return None
        return (
            f"Mod {key}@{mark.bar} coincides with no tonal event: the grid sounds "
            f"{sorted(grid_keys)} there and no cadence confirms {key}"
        )
    cadence_type: str = _cadence_type(mark.text)
    if cadence_type not in _CADENCE_TYPES:
        return f"unknown Tonal mark {mark.text!r} at bar {mark.bar}"
    matched: bool = any(
        c.bar == mark.bar and c.cadence_type == cadence_type for c in plan.cadences
    )
    if matched:
        return None
    present: list[str] = [c.cadence_type for c in plan.cadences if c.bar == mark.bar]
    return (
        f"{cadence_type}@{mark.bar} sits on no realised {cadence_type}: the plan "
        f"closes bar {mark.bar} with {present or 'no cadence'}"
    )


def check_annotation(
    *,
    annotation: Annotation,
    plan: FormalPlan,
    brief: ResolvedBrief,
) -> list[str]:
    """Every emitted label verified against the realised plan; the list of
    violations, empty when the annotation is faithful (S9)."""
    violations: list[str] = []
    for mark in annotation.marks:
        if mark.bar > plan.total_bars:
            violations.append(
                f"mark {mark.text!r} sits at bar {mark.bar} past total_bars {plan.total_bars}"
            )
        if mark.layer != LAYER_TONAL:
            continue
        problem: str | None = _check_mark(mark, plan)
        if problem is not None:
            violations.append(problem)
    for bar, key in annotation.header.key_areas:
        grid_keys = tonal.grid_keys_at_bar(plan.harmonic_grid, bar, plan.bar_length)
        confirmed: bool = (
            key in grid_keys
            or key == brief.home_key
            or any(c.bar == bar and c.local_key == key for c in plan.cadences)
            or any(e.bar == bar and e.local_key == key for e in plan.entries)
            or any(ep.start_bar == bar and ep.from_key == key for ep in plan.episodes)
            or any(f.start_bar == bar and f.from_key == key for f in plan.figurations)
        )
        if not confirmed:
            violations.append(f"key area {key}@{bar} is named by no section and unheard in the grid")
    for span in annotation.spans:
        if span.voice >= plan.voice_count:
            violations.append(f"span {span.text!r} on voice {span.voice}: the piece has {plan.voice_count} voices")
        if span.end_bar > plan.total_bars:
            violations.append(f"span {span.text!r} runs to bar {span.end_bar} past total_bars {plan.total_bars}")
    return violations


def assert_annotation_valid(
    *, annotation: Annotation, plan: FormalPlan, brief: ResolvedBrief,
) -> None:
    """Raise on the first violation -- the guard the emitters call before write."""
    violations: list[str] = check_annotation(annotation=annotation, plan=plan, brief=brief)
    assert not violations, (
        "annotation does not match the music (annotation.md S9):\n  "
        + "\n  ".join(violations)
    )
