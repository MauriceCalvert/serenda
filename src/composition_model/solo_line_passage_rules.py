"""LOAD the surface a frame's sections sound: the surface half of a slice's `passages.yaml` as `SurfaceRules`
(`docs/Tier3_Design/violin_prelude.md` S11.3, S11.4, S11.5; `cello_prelude_passage.md` S5.4 G1).

Every value comes out of a record the file's record discipline has checked (`solo_line_frame_records.checked`:
witnesses from two pieces or a door tagged with its ruling). This module types them and holds each to what the
code implements and to the frame's own metres:

  * the other rank's re-fit, the summit's resolution and the last bar are ONE named rule each
    (`solo_line_passage_ranks.HOLD`; `solo_line_passage_gesture.DOMINANT`, `RISE`), and a fall's re-fit one of
    `solo_line_passage_ranks.FALL_REFITS` (`least_motion`, V1's; `least_motion_fresh_entry`, C3's) -- a file naming
    another refuses;
  * the figures, the heads and the summit's run are PER-METRE tables (G1, `by_metre`): each states a record for
    exactly the metres the frame's pool draws, keyed by the metre's label (`'3/4'`) -- a key the pool does not
    draw, or a pool metre with no key, refuses. The frame's head POOL is such a table too (G3,
    `solo_line_frame_rules`), so the label is written by this one definition (A007);
  * every figure fills the bar of its metre at the grain, beat by beat -- each beat of a cycle one of the
    metre's beats, the cycle's beats the bar -- and every head of h bars fills h bars; lengths are summed,
    never divided (L028);
  * the figure invariants themselves (a fall's bass clock, the walker on slot 1, the pin at fixed positions, a
    one-beat cycle an open string's only) are the type's own (`SurfaceRules`).

The Q4 class of a head needs a key, so it is held where a head is laid (`solo_line_passage_gesture`).
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache
from typing import TypeVar

from common.domain_frame import PIN_KINDS
from common.domain_passage_rules import Cycle, FigureRules, HeadFigure, Metre, SurfaceRules
from composition_model.solo_line_frame_records import at, checked, value_of
from composition_model.solo_line_passage_gesture import DOMINANT, RISE
from composition_model.solo_line_passage_ranks import FALL_REFITS, HOLD
from composition_model.solo_line_slice import read_grammar
from theory.metre import bar_length, beat_length

_PASSAGES = "passages.yaml"
_PAIR = 2                           # a grain is [numerator, denominator]; a head note [member, steps]
_NOTE = "note"                      # a table's prose beside its metre keys, which no generator reads
_FIGURE_RULES = "figure_rules"      # the figures of the slice's own (S13.10); a slice may state none
_T = TypeVar("_T")


@lru_cache(maxsize=None)
def surface_rules(*, slice_name: str, metres: tuple[Metre, ...]) -> SurfaceRules:
    """The slice's surface, every record checked, every per-metre table naming exactly `metres`, every figure
    and head held to its metre."""
    where = f"{slice_name}/{_PASSAGES}"
    doc = checked(doc=read_grammar(slice_name=slice_name, name=_PASSAGES), path=where)
    grain = value_of(doc=doc, path=("grain",), where=where)
    assert isinstance(grain, list) and len(grain) == _PAIR and all(type(n) is int and n >= 1 for n in grain), (
        f"{where}: grain is [numerator, denominator] of a whole note, got {grain!r}")
    rules = SurfaceRules(
        grain=Fraction(*grain),
        fall=by_metre(doc=doc, path=("figures", "fall"), metres=metres, where=where, read=_cycle),
        pins={kind: by_metre(doc=doc, path=("figures", "pin", kind), metres=metres, where=where, read=_cycle)
              for kind in PIN_KINDS},
        other_refit=value_of(doc=doc, path=("refit", "other"), where=where),
        fall_refit=value_of(doc=doc, path=("refit", "fall"), where=where),
        heads=by_metre(doc=doc, path=("head",), metres=metres, where=where, read=_heads),
        summit_run=by_metre(doc=doc, path=("summit", "run"), metres=metres, where=where, read=value_of),
        resolution=value_of(doc=doc, path=("summit", "resolution"), where=where),
        final=value_of(doc=doc, path=("final",), where=where),
        figure_rules=_figure_rules(doc=doc, where=where))
    assert (rules.other_refit, rules.resolution, rules.final) == (HOLD, DOMINANT, RISE) and (
            rules.fall_refit in FALL_REFITS), (
        f"{where}: refit.other is `{HOLD}`, refit.fall one of {sorted(FALL_REFITS)}, summit.resolution "
        f"`{DOMINANT}` and final "
        f"`{RISE}`, the rules the surface implements; got {rules.other_refit!r}, {rules.fall_refit!r}, "
        f"{rules.resolution!r} and {rules.final!r}")
    assert all(type(run) is int for run in rules.summit_run.values()), (
        f"{where}: summit.run is whole scale steps per metre, got {dict(rules.summit_run)}")
    for metre in metres:
        _fills(rules=rules, metre=metre, where=where)
    return rules


def by_metre(*, doc: dict, path: tuple[str, ...], metres: tuple[Metre, ...], where: str,
             read: Callable[..., _T]) -> dict[Metre, _T]:
    """A PER-METRE table (G1): the node at `path`, keyed by metre label (`'3/4'`), stating exactly the metres the
    frame's pool draws, each entry read by `read` from its own path. A `note` beside the keys is provenance."""
    table, labels = at(doc=doc, path=path, where=where), {f"{beats}/{unit}": (beats, unit) for beats, unit in metres}
    stated = sorted(str(key) for key in table) if isinstance(table, dict) else table
    assert isinstance(table, dict) and set(table) - {_NOTE} == set(labels), (
        f"{where}: `{'.'.join(path)}` states a record for exactly the metres the pool draws, {sorted(labels)}, each "
        f"under its label; got {stated!r} -- add the pool metre's missing key, or drop the key the pool does not draw")
    return {metre: read(doc=doc, path=path + (label,), where=where) for label, metre in labels.items()}


def _figure_rules(*, doc: dict, where: str) -> FigureRules | None:
    """The slice's figure-generation rules (S13.10), or None where it states no `figure_rules` record."""
    if _FIGURE_RULES not in doc:
        return None
    raw = value_of(doc=doc, path=(_FIGURE_RULES,), where=where)
    assert isinstance(raw, dict) and set(raw) == {"fall_classes", "pin_places"} and isinstance(
        raw["fall_classes"], list) and isinstance(raw["pin_places"], list) and all(
        isinstance(p, list) and all(type(n) is int for n in p) for p in raw["pin_places"]), (
        f"{where}: figure_rules is {{fall_classes: [class, ...], pin_places: [[position, ...], ...]}}, got {raw!r}")
    return FigureRules(fall_classes=tuple(raw["fall_classes"]),
                       pin_places=tuple(tuple(p) for p in raw["pin_places"]))


def _cycle(*, doc: dict, path: tuple[str, ...], where: str) -> Cycle:
    """A figure record's value as one tuple of rank names per beat."""
    raw = value_of(doc=doc, path=path, where=where)
    assert isinstance(raw, list) and raw and all(
        isinstance(beat, list) and beat and all(isinstance(rank, str) for rank in beat) for beat in raw), (
        f"{where}: `{'.'.join(path)}` is a list of beats, each a list of rank names, got {raw!r}")
    return tuple(tuple(beat) for beat in raw)


def _heads(*, doc: dict, path: tuple[str, ...], where: str) -> dict[int, HeadFigure]:
    """One metre's openings: each length in bars to its figure record's (member, steps) pairs."""
    heads = at(doc=doc, path=path, where=where)
    assert isinstance(heads, dict) and heads and all(type(bars) is int and bars >= 1 for bars in heads), (
        f"{where}: `{'.'.join(path)}` maps each opening length in bars to its figure record, got {heads!r}")
    return {bars: _head(record=record, where=f"{where}: {'.'.join(path)}.{bars}") for bars, record in heads.items()}


def _head(*, record: object, where: str) -> HeadFigure:
    """A head record's value as (member, steps) pairs, one per note."""
    raw = record.get("value") if isinstance(record, dict) else None
    assert isinstance(raw, list) and raw and all(
        isinstance(pair, list) and len(pair) == _PAIR and all(type(n) is int for n in pair) and pair[0] >= 0
        for pair in raw), f"{where}: a head is a list of [member, steps] pairs, member 0 the highest, got {raw!r}"
    return tuple((member, steps) for member, steps in raw)


def _fills(*, rules: SurfaceRules, metre: Metre, where: str) -> None:
    """Every figure and head of `metre` fills its bars of `metre` at the grain, counted by accumulation."""
    beat, bar = beat_length(metre=metre), bar_length(metre=metre)
    for name, cycle in (("fall", rules.fall[metre]),) + tuple(
            ("pin " + kind, c[metre]) for kind, c in rules.pins.items()):
        assert all(sum(rules.grain for _slot in one) == beat for one in cycle) and sum(
            beat for _one in cycle) == bar, (
            f"{where}: the {name} cycle {cycle} does not fill a bar of {metre[0]}/{metre[1]} beat by beat at the "
            f"grain {rules.grain}")
    for bars, figure in rules.heads[metre].items():
        assert sum(rules.grain for _note in figure) == sum(bar for _bar in range(bars)), (
            f"{where}: the {bars}-bar head has {len(figure)} notes of {rules.grain}, not {bars} bar(s) of "
            f"{metre[0]}/{metre[1]}")
