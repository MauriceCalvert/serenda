"""The rule slice of a GROUND LINE: one solo line implying a harmonic ground, statement after statement
(`docs/Tier3_Design/chaconne/_readme.md` S8).

A slice holds six authored files -- `form`, `ground`, `harmony`, `texture`, `figure`, `similarity` -- each held
to the record discipline (`solo_line_frame_records.checked`). This module loads them and refuses, naming the
fix, any slice whose files disagree with each other: an arc longer than the statement count, a family with no
option for a mode a row can sound in, a path that misses the cadence, a rate the textures lack, a moving rate
without a contour pool. Nothing is repaired (L021).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants_duration import VALID_DURATIONS
from composition_model.solo_line_frame_records import checked, value_of

_FILES = ("form", "ground", "harmony", "texture", "figure", "similarity")
_UNITS: dict[str, int] = {"twelfth": 12, "twentyfourth": 24}
_BAR_UNIT = "bar"
_MODES = frozenset({"minor", "major"})
_TEXTURES = frozenset({"chordal", "running", "arpeggiated", "bariolage"})
_PITCH_CLASSES = 12
_SHARE_TOLERANCE = 1e-6


@dataclass(frozen=True)
class GroundLineRules:
    """The six checked rule files of one slice, keyed by file stem."""

    docs: dict[str, dict]

    def value(self, stem: str, *path: str) -> object:
        return value_of(doc=self.docs[stem], path=path, where=f"{stem}.yaml")


def rate_cycle(*, rate: dict, beats_per_bar: int) -> tuple[Fraction, tuple[Fraction, ...]]:
    """A rate's repeating cycle in beats and its onsets inside it, in beats: one beat, or one bar for `bar` units."""
    if rate["unit"] == _BAR_UNIT:
        return Fraction(beats_per_bar), tuple(Fraction(o) for o in rate["bar"])
    assert rate["unit"] in _UNITS, f"texture.yaml: a rate's unit is {_BAR_UNIT} or one of {sorted(_UNITS)}, got {rate['unit']}"
    return Fraction(1), tuple(Fraction(o, _UNITS[rate["unit"]]) for o in rate["beat"])


def load_ground_line_rules(*, slice_dir: Path) -> GroundLineRules:
    """The slice at `slice_dir`, every file checked and every cross-file invariant held."""
    docs = {}
    for stem in _FILES:
        path = slice_dir / f"{stem}.yaml"
        assert path.is_file(), f"{slice_dir}: a ground-line slice holds {stem}.yaml; write it"
        docs[stem] = checked(doc=yaml.safe_load(path.read_text(encoding="utf-8")), path=str(path))
    rules = GroundLineRules(docs=docs)
    _check_form(rules=rules)
    _check_ground(rules=rules)
    _check_texture(rules=rules)
    assert isinstance(rules.value("similarity", "run"), int) and rules.value("similarity", "run") > 0, (
        f"{slice_dir}/similarity.yaml: `run` is a positive count of tokens")
    return rules


def _check_form(*, rules: GroundLineRules) -> None:
    count = rules.value("form", "statement", "count")
    sections = rules.value("form", "sections")
    arc = rules.value("form", "arc")
    assert sum(s["statements"] for s in sections) == count, (
        f"form.yaml: the sections hold {sum(s['statements'] for s in sections)} statements, the count is {count}")
    assert [row["statement"] for row in arc] == list(range(1, count + 1)), (
        f"form.yaml: the arc lists statements 1..{count} in order, one row each")
    reprise = rules.value("form", "reprise")
    assert reprise["statement"] == count and arc[reprise["sounds"] - 1]["family"] == arc[-1]["family"], (
        "form.yaml: the reprise is the last statement and sounds a statement of its own family")
    points = rules.docs["form"]["high_points"]
    named = {row["high_point"] for row in arc if "high_point" in row}
    assert named <= set(points), f"form.yaml: the arc names high points {sorted(named - set(points))} it lacks"


def _check_ground(*, rules: GroundLineRules) -> None:
    windows = rules.value("ground", "windows")
    cadence = rules.value("ground", "cadence")
    families = rules.docs["ground"]["families"]
    for name, options in families.items():
        for option in options:
            path, modes = option["value"]["path"], set(option["value"]["modes"])
            assert len(path) == windows and all(0 <= d < _PITCH_CLASSES for d in path), (
                f"ground.yaml: family {name} path {path} holds {windows} degrees in 0..{_PITCH_CLASSES - 1}")
            assert path[cadence["window"]] == cadence["degree"], (
                f"ground.yaml: family {name} path {path} misses the cadence degree {cadence['degree']}")
            assert modes and modes <= _MODES, f"ground.yaml: family {name} modes {sorted(modes)} not in {sorted(_MODES)}"
    for row in rules.value("form", "arc"):
        family = row["family"]
        assert family in families, f"form.yaml: statement {row['statement']} names family {family} ground.yaml lacks"
        served = {m for option in families[family] for m in option["value"]["modes"]}
        assert served == _MODES, (
            f"ground.yaml: family {family} serves {sorted(served)}; any key may be home, so it needs both modes")


def _check_texture(*, rules: GroundLineRules) -> None:
    rates = rules.docs["texture"]["rates"]
    pools = rules.docs["figure"]["pools"]
    sizes = rules.value("texture", "stop_sizes")
    assert abs(sum(sizes.values()) - 1) < _SHARE_TOLERANCE, f"texture.yaml: stop_sizes {sizes} sum to 1"
    beats_per_bar, beat_unit = rules.value("form", "metre")
    for name, record in rates.items():
        cycle, onsets = rate_cycle(rate=record["value"], beats_per_bar=beats_per_bar)
        lengths = {(b - a) / beat_unit for a, b in zip(onsets, onsets[1:] + (cycle,))}
        assert lengths <= VALID_DURATIONS, (
            f"texture.yaml: rate {name} lasts {sorted(lengths - VALID_DURATIONS)} of a whole note, which no legal "
            f"duration holds (L006); state its onsets on the legal lattice")
    for row in rules.value("form", "arc"):
        rate, texture = row["rate"], row["texture"]
        assert rate in rates, f"form.yaml: statement {row['statement']} rate {rate} is not in texture.yaml rates"
        assert texture in _TEXTURES, f"form.yaml: statement {row['statement']} texture {texture} not in {sorted(_TEXTURES)}"
        if texture != "running":
            continue
        pool = pools.get(rate, {}).get("value")
        pool = pools.get(pool, {}).get("value") if isinstance(pool, str) else pool
        assert isinstance(pool, list) and pool, f"figure.yaml: the running rate {rate} needs a contour pool"
