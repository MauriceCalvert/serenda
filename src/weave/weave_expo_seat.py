# Duration convention: whole-note units.

"""The exposition step's lines SEATED JOINTLY (docs/Tier3_Design/toccata/toccata_implement.md S4j).

`weave_place.home_seat` seats each line in its own part, nearest its drawn home, blind to the other parts. The four
homes lie 6-7 semitones apart and a subject or countersubject spans about as much, so each line chosen alone lands
inside its home window and the step still collapses: capriccio Dm/1000's exposition sounded its parts across a median
8 semitones, crossed at 41 % of its moments and met in unisons at 25 % (Bob: "three players packed into one octave
... the entries knot together"). Bach's nineteen four-voice WTC expositions sound theirs across a median 16, adjacent
parts 7 apart, unisons at 5 % of moments and (the median fugue) no crossing.

So a step whose parts all seat by home (the four-voice fugue formations' `apex_above`) is seated as ONE choice: each
line keeps its two in-compass octaves nearest its home, and the step takes the combination with the fewest moments
whose sounding parts cross the parts' order, then the fewest unison moments, then `home_seat`'s own order -- the most
lines JOINING their part's last pitch (W-6), then the least distance from the homes -- so a step with no clash seats
as it did. Crossing and unison are checker WARNINGS, so they rank here and never veto (operator ruling 2026-10-07). A
step with any other part seats line by line, as before.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_place import JOIN_MAX, SEAT_OCTAVES, Band, realized_midis

_SIDES: int = 2             # each line's in-compass octaves nearest its home that the joint choice weighs

Seated = tuple[tuple[Fraction, Fraction, int], ...]


def home_octaves(*, line: WeaveLine, key: str, level: int, compass: Band, centre: int) -> list[tuple[int, int]]:
    """(octave, median) of every in-compass seat of *line*, nearest the home *centre* first (the lower on a tie)."""
    out: list[tuple[int, int]] = []
    for octave in SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        if min(midis) < compass[0] or max(midis) > compass[1]:
            continue
        out.append((octave, sorted(midis)[len(midis) // 2]))
    return sorted(out, key=lambda om: (abs(om[1] - centre), om[0]))


def joint_applies(*, cx: WeaveComplex, voices: list[int]) -> bool:
    """Whether every part of the step seats by its home (module docstring) on SEPARATE players: a hand-spanned body
    (one player's two hands, `WeaveVeto.reach`) keeps the line-by-line seat, as before S4j -- the joint seat was built
    and heard for players packed into one octave, and on one player's hands its Bach-wide spread left C/1002's fugue
    no subject the hands could hold (toccata_implement.md S4o, S4v)."""
    if cx.veto is not None and cx.veto.reach:
        return False
    return cx.apex is not None and bool(voices) and all(v in cx.home_apex for v in voices)


def _timeline(line: WeaveLine, midis: list[int]) -> Seated:
    out: list[tuple[Fraction, Fraction, int]] = []
    at: Fraction = Fraction(0)
    for d, m in zip(line.durations, midis, strict=True):
        out.append((at, d, m))
        at += d
    return tuple(out)


def clashes(placed: dict[int, Seated], order: tuple[int, ...]) -> tuple[int, int]:
    """(moments whose sounding parts cross *order*, moments where two parts sound one pitch), over every onset."""
    crossed: int = 0
    unison: int = 0
    for t in sorted({o for notes in placed.values() for o, _d, _m in notes}):
        pitches: list[int] = [m for p in order if p in placed for o, d, m in placed[p] if o <= t < o + d]
        crossed += any(a < b for a, b in zip(pitches, pitches[1:]))
        unison += len(pitches) != len(set(pitches))
    return crossed, unison


def joint_seats(*, cx: WeaveComplex, lines: list[tuple[WeaveLine, int]], level: int,
                last: dict[int, int]) -> dict[int, int]:
    """Each voice's seat octave for the step's (line, voice) pairs, chosen together (module docstring)."""
    options: list[list[tuple[int, Seated, int, bool]]] = []
    for line, voice in lines:
        found: list[tuple[int, Seated, int, bool]] = []
        for octave, median in home_octaves(line=line, key=cx.key, level=level, compass=cx.compass[voice],
                                           centre=cx.centres[voice])[:_SIDES]:
            midis: list[int] = realized_midis(line, cx.key, octave, level)
            prev: int | None = last.get(voice)
            found.append((octave, _timeline(line, midis), abs(median - cx.centres[voice]),
                          prev is None or abs(midis[0] - prev) <= JOIN_MAX))
        assert found, f"no in-compass seat for {line.name} in part {voice} ({cx.compass[voice]}, {cx.key})"
        options.append(found)
    voices: list[int] = [v for _line, v in lines]

    def rank(choice: tuple[tuple[int, Seated, int, bool], ...]) -> tuple[int, int, int, int, tuple[int, ...]]:
        crossed, unison = clashes(dict(zip(voices, (c[1] for c in choice))), cx.parts.order)
        return (crossed, unison, sum(not c[3] for c in choice), sum(c[2] for c in choice),
                tuple(c[0] for c in choice))

    best = min(product(*options), key=rank)
    return {v: c[0] for v, c in zip(voices, best)}
