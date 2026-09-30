# Degree convention: 1-based (tonic=1, leading tone=7)

"""The library spin's FIGURE operations, the moves that take no material from the head: NEIGH, OSC and ARP
(subject_quality_first.md P5, amended by its addendum, 2026-09-29; operator ruling R4). The line operations (run,
leap-fill, fresh-cell sequence) are `spin_line`; the head restatements are `spin_restate`.

Every operation takes (*, incoming, rng, ctx) and returns the PITCH LEVELS of its notes (level 0 = the head's first
note), or None when the spin table offers it nothing to meet its own minimum from -- the caller redraws or strikes
the kind (L021: refused, never defaulted). Each keeps the operations' CONTRACT by construction: it enters off the
incoming note by an interval drawn from its own entry table with the unison removed (spin_seam.draw_entry, R1),
and it holds no zero interval. Its parameters are drawn from the census at the head's length (ctx.table). It
lays no value (spin_lay does) and applies no seam predicate: the chain draws it under spin_seam.admissible, both
flags False, and redraws what fails (D008) -- so a neighbour turning back onto the incoming note, or a pedal whose
first moving note is the incoming one (x, -x, x across the join, D006), is the seam's refusal, not the operation's.

- NEIGH, `neighbour_levels`: about the ENTERED note a, a neighbour (a, a+d, a), a turn4 (a, a+d, a, a-d) or a
  turn5 (a, a+d, a, a-d, a), the form and the first direction d drawn at the census's shares.
- OSC, `pedal_levels`: a PEDAL only (a, a+m1, a, a+m2, a, ...), never the two-pitch alternation a b a b the census
  counts and never offers (D006). Its length is drawn from the census's pedals (osc.length) and the moving
  voice's direction from osc.direction, restricted to what the length allows (a turning voice needs three moving
  notes). The moving voice STEPS on one side of the pedal, every moving note a third or more from it (the
  census's own bound: a note a step away is the pedal's neighbour, a turn). AUTHORED, because the census
  measures neither: the side, and whether the moving note nearest the pedal lies a third or a fourth from it,
  are drawn evenly, as the addendum's simulation drew them (it moved the voice only away from the pedal and never
  read osc.direction); a turning voice leaves the pedal by step and turns back once, on its last note.
- ARP, `arpeggio_levels`: 3-4 tones of a DRAWN chord (the census's length marginal restricted to 3 and 4). The
  entered note is its first tone: the quality (triad or seventh) is drawn at its mined share, then the root (a
  degree of the home key) at its mined share RESTRICTED to the chords of that quality holding the entered note.
  Each next tone is the nearest chord tone a third or more away in the drawn direction that is not the arpeggio's
  own tone two back (the prototype's and the simulation's reading: its second tone may return to the incoming
  note, x then -x across the join, which D006 does not refuse). The shape is drawn at its mined share (up, down,
  turning); a turning one moves one way, drawn evenly (authored), and reverses on its last interval (the
  addendum's simulation). So its first three tones are three distinct letters: no two of them lie an octave or
  more apart. (Counting the incoming note as two back would break this: after an incoming B, the E-minor
  arpeggio G E G' skips B and sounds C-major letters only.)
  Bob's "outlines a single triad for its entire length" (prize_C_21_20): the head and the arpeggio never lie
  together in one triad. No chord holding a triad that holds every head note is offered -- that triad, and the
  seventh chords containing it, whose 3-4 tones can sound exactly it; any other chord's three distinct letters
  include one outside each such triad. A head sounding one letter lies in three triads, so an arpeggio entered on
  that letter has no chord left and the operation returns None.
"""
import random
from collections.abc import Mapping, Sequence
from typing import TypeVar

from common.constants import DIATONIC_DEGREE_COUNT
from counterpoint.gesture_spin import weighted_key
from counterpoint.spin_seam import SpinContext, draw_entry, line_degrees
from theory.melodic_leap import FIFTH, FOURTH, SECOND, SEVENTH, THIRD

_K = TypeVar("_K")
_NEIGH, _OSC, _ARP = "neigh", "osc", "arp"
_UP, _DOWN, _TURNING = "up", "down", "turning"
_SIGN: dict[str, int] = {_UP: 1, _DOWN: -1}
_SIGNS: tuple[int, ...] = (1, -1)      # a side of the pedal, or a turning figure's first direction: drawn evenly
_FORMS: dict[str, tuple[int, ...]] = {
    "neighbour": (0, SECOND, 0), "turn4": (0, SECOND, 0, -SECOND), "turn5": (0, SECOND, 0, -SECOND, 0)}
_PEDAL_MIN: int = 5                    # the census's shortest pedal, a m1 a m2 a: the pedal struck three times
_TURNING_MOVING_MIN: int = 3           # moving notes a turning voice needs: out, on, back
_NEAREST: tuple[int, ...] = (THIRD, FOURTH)  # the moving note nearest the pedal: drawn evenly (authored)
_ARP_LENGTHS: frozenset[int] = frozenset({3, 4})  # P5: an arpeggio of 3-4 tones, never the octave sweep
_TRIAD: str = "triad"
_STACKS: dict[str, tuple[int, ...]] = {_TRIAD: (0, THIRD, FIFTH), "seventh": (0, THIRD, FIFTH, SEVENTH)}
_ROOTS: range = range(1, DIATONIC_DEGREE_COUNT + 1)


def _draw(counts: Mapping[_K, int], rng: random.Random) -> _K | None:
    """One key of *counts* drawn by its count; None when no key has any."""
    keys: list[_K] = sorted(key for key, count in counts.items() if count > 0)
    return weighted_key(counts, keys, rng) if keys else None


def neighbour_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """NEIGH: a neighbour or a turn about the entered note, at the census's form and direction shares."""
    form: str | None = _draw(ctx.table.offered(_NEIGH, "form"), rng)
    way: str | None = _draw(ctx.table.offered(_NEIGH, "direction"), rng)
    if form is None or way is None:
        return None
    assert form in _FORMS and way in _SIGN, (
        f"the spin table offers neigh form {form!r} going {way!r}: the operation authors the forms {sorted(_FORMS)} "
        f"going {sorted(_SIGN)}")
    axis: int = incoming + draw_entry(operation=_NEIGH, ctx=ctx, rng=rng)
    return [axis + _SIGN[way] * offset for offset in _FORMS[form]]


def _moving(*, count: int, way: str, side: int, nearest: int) -> list[int]:
    """The moving voice's *count* offsets from the pedal, stepping on *side* of it, *nearest* levels from it at
    the closest: away then back once when turning, else rising or falling as *way* says."""
    if way == _TURNING:
        away: list[int] = [nearest + i for i in range(count - 1)]
        return [side * offset for offset in (*away, away[-2])]
    offsets: list[int] = [nearest + i for i in range(count)]
    toward: bool = (_SIGN[way] > 0) != (side > 0)
    return [side * offset for offset in (offsets[::-1] if toward else offsets)]


def pedal_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """OSC: a pedal on the entered note under a stepping moving voice, at the census's pedal lengths and moving
    directions."""
    length: int | None = _draw(ctx.table.offered(_OSC, "length"), rng)
    if length is None:
        return None
    assert length >= _PEDAL_MIN, (
        f"the spin table offers an osc pedal of {length} notes: a pedal is struck at least three times under two "
        f"moving notes ({_PEDAL_MIN} notes or more)")
    count: int = length // 2
    ways: dict[str, int] = {way: n for way, n in ctx.table.offered(_OSC, "direction").items()
            if way != _TURNING or count >= _TURNING_MOVING_MIN}
    way: str | None = _draw(ways, rng)
    if way is None:
        return None
    assert way == _TURNING or way in _SIGN, f"the spin table offers an osc moving direction {way!r}"
    pedal: int = incoming + draw_entry(operation=_OSC, ctx=ctx, rng=rng)
    moving: list[int] = _moving(count=count, way=way, side=rng.choice(_SIGNS), nearest=rng.choice(_NEAREST))
    return [pedal, *(level for offset in moving for level in (pedal + offset, pedal))][:length]


def _chord(root: int, quality: str) -> frozenset[int]:
    """The degrees of the *quality* chord on *root*, both degrees of the home key."""
    assert root in _ROOTS and quality in _STACKS, (
        f"an arp chord is a triad or seventh on a degree 1..7, got {quality!r} on {root!r}")
    return frozenset(line_degrees(levels=_STACKS[quality], opening_degree=root))


def _roots(*, degree: int, quality: str, ctx: SpinContext) -> dict[int, int]:
    """The census's root counts restricted to the *quality* chords holding *degree* and no triad the head lies in."""
    head: set[int] = set(line_degrees(levels=ctx.head_levels, opening_degree=ctx.opening_degree))
    held: list[frozenset[int]] = [triad for triad in (_chord(root, _TRIAD) for root in _ROOTS) if head <= triad]
    return {root: count for root, count in ctx.table.offered(_ARP, "root").items()
            if degree in _chord(root, quality) and not any(triad <= _chord(root, quality) for triad in held)}


def _ways(*, shape: str, length: int, rng: random.Random) -> list[int]:
    """The direction of each of the arpeggio's intervals: one way, or one way reversed on the last."""
    if shape in _SIGN:
        return [_SIGN[shape]] * (length - 1)
    assert shape == _TURNING, f"the spin table offers an arp shape {shape!r}"
    first: int = rng.choice(_SIGNS)
    return [first] * (length - 2) + [-first]


def _tones(*, first: int, chord: frozenset[int], ways: Sequence[int], ctx: SpinContext) -> list[int]:
    """From *first*, each next tone the nearest *chord* tone a third or more away that is not its tone two back."""
    tones: list[int] = [first]
    for way in ways:
        level: int = tones[-1] + way * THIRD
        while (line_degrees(levels=[level], opening_degree=ctx.opening_degree)[0] not in chord
               or level in tones[-2:-1]):
            level += way
        tones.append(level)
    return tones


def arpeggio_levels(*, incoming: int, rng: random.Random, ctx: SpinContext) -> list[int] | None:
    """ARP: 3-4 tones of a drawn chord holding the entered note, at the census's length, shape, quality and root
    shares; never with the head in one triad."""
    length: int | None = _draw(
        {n: count for n, count in ctx.table.offered(_ARP, "length").items() if n in _ARP_LENGTHS}, rng)
    shape: str | None = _draw(ctx.table.offered(_ARP, "shape"), rng)
    quality: str | None = _draw(ctx.table.offered(_ARP, "quality"), rng)
    if length is None or shape is None or quality is None:
        return None
    first: int = incoming + draw_entry(operation=_ARP, ctx=ctx, rng=rng)
    degree: int = line_degrees(levels=[first], opening_degree=ctx.opening_degree)[0]
    root: int | None = _draw(_roots(degree=degree, quality=quality, ctx=ctx), rng)
    if root is None:
        return None
    return _tones(first=first, chord=_chord(root, quality), ways=_ways(shape=shape, length=length, rng=rng), ctx=ctx)
