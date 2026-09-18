"""The solo line's plan material: its model file, its degree walk, and a skeleton figure.

A SOLO LINE is one sounding voice that carries its own harmony -- the texture of Bach's cello
preludes (`docs/Tier3_Design/cello_prelude.md` section 8). Three things live here, all of them
DATA-driven, because the design's numbers are mined and promoted (ruling R7):

  * the model plan -- one Bach prelude's architecture, drawn per piece (ruling R4). The genre names
    its directory through `plan_models:`, never this module (M010: code may not name a genre);
  * the degree walk -- where a root goes next, drawn from the promoted transition counts;
  * the figure -- S1 SKELETON ONLY. One diatonic arpeggio per bar, alternating direction, seated in
    the instrument's band. It exists so the one-voice pipeline can be proven end to end; section
    8.4's real line (tiles drawn by graded distance, re-fitted, with the seam carrying the leap)
    lands at S4 and replaces `bar_figure` alone.
"""
from __future__ import annotations

import os
from fractions import Fraction

import yaml

from rng import RngSource
from register.skeleton import key_pos_midi

_MODELS_DIR = ("data", "models")
_GRAMMAR = ("data", "grammars", "cello_prelude", "walk_degrees.yaml")
_MAJOR_PATH = ("degree_grammar", "major_regions", "family")
_DEGREE_NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII")
_TRIAD_STEPS = (0, 2, 4)            # diatonic positions of a triad above its root
_OCTAVE_POSITIONS = 7               # diatonic positions in an octave
_SEMITONES_PER_OCTAVE = 12


def _repo_root() -> str:
    return os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def model_plans(*, slice_name: str) -> tuple[dict, ...]:
    """Every model plan in `data/models/<slice_name>/`, by filename, newest ruling first.

    The slice is named by the genre file, so this module never names a genre (M010)."""
    assert slice_name and "/" not in slice_name and "\\" not in slice_name and slice_name not in (
        ".", ".."), f"plan_models {slice_name!r} must be a plain directory name"
    root = os.path.join(_repo_root(), *_MODELS_DIR, slice_name)
    assert os.path.isdir(root), f"no model directory {root!r}; the genre's plan_models names it"
    names = sorted(n for n in os.listdir(root) if n.endswith(".yaml") and not n.startswith("_"))
    assert names, f"{root} holds no model plan; a solo line follows one Bach piece (ruling R4)"
    plans = []
    for name in names:
        with open(os.path.join(root, name), encoding="utf-8") as handle:
            raw = yaml.safe_load(handle)
        assert isinstance(raw, dict) and isinstance(raw.get("identity"), dict), (
            f"{name}: a model plan needs an `identity` mapping (bwv, bars, metre, home_mode)")
        plans.append(raw)
    return tuple(plans)


def draw_model_plan(*, slice_name: str, rng: RngSource) -> dict:
    """One model plan per piece (ruling R4): the architecture is followed, never recombined."""
    plans = model_plans(slice_name=slice_name)
    return plans[rng.randrange(len(plans))]


def model_bars(*, plan: dict) -> int:
    """The model piece's own bar count -- the length a composition following it takes (R4)."""
    bars = plan["identity"].get("bars")
    assert isinstance(bars, int) and bars > 0, (
        f"model {plan['identity'].get('bwv')!r}: `identity.bars` must be the mined bar count, "
        f"got {bars!r}")
    return bars


def _transitions() -> dict[str, dict[str, int]]:
    """`degree -> {next degree: count}` from the promoted major-region grammar."""
    path = os.path.join(_repo_root(), *_GRAMMAR)
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    for key in _MAJOR_PATH:
        assert isinstance(raw, dict) and key in raw, f"{path}: no `{'.'.join(_MAJOR_PATH)}` block"
        raw = raw[key]
    table = {n: raw[f"{n}_to"]["value"] for n in _DEGREE_NUMERALS if f"{n}_to" in raw}
    assert table, f"{path}: the major-region grammar states no transition"
    return table


def walk_degrees(*, bars: int, rng: RngSource) -> tuple[int, ...]:
    """One root degree per bar, walked through the promoted counts (one chord per bar, S2.2).

    The walk starts on the tonic and draws each next degree in proportion to how often Bach's
    hand-read roots make that move. A degree the table does not leave returns to the tonic."""
    assert bars > 0, f"a solo line needs at least one bar, got {bars}"
    table = _transitions()
    degrees = [1]
    while len(degrees) < bars:
        options = table.get(_DEGREE_NUMERALS[degrees[-1] - 1], {})
        if not options:
            degrees.append(1)
            continue
        names = sorted(options)
        weights = [int(options[n]) for n in names]
        assert all(w > 0 for w in weights), f"a transition count must be positive: {options}"
        pick = rng.randrange(sum(weights))
        running = 0
        chosen = names[-1]
        for name, weight in zip(names, weights):
            running += weight
            if pick < running:
                chosen = name
                break
        degrees.append(_DEGREE_NUMERALS.index(chosen) + 1)
    return tuple(degrees)


def bar_figure(
    *, degree: int, key: str, notes_per_bar: int, rising: bool, low: int, high: int,
) -> tuple[tuple[int, int], ...]:
    """S1 SKELETON: one bar as `(natural midi, diatonic degree)` pairs -- a triad arpeggio.

    Seated by octave so the whole bar sits inside [low, high]. The real line (section 8.4) draws a
    tile by graded distance and re-fits it; this stands in until S4 so the pipeline can be proven."""
    assert notes_per_bar > 0, f"a bar needs at least one note, got {notes_per_bar}"
    assert low < high, f"the instrument band is empty: [{low}, {high}]"
    to_midi = key_pos_midi(key)
    positions = [
        (degree - 1) + _TRIAD_STEPS[i % len(_TRIAD_STEPS)]
        + _OCTAVE_POSITIONS * (i // len(_TRIAD_STEPS))
        for i in range(notes_per_bar)
    ]
    midis = [to_midi(p) for p in positions]
    # Seat by whole octaves, computed rather than walked (L011: a loop would need a ceiling).
    up = max(0, -(-(low - min(midis)) // _SEMITONES_PER_OCTAVE))
    shift = up * _SEMITONES_PER_OCTAVE
    over = max(midis) + shift - high
    shift -= max(0, -(-over // _SEMITONES_PER_OCTAVE)) * _SEMITONES_PER_OCTAVE
    seated = [m + shift for m in midis]
    assert low <= min(seated) and max(seated) <= high, (
        f"a {notes_per_bar}-note arpeggio on degree {degree} of {key} does not fit "
        f"[{low}, {high}]: it spans {max(midis) - min(midis)} semitones")
    pairs = [(m, (p % _OCTAVE_POSITIONS) + 1) for m, p in zip(seated, positions)]
    return tuple(pairs if rising else list(reversed(pairs)))


def bar_onsets(*, bar: int, bar_length: Fraction, notes_per_bar: int) -> tuple[Fraction, ...]:
    """The onsets of an evenly divided bar."""
    step = bar_length / notes_per_bar  # lawcheck: L028 a bar over its notes IS their spacing
    start = (bar - 1) * bar_length
    return tuple(start + step * i for i in range(notes_per_bar))
