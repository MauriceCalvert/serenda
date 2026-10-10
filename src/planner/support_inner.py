"""The INNER PARTS of a struck support (docs/Tier3_Design/toccata.md S6e, S6e.4, S6f): the members as voices.

Over the support's strikes (one per harmony slot, its bass planned by `planner.support_plan`) each inner part sounds a
HEAD at every strike: a tone of the slot's chord within `_NEAR_HOME` of its drawn home (the formation's: the close
seats there too, S6e.4 F1), never on a key another part sounds. Nothing else is refused (S6f): a head set COSTS one
unit for each
- pair of inner parts out of order (lowest inner < ... < highest: a crossing, L004's cost), and each BEAT a head sounds
  under the bass (it becomes the bass: the harmony is heard over the wrong root, S6f.6);
- head on a raised natural (the leading tone is the runner's), on the chord's seventh, or on the natural of a class the
  next slot raises (a false relation);
- missing third: the chord's third sounding in neither the bass nor a head, where it is not raised (V's third is the
  runner's);
- holding part moving beyond a fourth from its previous head (Bach's inner parts: 44 of 47 moves within a fourth), and at
  a span's first strike after another span (the seam, `InnerRequest.before`) the walking part too;
and the search (`planner.support_inner_search`) adds every checker warning the lines carry (`realizer.support_cost`).

The highest parts HOLD their heads: a common tone across a strike is tied inside a bar and re-struck at the bar line
(915's pedal, re-struck every bar). The LOWEST inner part WALKS (911's tenor): one note every inner value, by step
through the slot's scale from its head into the next head, turning where it has notes to spare (`scale_ways`, the
runner's path rule), the next head about `n // 2 + 1` steps away for `n` values a slot. Every move of a walk is a
STEP, or -- in a support no step-only walk can plan -- once a slot a SKIP OF A THIRD between two tones of its chord
(Bach's, `realizer.support_walk_skips`, S4h), so
its non-chord tones are passing or neighbour notes entered and left by step (S6f.2: his walking-bass ruling keeps beat
consonance and passing-tone treatment hard; a skip off the chord put an unresolved F against a held E, Bob's BLOCKER on
Am/1008). A walk never restates its previous slot's notes (a literal repeat, an ERROR); a passing note on a raised
natural or outside the parts around it costs one, and so does the skip.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product

from common.constants_sweep import CHORD_THIRD_INTERVALS as _THIRD
from common.constants_sweep import CHORD_TONE_INTERVALS as _TRIAD
from common.constants_sweep import INNER_LEAP_MAX as _INNER_LEAP
from common.domain import HarmonicSlot
from common.domain_support import Strike
from playability.playability_hand_reach import ReachBody
from realizer.line_steps import pos_sounding, sounding
from realizer.support_paths import scale_ways
from realizer.support_walk_skips import skip_paths
from register.skeleton import PosMidi, key_pos_midi
from theory.metre import beat_length

_PITCH_CLASSES: int = 12
_NEAR_HOME: int = 12            # a head lies within an octave of its part's drawn home
BRANCH: int = 6                 # head sets tried at each strike
BUDGET: int = 4000              # head sets tried in all

Walk = list[tuple[Fraction, Fraction, int]]


@dataclass(frozen=True)
class InnerRequest:
    strikes: tuple[Strike, ...]
    slots: tuple[HarmonicSlot, ...]           # one per strike
    following: HarmonicSlot | None            # the slot after the span (the close's), for the last strike
    parts: tuple[int, ...]                    # the inner parts, top first
    homes: tuple[int, ...]                    # their drawn home centres, MIDI, top first
    bass_part: int
    value: Fraction                           # the walking part's note value
    runner_gap: int                           # the runner's lowest note sits this far above the alto: reach reserves it
    bar: Fraction                             # a holding part re-strikes at every bar line
    key: str
    body: ReachBody
    metre: tuple[int, int]
    witness: str
    # The SEAM (toccata.md S6h.3): each inner part's last pitch before the span, top first -- read as
    # the first strike's previous heads, so a leap across the seam costs as one inside the span does -- and the notes
    # sounded before it, priced with the span's lines and never emitted. None and empty for the span that opens.
    before: tuple[int, ...] | None = None
    context: dict[int, Walk] = field(default_factory=dict)
    runner_room: int = 0                      # the runner's median gap above the alto (`reserve`)
    runner_heads: tuple[int, ...] = ()        # the runner's heads in each strike (`support_beats.heads_per_strike`)

    def after(self, k: int) -> HarmonicSlot | None:
        return self.following if k == len(self.strikes) - 1 else self.slots[k + 1]


def _raised(slot: HarmonicSlot) -> frozenset[int]:
    return frozenset((pc + 1) % _PITCH_CLASSES for pc in slot.raised_natural_pcs)  # lawcheck: L028


def head_sets(r: InnerRequest, *, k: int) -> list[tuple[int, ...]]:
    """Every head set at strike *k*, top first: chord tones near the homes, no two parts on one key."""
    bass: int = r.strikes[k].bass
    options = [[p for p in range(home - _NEAR_HOME, home + _NEAR_HOME + 1)
                if p != bass and p % _PITCH_CLASSES in r.slots[k].chord_pcs] for home in r.homes]  # lawcheck: L028
    return [h for h in product(*options) if len(set(h)) == len(h)]


def head_cost(r: InnerRequest, *, k: int, h: tuple[int, ...], prev: tuple[int, ...] | None) -> int:
    """The units head set *h* at strike *k* costs (module docstring), the walking part's move excepted."""
    slot, nxt = r.slots[k], r.after(k)
    clash: frozenset[int] = frozenset() if nxt is None else nxt.raised_natural_pcs - slot.raised_natural_pcs
    stack: tuple[int, ...] = (r.strikes[k].bass,) + tuple(reversed(h))
    off: int = sum(1 for p in h if p % _PITCH_CLASSES in _raised(slot) | clash  # lawcheck: L028
                   or (p - slot.root_pc) % _PITCH_CLASSES not in _TRIAD)  # lawcheck: L028
    third: frozenset[int] = frozenset(pc for pc in slot.chord_pcs
                                      if (pc - slot.root_pc) % _PITCH_CLASSES in _THIRD) - _raised(slot)  # lawcheck: L028
    missing: int = 1 if third and not any(p % _PITCH_CLASSES in third for p in stack) else 0  # lawcheck: L028
    # A head under the BASS makes it the bass, the harmony heard over the wrong root for as long as it sounds: one
    # unit a beat (S6f.6; Bob's BLOCKER, Gm/1005 b10). A crossing between inner parts is one unit (L004's cost).
    beats: int = int(r.strikes[k].duration / beat_length(metre=r.metre))
    crossed: int = sum(1 for a, b in zip(stack[1:], stack[2:]) if a >= b) + beats * sum(
        1 for p in h if p <= r.strikes[k].bass)
    leaps: int = 0 if prev is None else sum(1 for i, (a, b) in enumerate(zip(h, prev))
                                            if (i < len(h) - 1 or k == 0) and abs(a - b) > _INNER_LEAP)
    return off + missing + crossed + leaps


_CLEAR: int = 2                 # S6qq: a walk's passing note clears the bass by more than a whole step


def walk(r: InnerRequest, *, k: int, head: int, nxt: int | None, below: int, above: int,
         before: tuple[int, ...], skip: bool = False) -> tuple[Walk, int] | None:
    """The walking part's notes over strike *k* and their cost: one every inner value from *head* into *nxt*
    (`scale_ways`), the cheapest path (a passing note on a raised natural, or outside *below*..*above*, costs one) that
    does not restate *before* (the previous slot's pitches: a literal repeat); None where every path does. With *skip*
    (the search's second pass, S4h) a path may skip a third once between tones of the chord, where no step path
    passes. The span's last strike, or a slot shorter than two values, holds its head."""
    s: Strike = r.strikes[k]
    n: int = int(s.duration / r.value)
    if nxt is None or n < 2:
        return [(s.onset, s.duration, head)], 0
    pm: PosMidi = key_pos_midi(key=r.key)
    slot: HarmonicSlot = r.slots[k]
    p0, p1 = pos_sounding(pm=pm, slot=slot, midi=head), pos_sounding(pm=pm, slot=r.slots[k + 1], midi=nxt)
    best: tuple[int, int, tuple[int, ...]] | None = None
    # The step paths, in their own order, then the paths with one consonant skip (S4h): a step path wins wherever one
    # passes, the skip's unit added to the price it is sold at.
    for path, skips in [(p, 0) for p in scale_ways(pm=pm, slot=slot, start=p0, target=p1, n=n + 1)] + [
            (p, 1) for p in (skip_paths(pm=pm, slot=slot, start=p0, target=p1, n=n + 1) if skip else ())]:
        if not skips and any(abs(b - a) != 1 for a, b in zip(path, path[1:])):
            continue                            # a skip off the chord lands a non-chord tone on a beat (S6f.2)
        pitches: tuple[int, ...] = tuple(sounding(pos=q, pm=pm, slot=slot) for q in path[:-1])
        if any(p <= below + _CLEAR for p in pitches[1:]):
            continue                            # a passing note within a step of the bass, or under it (S6qq)
        price: int = skips + sum(1 for q in path[1:-1] if sounding(pos=q, pm=pm, slot=slot) != pm(q)) + sum(
            1 for p in pitches[1:] if not below < p < above)
        if pitches != before and (best is None or (skips, price) < best[:2]):
            best = (skips, price, pitches)
    if best is None:
        return None
    return [(s.onset + i * r.value, r.value, p) for i, p in enumerate(best[2])], best[1]


def want(r: InnerRequest, *, k: int) -> int:
    """How many scale steps the walking part aims to move over strike *k* (module docstring); 0 where it holds."""
    n: int = int(r.strikes[k].duration / r.value)
    return n // 2 + 1 if n >= 2 else 0
