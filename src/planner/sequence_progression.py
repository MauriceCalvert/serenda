"""A same-key D.sequence panel as a SEQUENCE: its per-unit step and its harmony (W6 section 3.1).

A walked `D.sequence.down` / `.up` panel inside one key used to transpose nothing
(`transposition_for` -> 0) and draw its half-bar roots independently of any interval, so its
repetitions stood in place: blind Bob, *"The cells are never moved by a fixed interval, so this is
not a sequence"*, and at Bach's 3-5-bar panel spans the checker's `literal_repeat`. Here the panel
repeats ONE model at ONE interval, the way Bach's runs do:

  * **The step** is drawn per UNIT (a bar, or a statement's own bars when it is longer) from the
    slice's floor-3 run histogram for the panel's direction (`sequence_spans.yaml`,
    `pooled.min_bars_3`) -- the audible runs, the same population the panel's span is drawn from.
    It is CONDITIONED on the drift cap: a step of 1 or 2 is admissible only while
    `|step| * (units - 1) <= EPISODE_DRIFT_CAP_DIATONIC`; a folded fifth always is, its line
    alternating with the octave complement (`common.episode_transposition.sequence_offset`).
  * **The harmony** is the model -- one unit's half-bar roots, walked by the same mined grammar as
    every episode -- shifted by the line's offset each unit, so the roots follow the interval. A
    model whose last root would be held into the next unit's first is redrawn (the walk's own
    `max_root_run=1` applied at the seam).

The two-voice diminished-degree withholding does NOT apply: Bach's sequences pass through vii and
ii in two voices, and `chord_not_stated` is a warning, never a gate (2026-08-26).
"""
from __future__ import annotations

import random
from functools import cache
from math import ceil
from pathlib import Path

import yaml

from common.constants import EPISODE_DRIFT_CAP_DIATONIC
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_root import _ROOT
from common.episode_transposition import sequence_offset
from planner.harmonic_grammar import plan_grammar_progression

SEQUENCE_DEVICES: tuple[str, ...] = ("D.sequence.down", "D.sequence.up")
_MINED: Path = _ROOT / "data" / "mined"
_TABLE: str = "sequence_spans.yaml"
# The floor at which a run is heard as a sequence (the table's caveat 3): stated and repeated.
_FLOOR: str = "min_bars_3"
_FOLDED_FIFTH: int = 3
# A two-root model held across its seam is rare (one class of seven); this many redraws of the
# model all holding it means the walk cannot move at this seam, and that is refused, not relaxed.
_MODEL_ATTEMPTS: int = 16
_HALF_BARS_PER_BAR: int = 2


@cache
def load_sequence_steps(
    *, slice_name: str, path: Path | None = None,
) -> dict[str, tuple[tuple[int, int], ...]]:
    """Per sequence device, the floor-3 runs' (step, count) pairs, steps ascending."""
    where: Path = path if path is not None else _MINED / slice_name / _TABLE
    assert where.is_file(), (
        f"missing {where}: the genre's device_grammar names the {slice_name!r} slice, whose sequence "
        f"steps a D.sequence panel draws -- run "
        f"`tools/research/mine_sequence_spans.py --db <canonical.db> --slice {slice_name}`")
    doc: object = yaml.safe_load(where.read_text(encoding="utf-8"))
    floor: object = ((doc or {}).get("pooled") or {}).get(_FLOOR) if isinstance(doc, dict) else None
    assert isinstance(floor, dict), f"{where}: no `pooled.{_FLOOR}` mapping"
    out: dict[str, tuple[tuple[int, int], ...]] = {}
    for device in SEQUENCE_DEVICES:
        steps: object = (floor.get(device) or {}).get("steps")
        assert isinstance(steps, dict) and steps, (
            f"{where}: `pooled.{_FLOOR}.{device}.steps` must be a non-empty step histogram")
        for step, count in steps.items():
            assert isinstance(step, int) and 1 <= abs(step) <= _FOLDED_FIFTH, (
                f"{where}: {device} step {step!r} is not a folded diatonic step in [-3, 3] \\ {{0}}")
            assert isinstance(count, int) and count > 0, (
                f"{where}: {device} step {step} has count {count!r}, not a positive integer")
        out[device] = tuple(sorted(steps.items()))
    return out


def draw_step(
    *, device: str, units: int, table: dict[str, tuple[tuple[int, int], ...]],
    rng: random.Random,
) -> int:
    """The panel's per-unit step, drawn among the steps whose drift the cap admits."""
    assert units >= 1, f"a sequence panel has at least one unit, got {units}"
    admissible: list[tuple[int, int]] = [
        (step, count) for step, count in table[device]
        if abs(step) == _FOLDED_FIFTH or abs(step) * (units - 1) <= EPISODE_DRIFT_CAP_DIATONIC]
    assert admissible, (
        f"no {device} step in {table[device]} keeps {units} units within the drift cap "
        f"{EPISODE_DRIFT_CAP_DIATONIC}: the slice's histogram carries no fifth and no step of 1")
    return rng.choices([s for s, _c in admissible], weights=[c for _s, c in admissible])[0]


def _shift(*, degree: int, offset: int) -> int:
    """A root degree (1-7) moved by a diatonic offset, folded into the octave."""
    return (degree - 1 + offset) % DIATONIC_DEGREE_COUNT + 1


def sequence_progression(
    *, bars: int, unit: int, step: int, key: str, rng: random.Random,
    slots_per_bar: int = _HALF_BARS_PER_BAR,
) -> tuple[int, ...]:
    """The panel's roots: one unit's model, shifted by the line's offset every unit."""
    model: tuple[int, ...] = ()
    for _attempt in range(_MODEL_ATTEMPTS):
        model = plan_grammar_progression(
            bars=slots_per_bar * unit, key=key, rng=rng, close=(), max_root_run=1)
        if (model[-1] - model[0] - step) % DIATONIC_DEGREE_COUNT != 0:
            break
    else:
        assert False, (
            f"{_MODEL_ATTEMPTS} models of the {key} root grammar all held their last root into the "
            f"next unit at step {step}: last {model[-1]}, first {model[0]}")
    slots: int = slots_per_bar * bars
    return tuple(
        _shift(degree=model[i % len(model)],  # lawcheck: L028 a half-bar index split into its unit and its place in the model
               offset=sequence_offset(step=step, unit=i // len(model)))
        for i in range(slots))


def units_of(*, bars: int, unit: int) -> int:
    """How many units a panel of `bars` bars holds (a partial last unit counts)."""
    return ceil(bars / unit)
