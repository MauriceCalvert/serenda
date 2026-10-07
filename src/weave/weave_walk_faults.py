# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The VERIFIED LIST of a walking-bass episode (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.5, S8.13.9 R4), read
from ONE run of the piece checker: the weave gate's hard kinds (``weave_gate``: its cadence-scoped kinds relaxed off an
interior cadence's span), every other kind the checker reports less the two the piece standard silences off a cadence
(operator ruling 2026-08-24) and the WHOLE-PIECE kinds (read at piece level, never a local law), and the veto's hits.
Every kind is a law at run admission or in the walk, read with both neighbours, so a fault at verify is a construction
defect.

The reader memoises each context's faults: an episode asks for the faults a candidate ADDS to one context many times.
"""
from collections.abc import Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants_piece import PAIR_GATE_HARD_KINDS, PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import Note
from weave.weave_complex import WeaveComplex
from weave.weave_gate import relaxed_kinds
from weave.weave_veto import veto_faults

WHOLE_PIECE: frozenset[str] = frozenset({"part_never_leads", "monotone_pitch_field", "unmarked_handoff",
                                         "bar_shape_repeat", "final_sonority"})
_UNCOUNTED: frozenset[str] = WHOLE_PIECE | PIECE_CADENCE_SILENT_OFF_KINDS


def _key(notes: Sequence[Note]) -> tuple:
    return tuple(sorted((n.onset, n.voice, n.pitch, n.duration) for n in notes))


@dataclass  # L022-exempt: the memo of each context's faults, local to one episode's construction (pure reads)
class FaultReader:
    """The verified list over a station complex, interior cadence spans as the gate reads them (module docstring)."""
    cx: WeaveComplex
    spans: tuple[tuple[Fraction, Fraction], ...]
    memo: dict[tuple, frozenset] = field(default_factory=dict)

    def faults(self, notes: Sequence[Note]) -> frozenset:
        """The verified list over *notes*, keyed (kind, onset, voices) and ("veto", hit)."""
        if not notes:
            return frozenset()
        ordered: list[Note] = sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
        relaxed: frozenset[str] = relaxed_kinds()
        out: set = set()
        for f in check_piece(notes=ordered, metre=self.cx.metre, voice_ranges=self.cx.compass, pairs=PAIR_DEFAULT):
            hard: bool = f.kind in PAIR_GATE_HARD_KINDS and (
                f.kind not in relaxed or any(lo <= f.onset < hi for lo, hi in self.spans))
            if hard or f.kind not in _UNCOUNTED:
                out.add((f.kind, f.onset, tuple(f.voices)))
        out |= {("veto", repr(h)) for h in veto_faults(notes=ordered, metre=self.cx.metre, veto=self.cx.veto)}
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
