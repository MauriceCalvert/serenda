# Degree convention: 1-based (tonic=1, leading tone=7)

"""Where a pin passage's PIN and WALKER may go, in the order the placement tries them
(`docs/Tier3_Design/violin_prelude.md` S11.4; the rules are `passages.yaml`'s).

A pin is a degree of its region (`pin_degrees`) inside the compass and under the apex. The candidates are
ordered by the file's `pin_order`, criteria this module implements by name (`PIN_CRITERIA`, registry
dispatch): `open` -- an open string before a stopped one, so in a pedal passage an open string rings;
`near` -- nearest the lowest home tonic raised by `pin_near`; `tonic` -- the earlier of `pin_degrees`
first. The pitch itself breaks a remaining tie, lower first.

A walker is one note per bar moving `walker_step` scale steps each bar on its region's natural scale,
entering on a member of the region's realised tonic triad (the passage opens on I). Each side of the pin
the file names is tried in its order, entering nearest the pin; a line must lie wholly on its side, inside
the compass and under the apex. Nothing here reads a key's pitch other than through the scale: no pitch
is a literal (L029).
"""
from __future__ import annotations

from composition_model.solo_line_frame_walk import realised_triad
from composition_model.solo_line_walk_anchors import natural_scale
from common.domain_frame import PIN_KINDS, SIDES
from common.domain_frame_rules import PassageRules
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import parse_key

PIN_CRITERIA = ("open", "near", "tonic")
_OPEN, _STOPPED = PIN_KINDS
_BELOW = SIDES[0]
_MIDI = range(128)                  # every MIDI note number a scale can be laid over


def pin_candidates(*, key: str, rules: PassageRules, tonic: int, apex: int, floor: int,
                   open_strings: frozenset[int]) -> list[tuple[int, str]]:
    """Every pin `key` admits, as (pitch, `open` or `stopped`), in the order the placement tries them."""
    scale = natural_scale(parse_key(key))
    degree = {scale[d - 1]: d for d in rules.pin_degrees}
    rank = dict(zip(PIN_CRITERIA, (
        lambda p: p not in open_strings, lambda p: abs(p - tonic - rules.pin_near),
        lambda p: rules.pin_degrees.index(degree[p % PITCH_CLASSES]))))  # lawcheck: L028 pitch-class fold
    found = [p for p in range(floor, apex) if p % PITCH_CLASSES in degree]  # lawcheck: L028 pc fold
    ordered = sorted(found, key=lambda p: tuple(rank[c](p) for c in rules.pin_order) + (p,))
    return [(p, _OPEN if p in open_strings else _STOPPED) for p in ordered]


def scale_pitches(*, key: str) -> tuple[int, ...]:
    """Every MIDI pitch of `key`'s natural scale, rising: what a walker and the surface's gestures step along."""
    return tuple(p for p in _MIDI if p % PITCH_CLASSES in natural_scale(parse_key(key)))  # lawcheck: L028 pc fold


def walkers(*, key: str, pin: int, bars: int, rules: PassageRules, floor: int,
            apex: int) -> list[tuple[str, tuple[int, ...]]]:
    """Every walker line against `pin` over `bars` bars, as (side, pitches), in the order they are tried."""
    scale = scale_pitches(key=key)
    tonic_triad = realised_triad(key=key, root=natural_scale(parse_key(key))[0])
    out = []
    for side in rules.walker_sides:
        entries = sorted((p for p in scale if (p < pin if side == _BELOW else p > pin)
                          and p % PITCH_CLASSES in tonic_triad), key=lambda p: abs(p - pin))  # lawcheck: L028 pc fold
        for entry in entries:
            at = scale.index(entry)
            line = tuple(scale[at + rules.walker_step * k] for k in range(bars)
                         if 0 <= at + rules.walker_step * k < len(scale))
            beside = all(p < pin for p in line) if side == _BELOW else all(p > pin for p in line)
            if len(line) == bars and beside and floor <= min(line) and max(line) <= apex - 1:
                out.append((side, line))
    return out
