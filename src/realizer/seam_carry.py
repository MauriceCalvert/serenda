"""The ONE seam carry (prelude_voices.md S4.7 "One seam carry", S10 S1.5b R0; finding 0177): a boundary's closing
notes, one tail per VOICE INDEX, handed across it so the next side's opening can be tested against what sounded.

Two boundaries read it, and both measure the seam through the shared D013 authority (`find_pair_parallels`, L017):

- the SPAN seam. The span-render loop builds every span's close from the notes the span RENDERED -- the spelled
  surface the checker reads (`span_close`) -- and hands it to the next span. A spun span reads only a SPUN close
  (`spun_prior`): a span that carries no spun cell (a pedal span) hands a spun span nothing, since its lines are not
  the figure/second-voice pair and vetoing against them would compare unrelated material. Every spun span carries,
  `elaborate` or not (S10 S1.1b: the carry is a companion semantic; the flag is runner elaboration only). A pedal
  span's opening is tested against a pedal close only, and a parallel found there is LOGGED, never vetoed
  (`seam_faults`); the checker's `parallel_perfect` warning is the backstop. The S1.5b measurement decides whether a
  veto is ever wanted there.
- the WINDOW seam inside a spun span (`window_close`): the previous chord window's closing pair, from the
  pre-spelling tuples the span renderer holds -- natural-scale MIDI, the #0008 seam convention
  (`find_pair_parallels`' own docstring), which leaves the spelled surface to the checker exactly as the within-bar
  veto does.

Keyed by VOICE INDEX, not by role. The piece checker reports `parallel_perfect` between voice indices, so at a
CARRIER SWAP (`spec.lead_part` trades which voice runs the figure) the veto must compare exactly the lines the checker
will -- a role-keyed carry would compare the previous figure with the next figure while the checker compares voice 0
with voice 0. It replaced two carries at S1.5b R0, byte for byte: the role-keyed VM `SpanCarry` (`realize_seam`) and the
spun families' two-tail `SpunCarry` (`spun_carry`).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from checker.piece_checker_parallels import find_pair_parallels
from common.constants import PARALLEL_SEAM_TAIL_NOTES, SPUN_FIGURE_FAMILIES
from common.domain import FigurationSpec, Note

# The pre-spelling tuple the spun families accumulate: (onset, duration, natural-midi, degree). Named locally, as
# every other figuration family names it (realize_context, surface_types, exordium_span_events), so this leaf carry
# depends on nothing in the spun engine and can be threaded by any of its modules without an import cycle.
RawNote = tuple[Fraction, Fraction, int, int]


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
            f"Build it with empty_carry / span_close / window_close / spun_prior, never by hand.")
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
    """One SPAN's rendered (spelled) close, per voice, for the next span. Every span closes; whether a spun span may
    read it is `spun_prior`'s. The span carries a spun cell exactly when its family is a spun one -- the two
    predicates the replaced carries used apart (the spun carry read the cell, the VM reset read the family), stated
    as one."""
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


def window_close(
    *, fig_notes: list[RawNote], fig_voice: int, sup_notes: list[RawNote], sup_voice: int, voice_count: int,
) -> SeamCarry:
    """One chord WINDOW's closing pair inside a spun span, from the pre-spelling tuples the span renderer holds, in
    natural-scale MIDI (module docstring). The spun texture is the figure and its second voice, so only their two
    voices carry; any other voice of the piece carries nothing across a window seam."""
    assert fig_voice != sup_voice, (
        f"the figure and its second voice share voice index {fig_voice} -- the span's planned texture must seat its "
        f"runner and principal on different parts (L004).")
    assert 0 <= fig_voice < voice_count and 0 <= sup_voice < voice_count, (
        f"the spun pair (figure v{fig_voice}, second voice v{sup_voice}) lies outside the piece's {voice_count} "
        f"voices -- the planned texture seats both on the formation's parts (span_frame.texture_of)")
    tails: list[tuple[Note, ...]] = [()] * voice_count
    for voice, raw in ((fig_voice, fig_notes), (sup_voice, sup_notes)):
        tails[voice] = _tail(notes=[Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in raw])
    return SeamCarry(voices=tuple(tails), spun=True)


def spun_prior(*, carry: SeamCarry) -> SeamCarry:
    """What a SPUN span reads of the carry it is handed: a spun close whole, anything else (a pedal close, the piece's
    start) as EMPTY (S10 S1.1b; S1.5b D3). The one statement of that rule."""
    if carry.spun:
        return carry
    return empty_carry(voice_count=len(carry.voices))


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
