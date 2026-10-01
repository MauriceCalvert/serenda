"""The ONE seam carry (prelude_voices.md S4.7 "One seam carry", S10 S1.5b R0; finding 0177): a span's closing notes,
one tail per VOICE INDEX, handed across the span seam so the next side's opening can be tested against what sounded.

The span-render loop builds every span's close from the notes the span RENDERED -- the spelled surface the checker
reads (`span_close`) -- and hands it to the next span. Only a PEDAL span reads it: its opening is tested against a
pedal close through the shared D013 authority (`find_pair_parallels`, L017), and a parallel found there is LOGGED,
never vetoed (`seam_faults`); the checker's `parallel_perfect` warning is the backstop. A spun span is emitted from
its line plan and reads no carry (docs/Tier3_Design/figure_memory.md S6): fill 2 seeds each window's veto from the
PLANNED notes of the window and the span before it, in natural pitches (`planner.spun_line_span`). The reporter's
pedal-seam column reads `seam_parallels` (figure_memory.md S6 "Kept, outside M1").

Keyed by VOICE INDEX, not by role. The piece checker reports `parallel_perfect` between voice indices, so at a
CARRIER SWAP (`spec.lead_part` trades which voice runs the figure) the seam must compare exactly the lines the checker
will -- a role-keyed carry would compare the previous figure with the next figure while the checker compares voice 0
with voice 0.
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parallels import find_pair_parallels
from common.constants import PARALLEL_SEAM_TAIL_NOTES, SPUN_FIGURE_FAMILIES
from common.domain import FigurationSpec, Note


@dataclass(frozen=True)
class SeamCarry:
    """A boundary's closing notes, one onset-ordered tail per voice index (0 = top), and whether the closing span
    carries a spun cell."""

    voices: tuple[tuple[Note, ...], ...]
    spun: bool

    def tail(self, *, voice: int) -> tuple[Note, ...]:
        """This voice's closing notes across the boundary; empty when there is no predecessor, or the voice did not
        sound in it."""
        assert 0 <= voice < len(self.voices), (
            f"the seam carry has no voice {voice}: it carries {len(self.voices)} tails, one per voice of the piece. "
            f"Build it with empty_carry / span_close, never by hand.")
        return self.voices[voice]


def empty_carry(*, voice_count: int) -> SeamCarry:
    """No predecessor (a piece's first span): every seeded veto degenerates to the within-window reading."""
    assert voice_count >= 1, f"a seam carry spans the piece's voices, and a piece has at least one: got {voice_count}"
    return SeamCarry(voices=((),) * voice_count, spun=False)


def _tail(notes: list[Note]) -> tuple[Note, ...]:
    """The last `PARALLEL_SEAM_TAIL_NOTES` notes in attack order."""
    return tuple(sorted(notes, key=lambda n: n.onset))[-PARALLEL_SEAM_TAIL_NOTES:]


def _head(notes: list[Note]) -> list[Note]:
    """The first `PARALLEL_SEAM_TAIL_NOTES` notes in attack order."""
    return sorted(notes, key=lambda n: n.onset)[:PARALLEL_SEAM_TAIL_NOTES]


def span_close(*, notes: list[Note], spec: FigurationSpec, voice_count: int) -> SeamCarry:
    """One SPAN's rendered (spelled) close, per voice, for the next span. Every span closes; only a pedal span reads
    a close, and only a pedal one (`seam_faults`). The span carries a spun cell exactly when its family is a spun one
    -- the two predicates the replaced carries used apart (the spun carry read the cell, the VM reset read the
    family), stated as one."""
    spun: bool = spec.spun_cell is not None
    assert spun == (spec.figure_family in SPUN_FIGURE_FAMILIES), (
        f"the span at bar {spec.start_bar} ({spec.figure_family!r}) "
        f"{'carries' if spun else 'carries no'} spun cell, but its family {'is not' if spun else 'is'} a spun "
        f"family ({sorted(SPUN_FIGURE_FAMILIES)}): the planner stamps a cell on exactly the spun families' spans "
        f"(device_schedule_device_isa._spun_spec, prelude_arch's SPIN phases), so a disagreement is a plan defect "
        f"-- fix the planner, never the carry")
    assert all(0 <= n.voice < voice_count for n in notes), (
        f"the span at bar {spec.start_bar} rendered a note outside the piece's {voice_count} voices "
        f"({sorted({n.voice for n in notes})}): its close would silently drop it")
    return SeamCarry(
        voices=tuple(_tail(notes=[n for n in notes if n.voice == v]) for v in range(voice_count)), spun=spun)


def seam_parallels(
    *, close: SeamCarry, notes: list[Note], runner_voice: int, holder_voice: int,
) -> list[PieceFault]:
    """The pure seam check: *close*'s runner and holder tails, each followed by this span's first
    `PARALLEL_SEAM_TAIL_NOTES` notes in that voice, through the shared D013 authority (`find_pair_parallels`)."""
    runner: list[Note] = list(close.tail(voice=runner_voice)) + _head(
        notes=[n for n in notes if n.voice == runner_voice])
    holder: list[Note] = list(close.tail(voice=holder_voice)) + _head(
        notes=[n for n in notes if n.voice == holder_voice])
    return find_pair_parallels(a_notes=runner, b_notes=holder, va=runner_voice, vb=holder_voice)


def seam_faults(*, notes: list[Note], carry: SeamCarry, runner_voice: int, holder_voice: int) -> list[PieceFault]:
    """A PEDAL span's opening against the close it was handed, for the log: nothing where the carry is EMPTY (the
    piece's start) or SPUN (a spun close is the spun families' seam, never a pedal holder's), else `seam_parallels`
    -- so it reads only a pedal close, as the role-keyed `SpanCarry` did before S1.5b R0."""
    if carry.spun or not any(carry.voices):
        return []
    return seam_parallels(close=carry, notes=notes, runner_voice=runner_voice, holder_voice=holder_voice)
