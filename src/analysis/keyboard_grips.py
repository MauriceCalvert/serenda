"""Scarlatti's hand chords, one movement at a time: the GRIP facts the grip plan is mined from
(docs/Tier3_Design/scarlatti_grips/design.md S6.3; scarlatti_genre.md S2.8).

A staff is given as its onsets, `{onset_tick: (bar, offset in the bar, {pitch: release_tick})}` -- every pitch, gate
> 0 (the reader drops the zero-gate duplicates, W1-10..13). Per staff:

- the LINE is the upper staff's TOP pitch, the lower staff's BOTTOM (the `_staff_bars` convention the figure plan was
  mined on);
- an onset is ELIGIBLE by `common.grip_eligibility` (its value runs to the bar's next onset or the bar line), and an
  upper onset is HAND-SAFE only where the lower staff sounds: a staff is not a hand, and where the lower staff is silent
  the upper may be both hands (W1-11, W2-01). The upper's counted eligible onsets are its hand-safe ones;
- a GRIP is a hand-safe eligible onset of two or more distinct pitches sharing one release (LOCKSTEP, 0-tick
  tolerance, W2-01) within one hand's span;
- a bar with an eligible onset has a SIGNATURE (its eligible onsets' offsets, hand-safe or not), is OBSERVABLE when
  every one of them is hand-safe, and its GRIPPED are the positions in the signature that carry a grip; each grip has
  a CLASS (`common.grip_classes`) and a context (`analysis.keyboard_grips_shape`: the upper line's role in the expert label and its interval
  below the line; the lower bass's band and its shape);
- each grip's line has a ROLE in the expert label in force (the lower staff's: its bass's role, G3d.2 S2.2), and the
  lower staff's consecutive eligible grips both of a BUILT shape (`LOWER_SHAPES`) give a pair of classes, the
  population a class chain can produce (G3d.2 S1.5).

Pure: the reader (`tools/research/mine_keyboard_texture.py`) owns the database; `analysis.keyboard_grips_table` folds a metre.
"""
from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from analysis.keyboard_grips_shape import Label, line_role
from common.grip_classes import LOWER_SHAPES, band, lower_class, lower_shape, upper_interval
from analysis.keyboard_texture import Figure
from common.domain_model_parts import PITCH_CLASSES
from common.grip_eligibility import is_eligible

StaffOnsets = dict[int, tuple[int, Fraction, dict[int, int]]]
_Onset = tuple[Fraction, int, dict[int, int]]           # (offset in the bar, tick, {pitch: release})
_Seen = tuple[int, int, bool, str]                       # an eligible onset: (tick, line pitch, gripped, class)


@dataclass(frozen=True)
class GripBar:
    """One bar with an eligible onset: its signature, whether every eligible onset is hand-safe, the signature
    positions carrying a grip with each grip's class, and its line (one pitch per onset, for restatement)."""
    bar: int
    signature: tuple[Fraction, ...]
    observable: bool
    gripped: tuple[int, ...]
    classes: tuple[str, ...]
    line: Figure


@dataclass(frozen=True)
class HandGrips:
    """One staff of one movement: its bars with an eligible onset, its counted eligible and gripped onsets (the rate),
    each grip's (context, class) -- upper (line role, interval below the line), lower (bass band, shape) -- and its
    line's role, per pair of consecutive eligible onsets both gripped whether the second kept the first's (lower:
    lumped) class, and (lower) the (class, class) of each such pair whose two shapes are both built."""
    bars: tuple[GripBar, ...]
    eligible: int
    grips: int
    contexts: tuple[tuple[str, str], ...]
    class_pairs: tuple[bool, ...]
    roles: tuple[str, ...]
    built_pairs: tuple[tuple[str, str], ...]


def lockstep(pitches: dict[int, int], *, span: int) -> bool:
    """Two or more distinct pitches, one shared release, within *span* semitones."""
    return len(pitches) >= 2 and len(set(pitches.values())) == 1 and max(pitches) - min(pitches) <= span


def _bars(onsets: StaffOnsets) -> dict[int, list[_Onset]]:
    out: dict[int, list[_Onset]] = defaultdict(list)
    for tick in sorted(onsets):
        bar, offset, pitches = onsets[tick]
        out[bar].append((offset, tick, pitches))
    return out


def _grip_bar(*, bar: int, row: list[_Onset], upper: bool, safe: Callable[[int], bool], bar_length: Fraction,
              grid: Fraction, shortest: Fraction, span: int) -> tuple[GripBar | None, list[_Seen]]:
    """The bar's GripBar (None without an eligible onset) and its eligible onsets."""
    values: list[Fraction] = [b[0] - a[0] for a, b in zip(row, row[1:])] + [bar_length - row[-1][0]]
    chosen: list[_Onset] = [o for o, v in zip(row, values)
                            if is_eligible(offset=o[0], value=v, grid=grid, shortest=shortest)]
    seen: list[_Seen] = []
    for _offset, tick, pitches in chosen:
        line: int = max(pitches) if upper else min(pitches)
        kind: str = upper_interval(line=line, pitches=tuple(pitches)) if upper else lower_shape(tuple(pitches))
        seen.append((tick, line, safe(tick) and lockstep(pitches, span=span), kind))
    if not chosen:
        return None, seen
    gripped: tuple[int, ...] = tuple(i for i, s in enumerate(seen) if s[2])
    return GripBar(bar=bar, signature=tuple(o for o, _t, _p in chosen), observable=all(safe(s[0]) for s in seen),
                   gripped=gripped, classes=tuple(seen[i][3] for i in gripped),
                   line=tuple((o, max(p) if upper else min(p)) for o, _t, p in row)), seen


def _label_at(labels: tuple[Label, ...], ticks: list[int], tick: int) -> Label:
    """The expert label in force at *tick*: the last at or before it (its last `seq`)."""
    index: int = bisect_right(ticks, tick) - 1
    assert index >= 0, f"no expert label at or before tick {tick}: the movement's labels must open it"
    return labels[index]


def staff_grips(*, onsets: StaffOnsets, upper: bool, safe: Callable[[int], bool], labels: tuple[Label, ...],
                bar_length: Fraction, grid: Fraction, shortest: Fraction, span: int) -> HandGrips:
    """The staff's grip facts (module docstring); *safe* says whether an onset tick is hand-safe."""
    bars: list[GripBar] = []
    seen: list[_Seen] = []
    for bar, row in sorted(_bars(onsets).items()):
        found, eligible = _grip_bar(bar=bar, row=row, upper=upper, safe=safe, bar_length=bar_length, grid=grid,
                                    shortest=shortest, span=span)
        bars += [found] if found is not None else []
        seen += eligible
    ticks: list[int] = [label.at_tick for label in labels]
    roles: tuple[str, ...] = tuple(line_role(pc=line % PITCH_CLASSES, label=_label_at(labels, ticks, tick))
                                   for tick, line, gripped, _kind in seen if gripped)
    contexts: tuple[tuple[str, str], ...] = tuple(
        (role if upper else band(line), kind)
        for role, (_tick, line, _gripped, kind) in zip(roles, (s for s in seen if s[2])))
    kinds: list[str | None] = [kind if gripped else None for _t, _l, gripped, kind in seen]
    return HandGrips(bars=tuple(bars), eligible=sum(safe(s[0]) for s in seen), grips=len(contexts),
                     contexts=contexts, class_pairs=_class_pairs(kinds, upper=upper), roles=roles,
                     built_pairs=() if upper else tuple(
                         (lower_class(a), lower_class(b)) for a, b in zip(kinds, kinds[1:])
                         if a in LOWER_SHAPES and b in LOWER_SHAPES))


def _class_pairs(kinds: list[str | None], *, upper: bool) -> tuple[bool, ...]:
    """Per pair of consecutive eligible onsets both gripped (*kinds* None where plain): did the second keep the first's
    class (lower: its shape lumped by `lower_class`)?"""
    classes: list[str | None] = [k if upper or k is None else lower_class(k) for k in kinds]
    return tuple(a == b for a, b in zip(classes, classes[1:]) if a is not None and b is not None)
