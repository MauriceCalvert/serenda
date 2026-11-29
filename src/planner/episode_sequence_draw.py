"""Woven EPISODES draw their sequence step (step 3 of nvoice_remaining, 2026-10-03; design
output/episodes/design_episode_types.md).

Blind Bob on the woven genres: "every episode is the same downhill ladder" (organ trio C 5), "the see-saw episode figure"
(fugue4), "goes round in circles" (trio G 1). The weave marched every gap a diatonic step per half bar, its direction
the bar's parity, whatever the plan said; J. S. Bach varies the sequence episode to episode -- its commonest is the
falling fifth, and a run's step repeats in the next run only 15-29% of the time at the bar
(`tools/research/mine_episode_sequences.py` -> data/mined/nvoice/episode_sequences/episode_sequences.yaml).

So where a genre names `episode_sequences: <slice>`, EVERY episode is a sequence (`planner.progression_planner`): its
per-unit step drawn here from the slice's BAR-unit run steps, one of the four register-safe types -- a folded fifth
either way (+3 the falling fifth, its line alternating with the octave complement: `sequence_offset`) or a step either
way (admissible only while the line's drift stays inside `EPISODE_DRIFT_CAP_DIATONIC`, as a panel's step is) -- and
never the previous episode's step. The thirds (+-2) are not drawn: over a march they leave the parts' bands. The
weave's march then follows the planned roots (`weave.weave_march_plan`), so the grid and the march are one walker.
"""
from __future__ import annotations

import random
from collections.abc import Sequence
from pathlib import Path

import yaml

from common.constants import EPISODE_DRIFT_CAP_DIATONIC, SEED_EPISODE_TYPE_SALT
from common.constants_root import _ROOT

_TABLE: Path = _ROOT / "data" / "mined" / "nvoice" / "episode_sequences" / "episode_sequences.yaml"
_UNIT: str = "bar"                      # the woven statement unit: a bar (a one-bar subject's)
_FOLDED_FIFTH: int = 3
_TYPES: tuple[int, ...] = (3, -3, 1, -1)   # the folded fifth and the step, each way
# A walked sequence panel's own direction (sequence_spans.yaml's device rule: +3 / -1 down, -3 / +1 up).
_DIRECTED: dict[str, frozenset[int]] = {"D.sequence.down": frozenset({3, -1}), "D.sequence.up": frozenset({-3, 1})}


def load_episode_steps(*, slice_name: str, path: Path = _TABLE) -> tuple[tuple[int, int], ...]:
    """The slice's bar-unit run steps among the four types, (step, count), steps in `_TYPES` order."""
    assert slice_name, "an episode draw needs the genre's `episode_sequences` slice; none was named"
    assert path.is_file(), (
        f"missing {path}: the genre names the {slice_name!r} episode slice -- run "
        f"`tools/research/mine_episode_sequences.py --db <canonical.db>`")
    doc: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    slices: object = doc.get("slices") if isinstance(doc, dict) else None
    assert isinstance(slices, dict) and slice_name in slices, (
        f"{path}: no slice {slice_name!r}; its slices are {sorted(slices) if isinstance(slices, dict) else slices}")
    steps: object = ((slices[slice_name] or {}).get(_UNIT) or {}).get("steps")
    assert isinstance(steps, dict) and all(isinstance(steps.get(t), int) and steps[t] > 0 for t in _TYPES), (
        f"{path}: slice {slice_name!r} `{_UNIT}.steps` must count every step of {_TYPES} positively, got {steps!r}")
    return tuple((t, steps[t]) for t in _TYPES)


def lawful_episode_steps(table: Sequence[tuple[int, int]], units: int, device: str) -> list[tuple[int, int]]:
    """The (step, count) rows an episode of *units* units under *device* may draw (module docstring): its device's
    direction (any step off a walked panel), and a step only while its line stays inside the drift cap. The one
    statement of the lawful set: the draw and the plan-fidelity contract (Q2) both read it."""
    way: frozenset[int] = _DIRECTED.get(device, frozenset(_TYPES))
    return [(step, count) for step, count in table
            if step in way and (abs(step) == _FOLDED_FIFTH or abs(step) * (units - 1) <= EPISODE_DRIFT_CAP_DIATONIC)]


def draw_episode_steps(*, units: Sequence[int], slice_name: str, seed: int,
                       devices: Sequence[str] | None = None) -> tuple[int, ...]:
    """One step per episode (each *units* long): weighted by the slice, never the previous episode's, a step of 1
    only while its line stays inside the drift cap (module docstring). A walked sequence PANEL (*devices*) draws only
    in its device's direction -- `D.sequence.down` the falling fifth or the step down, `.up` their reverse -- and, where
    its direction leaves nothing else, may repeat the previous episode's step."""
    table: tuple[tuple[int, int], ...] = load_episode_steps(slice_name=slice_name)
    rng = random.Random(seed + SEED_EPISODE_TYPE_SALT)
    out: list[int] = []
    for i, n in enumerate(units):
        assert n >= 1, f"an episode of {n} units: every episode holds at least one"
        lawful: list[tuple[int, int]] = lawful_episode_steps(table, n, devices[i] if devices is not None else "")
        allowed: list[tuple[int, int]] = [(s, c) for s, c in lawful if not out or s != out[-1]] or lawful
        out.append(rng.choices([s for s, _c in allowed], weights=[c for _s, c in allowed])[0])
    return tuple(out)
