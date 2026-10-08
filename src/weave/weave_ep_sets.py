# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The episode's run nodes and their bitsets, read by pass 1 per CONTENT (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3, folds S8.14.9).

``episode_sets`` builds pass 0: every lapped bar's run nodes (``weave_ep_nodes``), the landing bar's
(``weave_ep_land``), and each bar's tables (``weave_ep_bits``). ``Sets.of`` gives a content's bitsets per bar it
sounds in -- (admitted, clean, spaced) -- reading each walk note: the treatment table where the note is CONSTRAINED
(on the beat; or off it, no chord tone of its slot and not passing by step, its neighbours read inside the content's
line), the clean table at every note, the spaced table at its seat; his R23 where the content sounds in a minor
dominant slot without its raise; the witness of every note; and one mode a slot -- a walk note sounding a raised
natural refuses the nodes sounding that natural in its slot (R3, S8.14.11). The first content also reads the foundation's note
before the walk where it sounds inside the episode (Y6). ``bound`` is a bar's lower bound on the uppers' cost under
a content pair's bitsets; ``unspaced`` its spacing preference.
"""
from collections.abc import Sequence
from dataclasses import dataclass, field

from common.ticks import time_ticks
from weave.weave_ep_bits import BarBits, bar_bits
from weave.weave_ep_content import Content, walking
from weave.weave_ep_land import landing_nodes
from weave.weave_ep_nodes import run_nodes
from weave.weave_run_rank import RunMemory
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote

Bits3 = tuple[int, int, int]            # (admitted, clean, spaced)
_STEP_MAX: int = 2


@dataclass  # L022-exempt: one episode's bitsets per content, filled on first use (pure reads of the bars)
class Sets:
    fr: Frame
    bars: list[BarBits]
    before: list[BassNote]
    walked: frozenset[int] = frozenset()         # the bars earlier episodes walked (S8.14.12)
    memo: dict[Content, dict[int, Bits3]] = field(default_factory=dict)

    def of(self, c: Content) -> dict[int, Bits3]:
        if c not in self.memo:
            self.memo[c] = _content_bits(self, c)
        return self.memo[c]

    def bound(self, bar: int, admit: int, clean: int) -> int:
        le: list[int] = self.bars[bar].le
        cheapest: int = next(v for v, m in enumerate(le) if admit & m)
        return min(cheapest + 1, next((v for v, m in enumerate(le) if admit & clean & m), cheapest + 1))

    def unspaced(self, admit: int, spaced: int) -> int:
        return int(not admit & spaced)


def episode_sets(fr: Frame, memory: RunMemory, before: list[BassNote]) -> Sets:
    """Pass 0 over the episode (module docstring)."""
    context: list = list(fr.before) + list(fr.after)
    bars: list[BarBits] = [bar_bits(fr, u, run_nodes(fr, u, memory) if u < fr.ep.bars - 1 else landing_nodes(fr),
                                    context) for u in range(fr.ep.bars)]
    return Sets(fr, bars, before, memory.walked)


def constrained(fr: Frame, n: BassNote, prev: BassNote | None, nxt: BassNote | None) -> bool:
    """The treatment law reads *n* against the uppers' chord tones (``weave_walk_against._treated``)."""
    if n.onset.ticks % fr.beat.ticks == 0:
        return True
    if n.pitch % 12 in fr.slot(n.onset).chord_pcs:  # lawcheck: L028 a pitch class
        return False
    return prev is None or nxt is None or abs(n.pitch - prev.pitch) > _STEP_MAX or abs(nxt.pitch - n.pitch) > _STEP_MAX


def _content_bits(sets: Sets, c: Content) -> dict[int, Bits3]:
    fr = sets.fr
    head: list[BassNote] = list(sets.before[-1:]) if c.k == walking(fr)[0] else []
    line: list[BassNote] = head + list(c.line)
    start: int = fr.start.ticks
    judged: list[int] = [i for i, n in enumerate(line) if n not in c.arrival and n.onset.ticks >= start]
    out: dict[int, list[int]] = {}
    for i in judged:
        n: BassNote = line[i]
        u: int = fr.bar_index(n.onset)
        bb: BarBits = sets.bars[u]
        bits = out.setdefault(u, [bb.full, bb.full, bb.full])
        nb = constrained(fr, n, line[i - 1] if i else None, line[i + 1] if i + 1 < len(line) else None)
        slot = fr.slot(n.onset)
        bits[0] &= bb.admit(n.onset, n.pitch, nb) & ~bb.witness.get((slot.start, n.pitch % 12), 0)  # lawcheck: L028 a pitch class
        natural: int = (n.pitch - 1) % 12  # lawcheck: L028 the natural below a raise
        if natural in slot.raised_natural_pcs:
            bits[0] &= ~bb.naturals.get((slot.start, natural), 0)
        bits[1] &= bb.clean(n.onset, n.pitch)
        if n.onset.ticks in fr.half_set:
            bits[2] &= bb.spaced(n.onset, n.pitch)
    for u, bits in out.items():
        bits[0] &= _leading(fr, sets.bars[u], [line[i] for i in judged])
    return {u: (b[0], b[1], b[2]) for u, b in out.items()}


def _leading(fr: Frame, bb: BarBits, walk: Sequence[BassNote]) -> int:
    """His R23 in bar *bb*: the nodes admitted in each minor dominant slot the walk sounds in without its raise."""
    out: int = bb.full
    for start, (nat, ok) in bb.r23.items():
        lo, hi = time_ticks(start), time_ticks(fr.slot(start).end)
        inside: list[BassNote] = [n for n in walk if lo <= n.onset.ticks < hi]
        if inside and not any(n.pitch % 12 == (nat + 1) % 12 for n in inside):  # lawcheck: L028 the raise
            out &= ok
    return out
