# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The VERIFIED LIST of a walking-bass episode (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.5, S8.13.9
R4, S8.13.17-S8.13.18), read from ONE run of the piece checker, each fault marked HARD or a COST by the checker's own
verdict (``checker.fault_cost``, the one veto-or-cost reader, operator ruling 2026-10-07): an ERROR kind, and a
cadence-scoped kind inside an interior cadence's span, are hard; every WARNING is a cost. The checker reads the window
with the piece's span context (the interior cadences as cadence spans), so the two kinds the piece standard silences off
a cadence stay silent there (operator ruling 2026-08-24). The WHOLE-PIECE kinds are read at piece level, never on a
window (``final_sonority`` would judge the window's last chord). The veto's hits: a REACH hit (a moment one player's
hands cannot hold) is physical playability, hard; its other hits (fusion, collision, shadows) are costs.

A fault is keyed (kind, onset, voices, hard), a veto hit ("veto", hit, hard). The reader memoises each context's
faults: an episode asks for the faults a candidate ADDS to one context many times.
"""
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from checker.fault_cost import hard as hard_faults
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceSpan
from common.constants_piece import PIECE_CADENCE_SPAN_PREFIX
from common.domain import Note
from common.ticks import Ticks, of_ticks
from playability.playability_hand_reach import reach_faults
from weave.weave_complex import WeaveComplex
from weave.weave_veto import veto_faults

WHOLE_PIECE: frozenset[str] = frozenset({"part_never_leads", "monotone_pitch_field", "unmarked_handoff",
                                         "bar_shape_repeat", "final_sonority"})
_WINDOW: str = "walk window"


def _key(notes: Sequence[Note]) -> tuple:
    return tuple(sorted((n.onset.ticks, n.voice, n.pitch, n.duration.ticks) for n in notes))


def is_hard(fault: tuple) -> bool:
    return bool(fault[-1])


def any_hard(faults: Iterable[tuple]) -> bool:
    """A HARD fault among *faults* (module docstring): a generator may never write it."""
    return any(is_hard(f) for f in faults)


def cost_of(faults: Iterable[tuple]) -> int:
    """The COST of *faults*: one unit each that is not hard (S8.13.18)."""
    return sum(1 for f in faults if not is_hard(f))


@dataclass  # L022-exempt: the memo of each context's faults, local to one episode's construction (pure reads)
class FaultReader:
    """The verified list over a station complex, interior cadence spans as the piece reads them (module docstring)."""
    cx: WeaveComplex
    spans: tuple[tuple[Fraction, Fraction], ...]
    memo: dict[tuple, frozenset] = field(default_factory=dict)

    def _span_context(self, notes: Sequence[Note]) -> list[PieceSpan]:
        lo: Ticks = of_ticks(min(n.onset.ticks for n in notes))
        hi: Ticks = of_ticks(max(n.onset.ticks + n.duration.ticks for n in notes))
        return [PieceSpan(name=_WINDOW, start=lo, end=hi)] + [
            PieceSpan(name=f"{PIECE_CADENCE_SPAN_PREFIX} {i}", start=a, end=b) for i, (a, b) in enumerate(self.spans)]

    def faults(self, notes: Sequence[Note]) -> frozenset:
        """The verified list over *notes*, each keyed with its verdict (module docstring)."""
        if not notes:
            return frozenset()
        ordered: list[Note] = sorted(notes, key=lambda n: (n.onset.ticks, n.voice, n.pitch))
        found = [f for f in check_piece(notes=ordered, metre=self.cx.metre, spans=self._span_context(ordered),
                                        voice_ranges=self.cx.compass, check_span_boundary=False, pairs=PAIR_DEFAULT)
                 if f.kind not in WHOLE_PIECE]
        hard: list = hard_faults(found)
        out: set = {(f.kind, f.onset, tuple(f.voices), any(f is h for h in hard)) for f in found}
        veto = self.cx.veto
        unholdable: set[str] = {repr(h) for h in reach_faults(notes=ordered, bodies=veto.reach)} \
            if veto is not None and veto.reach else set()
        out |= {("veto", repr(h), repr(h) in unholdable)
                for h in veto_faults(notes=ordered, metre=self.cx.metre, veto=veto)}
        return frozenset(out)

    def read(self, notes: Sequence[Note]) -> frozenset:
        """``faults`` memoised by the notes."""
        key: tuple = _key(notes)
        if key not in self.memo:
            self.memo[key] = self.faults(notes)
        return self.memo[key]

    def added(self, new: Sequence[Note], ctx: Sequence[Note], before: Fraction | None = None) -> frozenset:
        """The faults *new* adds to *ctx* (the context's own read memoised); with *before*, only the checker's faults
        stamped before it (the veto's hits, which carry no onset, all count) -- a walk's half bar read with its
        arrival, whose own faults are the next half bar's (S8.13.16 F2)."""
        if not new:
            return frozenset()
        got: frozenset = self.faults(list(ctx) + list(new)) - self.read(ctx)
        if before is None:
            return got
        return frozenset(f for f in got if f[0] == "veto" or f[1] < before)
