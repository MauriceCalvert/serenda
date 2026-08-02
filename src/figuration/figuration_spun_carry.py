"""Seam continuity for the spun figuration families: the closing notes of the previous
BAR (and, at a span boundary, of the previous SPAN), so the at-source parallel veto can
see a cross-boundary pair (finding 0177).

``spin_bar_support`` / ``spin_bar_suspension`` used to open a fresh accumulator every
bar, so ``find_pair_parallels`` -- the shared D013 authority (L017) -- was never shown a
vertical pair that straddles a barline: a held support could plane into a parallel fifth
one bar apart and only the whole-piece checker saw it. ``SpunCarry`` is the missing
context, threaded bar to bar inside ``render_spun_span`` and span to span by the model's
render loop, so the BAR seam is vetoed and the SPAN seam is subsumed.

Keyed by VOICE INDEX, not by role. The piece checker reports ``parallel_perfect``
between voice indices, so at a CARRIER SWAP (``spec.lead_role`` trades which voice runs
the figure) the veto must compare exactly the lines the checker will -- a role-keyed
carry would compare the previous figure with the next figure while the checker compares
voice 0 with voice 0.

The VM route carries the same idea across its own span seams
(``realizer.realize_seam.SpanCarry``) and shares the tail width
(``PARALLEL_SEAM_TAIL_NOTES``), so the two seam vetoes stay one authority (L017).
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import PARALLEL_SEAM_TAIL_NOTES
from common.domain import FigurationSpec, Note

# The pre-spelling tuple the spun families accumulate: (onset, duration, natural-midi,
# degree). Named locally, as every other figuration family names it (realize_context,
# surface_types, exordium_span_events), so this leaf carry depends on nothing in the
# spun engine and can be threaded by any of its modules without an import cycle.
RawNote = tuple[Fraction, Fraction, int, int]

# The spun texture is strictly two-voice (figure + second voice), bound to voice indices
# 0 and 1 by the register-role frame, so a carry holds exactly two tails.
_SPUN_VOICES: int = 2


@dataclass(frozen=True)
class SpunCarry:
    """The previous boundary's closing notes, one tail per voice index (0 = upper)."""

    voices: tuple[tuple[Note, ...], ...]

    def tail(self, *, voice: int) -> tuple[Note, ...]:
        """This voice's closing notes across the boundary; empty when there is no
        predecessor (a piece's first spun bar, or a non-spun span before it)."""
        assert 0 <= voice < len(self.voices), (
            f"spun seam carry has no voice {voice}: it carries {len(self.voices)} "
            f"tails. The spun texture is two-voice -- build the carry with "
            f"EMPTY_SPUN_CARRY / bar_spun_carry / next_spun_carry, never by hand."
        )
        return self.voices[voice]


# No predecessor: every seeded veto degenerates to the within-bar reading. Safe to share
# (the carry is frozen and its tails are tuples), so the whole engine names one instance.
EMPTY_SPUN_CARRY: SpunCarry = SpunCarry(voices=((),) * _SPUN_VOICES)


def _tail(notes: list[Note]) -> tuple[Note, ...]:
    """The last ``PARALLEL_SEAM_TAIL_NOTES`` notes in attack order."""
    return tuple(sorted(notes, key=lambda n: n.onset))[-PARALLEL_SEAM_TAIL_NOTES:]


def bar_spun_carry(
    *, fig_notes: list[RawNote], fig_voice: int, sup_notes: list[RawNote], sup_voice: int,
) -> SpunCarry:
    """One BAR's closing notes, from the pre-spelling tuples the span renderer holds.
    Natural-scale MIDI: the #0008 seam convention (find_pair_parallels' own docstring)
    leaves the spelled surface to the checker, exactly as the within-bar veto does."""
    assert fig_voice != sup_voice, (
        f"the figure and its second voice share voice index {fig_voice} -- the "
        f"register-role frame must bind them to different voices (L004)."
    )
    tails: list[tuple[Note, ...]] = [()] * _SPUN_VOICES
    for voice, raw in ((fig_voice, fig_notes), (sup_voice, sup_notes)):
        tails[voice] = _tail([
            Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in raw])
    return SpunCarry(voices=tuple(tails))


def next_spun_carry(*, notes: list[Note], spec: FigurationSpec) -> SpunCarry:
    """One SPAN's closing notes per voice, for the next span's seam veto -- and, for the
    threaded family, for its opening CONTINUITY. A span that carries neither a spun cell nor a
    spin model (the head intro, a pedal block), or a cell span that is not ``elaborate``, carries
    NOTHING: its lines are not the spun figure/second-voice pair, so vetoing against them would
    compare unrelated material, and a non-elaborate genre stays byte-identical.

    A ``spin_model`` span always carries. It is the WHEEL (spun_thread), whose ``elaborate`` flag
    is not set and which therefore carried nothing at all -- so it opened each span blind to the
    previous one's close and could leave an unplayable seam (`figuration_spun_thread`). The
    threaded family reads this carry for its opening pitch, not for a parallel veto."""
    if spec.spin_model is None and (spec.spun_cell is None or not spec.elaborate):
        return EMPTY_SPUN_CARRY
    return SpunCarry(voices=tuple(
        _tail([n for n in notes if n.voice == v]) for v in range(_SPUN_VOICES)))
