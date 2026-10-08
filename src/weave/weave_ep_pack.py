"""Pass 2's objective VECTOR packed into three integers (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.4):
the per-term sums compared lexicographically, each term a fixed-width field of one of three keys, the earlier term in
the higher bits -- so adding packed vectors adds the terms, and comparing the key triples compares the vectors
lexicographically. A packing, not a weighting: every field is wide enough for its largest episode sum, asserted.

The terms, in order: COST; PREFERENCES; the AUTHORED plan (the episode's planned varied lap and its planned return,
toccata_implement.md S4c items 2 and 5: each bar's node that departs from them; 0 wherever the plan asks neither, so
every other genre's order is unchanged); kin (the next run's relation to the last, summed); the memory -- NEW before
RETURN, the plays, the recency (the first bar only); the material; prime first; the sustain and oblique complements
(stored as 100 less the percentage, so lower is better); the planned band; the join (semitones); the landing by the
entering part; the landing's approach leap.
"""
from collections.abc import Sequence

TERMS: tuple[str, ...] = ("cost", "prefs", "authored", "kin", "mem_new", "mem_plays", "mem_recent", "material", "inv",
                          "sustain", "oblique", "band", "join", "land_entering", "land_move")
_WIDTHS: tuple[tuple[tuple[str, int], ...], ...] = (
    (("cost", 18), ("prefs", 14), ("authored", 8), ("kin", 10), ("mem_new", 7)),
    (("mem_plays", 14), ("mem_recent", 11), ("material", 8), ("inv", 7), ("sustain", 13)),
    (("oblique", 13), ("band", 12), ("join", 13), ("land_entering", 7), ("land_move", 10)),
)
_HEADROOM: int = 6              # bits above each term's largest value: room for its sum over 64 node and pair terms
Packed = tuple[int, int, int]
ZERO: Packed = (0, 0, 0)


def pack(terms: dict[str, int]) -> Packed:
    """*terms* (missing ones zero) as the three keys."""
    assert set(terms) <= set(TERMS), f"unknown objective terms {sorted(set(terms) - set(TERMS))}"
    out: list[int] = []
    for fields in _WIDTHS:
        key: int = 0
        for name, width in fields:
            v: int = terms.get(name, 0)
            assert 0 <= v < (1 << (width - _HEADROOM)), (
                f"objective term {name}={v} outside its packed field (width {width}): widen it in weave_ep_pack")
            key = (key << width) | v
        out.append(key)
    return out[0], out[1], out[2]


def unpack(p: Packed) -> dict[str, int]:
    """The terms of a packed (summed) vector, for the trace."""
    out: dict[str, int] = {}
    for key, fields in zip(p, _WIDTHS):
        for name, width in reversed(fields):
            out[name] = key & ((1 << width) - 1)
            key >>= width
    return out


def place(name: str) -> tuple[int, int]:
    """(key index, bit offset) of term *name*: a batch adds ``value << offset`` to that key."""
    for i, fields in enumerate(_WIDTHS):
        names: list[str] = [n for n, _w in fields]
        if name in names:
            return i, sum(w for n, w in fields[names.index(name) + 1:])
    assert False, f"unknown objective term {name!r}"


def add(a: Sequence[int], b: Sequence[int]) -> Packed:
    return a[0] + b[0], a[1] + b[1], a[2] + b[2]
