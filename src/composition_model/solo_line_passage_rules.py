"""LOAD the surface a frame's sections sound: the surface half of a slice's `passages.yaml` as `SurfaceRules`
(`docs/Tier3_Design/violin_prelude.md` S11.3, S11.4, S11.5).

Every value comes out of a record the file's record discipline has checked (`solo_line_frame_records.checked`:
two witnesses or a door tagged with its ruling). This module types them and holds each to what the code
implements and to the frame's own metres:

  * the other rank's re-fit, a fall's re-fit, the summit's resolution and the last bar are ONE named rule each
    (`solo_line_passage_ranks.HOLD`, `LEAST_MOTION`; `solo_line_passage_gesture.DOMINANT`, `RISE`), as the
    plan's `other` and `fall` are -- a file naming another refuses;
  * every figure fills the bar of every metre the frame draws at the grain, beat by beat -- each beat of a
    cycle one of the metre's beats, the cycle's beats the bar -- and every head of h bars fills h bars;
    lengths are summed, never divided (L028);
  * the figure invariants themselves (a fall's bass once on slot 1, the walker on slot 1, the pin at fixed
    positions, a one-beat cycle an open string's only) are the type's own (`SurfaceRules`).

The Q4 class of a head needs a key, so it is held where a head is laid (`solo_line_passage_gesture`).
"""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache

from common.domain_frame import PIN_KINDS
from common.domain_passage_rules import Cycle, SurfaceRules
from composition_model.solo_line_frame_records import at, checked, value_of
from composition_model.solo_line_passage_gesture import DOMINANT, RISE
from composition_model.solo_line_passage_ranks import HOLD, LEAST_MOTION
from composition_model.solo_line_slice import read_grammar
from theory.metre import bar_length, beat_length

_PASSAGES = "passages.yaml"
_PAIR = 2                           # a grain is [numerator, denominator]; a head note [member, steps]


@lru_cache(maxsize=None)
def surface_rules(*, slice_name: str, metres: tuple[tuple[int, int], ...]) -> SurfaceRules:
    """The slice's surface, every record checked, every figure and head held to each of `metres`."""
    where = f"{slice_name}/{_PASSAGES}"
    doc = checked(doc=read_grammar(slice_name=slice_name, name=_PASSAGES), path=where)
    grain = value_of(doc=doc, path=("grain",), where=where)
    assert isinstance(grain, list) and len(grain) == _PAIR and all(type(n) is int and n >= 1 for n in grain), (
        f"{where}: grain is [numerator, denominator] of a whole note, got {grain!r}")
    heads = at(doc=doc, path=("head",), where=where)
    assert isinstance(heads, dict) and heads and all(type(bars) is int and bars >= 1 for bars in heads), (
        f"{where}: head maps each opening length in bars to its figure record, got {sorted(heads)}")
    rules = SurfaceRules(
        grain=Fraction(*grain), fall=_cycle(doc=doc, path=("figures", "fall"), where=where),
        pins={kind: _cycle(doc=doc, path=("figures", "pin", kind), where=where) for kind in PIN_KINDS},
        other_refit=value_of(doc=doc, path=("refit", "other"), where=where),
        fall_refit=value_of(doc=doc, path=("refit", "fall"), where=where),
        heads={bars: _head(record=record, where=f"{where}: head.{bars}") for bars, record in heads.items()},
        summit_run=value_of(doc=doc, path=("summit", "run"), where=where),
        resolution=value_of(doc=doc, path=("summit", "resolution"), where=where),
        final=value_of(doc=doc, path=("final",), where=where))
    assert (rules.other_refit, rules.fall_refit, rules.resolution, rules.final) == (HOLD, LEAST_MOTION, DOMINANT, RISE), (
        f"{where}: refit.other is `{HOLD}`, refit.fall `{LEAST_MOTION}`, summit.resolution `{DOMINANT}` and final "
        f"`{RISE}`, the rules the surface implements; got {rules.other_refit!r}, {rules.fall_refit!r}, "
        f"{rules.resolution!r} and {rules.final!r}")
    assert type(rules.summit_run) is int, f"{where}: summit.run is whole scale steps, got {rules.summit_run!r}"
    for metre in metres:
        _fills(rules=rules, metre=metre, where=where)
    return rules


def _cycle(*, doc: dict, path: tuple[str, ...], where: str) -> Cycle:
    """A figure record's value as one tuple of rank names per beat."""
    raw = value_of(doc=doc, path=path, where=where)
    assert isinstance(raw, list) and raw and all(
        isinstance(beat, list) and beat and all(isinstance(rank, str) for rank in beat) for beat in raw), (
        f"{where}: `{'.'.join(path)}` is a list of beats, each a list of rank names, got {raw!r}")
    return tuple(tuple(beat) for beat in raw)


def _head(*, record: object, where: str) -> tuple[tuple[int, int], ...]:
    """A head record's value as (member, steps) pairs, one per note."""
    raw = record.get("value") if isinstance(record, dict) else None
    assert isinstance(raw, list) and raw and all(
        isinstance(pair, list) and len(pair) == _PAIR and all(type(n) is int for n in pair) and pair[0] >= 0
        for pair in raw), f"{where}: a head is a list of [member, steps] pairs, member 0 the highest, got {raw!r}"
    return tuple((member, steps) for member, steps in raw)


def _fills(*, rules: SurfaceRules, metre: tuple[int, int], where: str) -> None:
    """Every figure and head fills its bars of `metre` at the grain, counted by accumulation."""
    beat, bar = beat_length(metre=metre), bar_length(metre=metre)
    for name, cycle in (("fall", rules.fall),) + tuple(("pin " + kind, c) for kind, c in rules.pins.items()):
        assert all(sum(rules.grain for _slot in one) == beat for one in cycle) and sum(
            beat for _one in cycle) == bar, (
            f"{where}: the {name} cycle {cycle} does not fill a bar of {metre[0]}/{metre[1]} beat by beat at the "
            f"grain {rules.grain}")
    for bars, figure in rules.heads.items():
        assert sum(rules.grain for _note in figure) == sum(bar for _bar in range(bars)), (
            f"{where}: the {bars}-bar head has {len(figure)} notes of {rules.grain}, not {bars} bar(s) of "
            f"{metre[0]}/{metre[1]}")
