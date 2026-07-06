"""The per-chord state threaded across one Fortspinnung period's circle, split
into per-concern bundles (prelude_refactor_plan.md 1a.2).

Each bundle owns the memory of one voice-relationship concern AND its own reset
policy at a texture seam, so thread-ownership is part of the rider/bass-engine
contract rather than a field list hardcoded in the executor. A new accompaniment
engine that carries its own cross-chord memory (a structural-bass walk that must
survive a texture boundary, say) adds a bundle and declares its seam policy in
ONE place -- ``PeriodThreads.texture_boundary`` -- instead of editing a
``boundary_reset`` that lists individual fields across two files.

The keep/clear partition is byte-identical to the former flat ``PeriodThreads``:

- a texture boundary (static <-> dialogue flip) clears the DIALOGUE answer only;
  the lead seat, low seat, pedal octave and walk line survive -- they belong to a
  register, not to the dialogue (``texture_boundary``);
- a carrier swap (the leading voice hands off mid-leg) restarts the dialogue
  answer AND the lead's figure seat -- the new lead restates; ``prev_high`` tracks
  the voice now leading and is set by the caller (``carrier_swap``).

Pure data (A005: no RNG). The bundles are mutable per-period scratch, threaded
chord to chord, so they are L022-exempt.
"""

from dataclasses import dataclass, field
from fractions import Fraction


@dataclass  # L022-exempt: mutable per-period scratch, threaded chord to chord
class DialogueThread:
    """The carrier-swap answer's memory: the follower and lead pitches of the
    trade, and which voice last led (the swap detector, ``prev_high``)."""

    prev_foll: int | None = None
    prev_lead: int | None = None
    prev_high: bool | None = None

    def reset(self) -> None:
        """A texture boundary: a following dialogue leg opens with a fresh
        statement-and-answer, never threading from notes heard under a different
        texture."""
        self.prev_foll = self.prev_lead = self.prev_high = None

    def restart(self) -> None:
        """A carrier swap: the answer restarts (the new lead restates); the caller
        sets ``prev_high`` to the voice now leading."""
        self.prev_foll = self.prev_lead = None


@dataclass  # L022-exempt: mutable per-period scratch
class LeadThread:
    """The lead figure's seat -- the exact diatonic seat a ``follow`` step
    transposes one true degree down from. Survives a texture boundary; restarts on
    a carrier swap (the new lead restates its own figure)."""

    prev_seat: int | None = None

    def reset(self) -> None:
        self.prev_seat = None


@dataclass  # L022-exempt: mutable per-period scratch
class LowThread:
    """The low part's pinned seat; survives carrier swaps AND texture boundaries
    (it belongs to the low register, not to any one texture)."""

    prev_low: int | None = None


@dataclass  # L022-exempt: mutable per-period scratch
class PedalThread:
    """The held pedal's octave oscillation (bass.pedal_octave): the current octave
    shift, the onset it began, and the previous held-bass pc that detects a
    repeated-pc pedal. Survives a texture boundary."""

    octave_since: Fraction
    prev_bass_pc: int | None = None
    octave: int = 0


@dataclass  # L022-exempt: mutable per-period scratch
class WalkThread:
    """The walking accompaniment line's last pitch (bass_engines), threaded so a
    walk aims from where it left off. Survives a texture boundary."""

    prev_walk: int | None = None


@dataclass  # L022-exempt: a mutable per-period scratch accumulator
class PeriodThreads:
    """The per-chord state threaded across a period's circle, bundled by concern.
    Construct with :meth:`fresh`; the executor calls :meth:`texture_boundary` at a
    static<->dialogue flip and :meth:`carrier_swap` when the leading voice hands
    off (see period.render_chord / prelude.render_prelude)."""

    pedal: PedalThread
    dialogue: DialogueThread = field(default_factory=DialogueThread)
    lead: LeadThread = field(default_factory=LeadThread)
    low: LowThread = field(default_factory=LowThread)
    walk: WalkThread = field(default_factory=WalkThread)

    @classmethod
    def fresh(cls, base: Fraction) -> "PeriodThreads":
        """A period's opening state: the pedal oscillation anchored at ``base``,
        every other thread empty."""
        return cls(pedal=PedalThread(octave_since=base))

    def texture_boundary(self) -> None:
        """A static<->dialogue texture flip: only the dialogue answer resets; the
        lead seat, low seat, pedal and walk survive. The ONE place a new
        accompaniment engine declares whether its memory crosses a texture seam."""
        self.dialogue.reset()

    def carrier_swap(self) -> None:
        """A carrier swap mid-leg: the dialogue answer and the lead's figure seat
        restart (the new lead restates); the low seat and pedal survive.
        ``prev_high`` is set to the new lead by the caller."""
        self.dialogue.restart()
        self.lead.reset()
