# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One bar's BITSETS over its nodes (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.3, folds S8.14.9).

Bit i is the bar's node i (pass 0's enumeration order). Per walk onset t and walk pitch p, memoised:
- ``admit`` -- the nodes under which a walk note is treated (``weave_walk_against._treated``): a CONSTRAINED one (on
  the beat; or off it, no chord tone and not passing by step) consonant with every judged spelling of each run part's
  sounding note (``weave_ep_sound.readings``), the interval read from the lower note as the law reads it; and ANY
  walk note consonant with every resolution struck under it in the landing bar (S8.14.11);
- ``clean`` -- the nodes no upper note of which sounds at or below p there (a crossing or a unison costs at least one);
- ``spaced`` -- the nodes whose lowest upper note lies a fourth or more above p (SPACING, at a seat).
Per slot: his R23 (``weave_leading_tone``) -- for a minor dominant slot starting in the bar, the nodes that keep its
leading tone whatever the walk does (they surely attack the raise, or nothing attacks the natural, the planned context
included); a walk sounding the raise there admits every node. And the spelling's WITNESS: per (slot start, pitch
class), the nodes a walk note there would re-spell (``weave_ep_nodes.witnessed``); and ONE MODE A SLOT (R3, S8.14.11):
per (slot start, natural pitch class), the nodes sounding that natural, which a walk note sounding its raise there
refuses (``weave_ep_nodes.naturals``). ``le[v]``: the nodes whose R7
inside the node is at most v -- the cheapest admitted node's cost is the least v whose mask meets the admitted set.
"""
from dataclasses import dataclass, field
from fractions import Fraction

from common.ticks import Ticks
from weave.weave_ep_nodes import Node
from weave.weave_ep_spelling import spellings
from weave.weave_ep_sound import Reading, readings
from weave.weave_leading_tone import minor_dominant_natural
from weave.weave_walk_frame import Frame

_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})     # above the lower note, mod 12 (a fourth is not)
_FOURTH: int = 5


@dataclass  # L022-exempt: one bar's tables, filled on first use and read back (pure reads of the frame and nodes)
class BarBits:
    fr: Frame
    u: int
    nodes: list[Node]
    full: int = 0
    le: list[int] = field(default_factory=list)
    witness: dict[tuple[Fraction, int], int] = field(default_factory=dict)
    naturals: dict[tuple[Fraction, int], int] = field(default_factory=dict)  # (slot start, natural pc) -> the nodes
    r23: dict[Fraction, tuple[int, int]] = field(default_factory=dict)    # slot start -> (natural pc, nodes ok)
    groups: dict[int, dict[Reading, int]] = field(default_factory=dict)       # keyed by the walk onset's ticks
    memo: dict[tuple, int] = field(default_factory=dict)

    def _readings(self, t: Ticks) -> dict[Reading, int]:
        if t.ticks not in self.groups:
            got: dict[Reading, int] = {}
            for i, node in enumerate(self.nodes):
                r: Reading = readings(self.fr, node, [t])[t]
                got[r] = got.get(r, 0) | (1 << i)
            self.groups[t.ticks] = got
        return self.groups[t.ticks]

    def admit(self, t: Ticks, p: int, constrained: bool) -> int:
        key: tuple = ("a", t.ticks, p, constrained)
        if key not in self.memo:
            self.memo[key] = _or(bits for r, bits in self._readings(t).items()
                                 if all(_treated(sound, res, p, constrained) for sound, res in r))
        return self.memo[key]

    def above(self, t: Ticks, p: int, gap: int) -> int:
        """The nodes whose every spelling sounding at *t* lies more than *gap* - 1 semitones above *p*."""
        key: tuple = ("b", t.ticks, p, gap)
        if key not in self.memo:
            self.memo[key] = _or(bits for r, bits in self._readings(t).items() if all(
                sound is None or all(q - p >= gap for q, _j in sound) for sound, _res in r))
        return self.memo[key]

    def clean(self, t: Ticks, p: int) -> int:
        return self.above(t, p, 1)

    def spaced(self, t: Ticks, p: int) -> int:
        return self.above(t, p, _FOURTH)


def _treated(sound, res: tuple[int, ...], p: int, constrained: bool) -> bool:
    """One part's notes at a walk onset treated against walk pitch *p*: a constrained walk note consonant with every
    judged spelling; every walk note consonant with every resolution struck under it (``weave_ep_sound``)."""
    if any(abs(q - p) % 12 not in _CONSONANT for q in res):  # lawcheck: L028 an interval
        return False
    return not constrained or sound is None or all(not j or abs(q - p) % 12 in _CONSONANT for q, j in sound)  # lawcheck: L028 an interval


def _or(items) -> int:
    out: int = 0
    for b in items:
        out |= b
    return out


def bar_bits(fr: Frame, u: int, nodes: list[Node], context: list) -> BarBits:
    """Bar *u*'s tables over *nodes* (module docstring); *context* the planned notes sounding around the episode."""
    bb = BarBits(fr, u, nodes, full=(1 << len(nodes)) - 1)
    worst: int = max((n.r7 for n in nodes), default=0)
    bb.le = [_or(1 << i for i, n in enumerate(nodes) if n.r7 <= v) for v in range(worst + 1)]
    lo: Ticks = (fr.ep.start_bar - 1 + u) * fr.bar
    hi: Ticks = lo + fr.bar
    grid: list[Ticks] = [lo + j * fr.quaver for j in range(fr.bar.ticks // fr.quaver.ticks)]
    bb.groups = {t.ticks: {} for t in grid}
    cache: dict = {}
    for i, n in enumerate(nodes):
        for key in n.raised:
            bb.witness[key] = bb.witness.get(key, 0) | (1 << i)
        for key in n.naturals:
            bb.naturals[key] = bb.naturals.get(key, 0) | (1 << i)
        for t, r in readings(fr, n, grid, cache).items():
            bb.groups[t.ticks][r] = bb.groups[t.ticks].get(r, 0) | (1 << i)
    for slot in fr.plan.harmonic_grid.slots:
        nat: int | None = minor_dominant_natural(slot)
        if nat is not None and fr.start <= slot.start < fr.end and lo <= slot.start < hi:
            bb.r23[slot.start] = (nat, _r23_ok(fr, nodes, slot, nat, context))
    return bb


def _r23_ok(fr: Frame, nodes: list[Node], slot, nat: int, context: list) -> int:
    """The nodes keeping *slot*'s leading tone whatever the walk does (module docstring)."""
    inside = [n for n in context if slot.start <= n.onset < slot.end and n.voice != fr.foundation]
    ctx_nat: bool = any(n.pitch % 12 == nat for n in inside)  # lawcheck: L028 a pitch class
    ctx_raise: bool = any(n.pitch % 12 == (nat + 1) % 12 for n in inside)  # lawcheck: L028 the raise
    out: int = 0
    for i, node in enumerate(nodes):
        # the seating: R23 reads pitch classes, which the node's octave leaves as they are
        attacks = [n for n in node.base.notes if slot.start <= n.onset < slot.end]
        forms = [{q % 12 for q in spellings(fr, n, True)} for n in attacks]  # lawcheck: L028 pitch classes
        maybe_nat: bool = ctx_nat or any(nat in f for f in forms)
        sure_raise: bool = ctx_raise or any(f == {(nat + 1) % 12} for f in forms)  # lawcheck: L028 the raise
        out |= (1 << i) if sure_raise or not maybe_nat else 0
    return out
