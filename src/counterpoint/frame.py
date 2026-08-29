# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The solve frame: the harmonic + register + rhythm context one solve runs in.

The legal set is defined per (window, metre, harmonic skeleton, register) and per
invertibility MODE (design S3/S5): the same degree/contour counterpoint is clean at
one window and not at another, so the window is part of the frame, not free.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicSlot

from counterpoint.duration_window import DurationWindow
from counterpoint.head import Head

# The invertibility constraint modes (design S5): plain requires only the S6
# subject-hard laws; each interval mode additionally requires double counterpoint
# at that interval; triple requires all three at once. Running the modes
# stratifies the library by invertibility.
MODE_PLAIN: str = "plain"
MODE_OCTAVE: str = "octave"
MODE_TENTH: str = "tenth"
MODE_TWELFTH: str = "twelfth"
MODE_TRIPLE: str = "triple"
INVERTIBILITY_MODES: tuple[str, ...] = (
    MODE_PLAIN, MODE_OCTAVE, MODE_TENTH, MODE_TWELFTH, MODE_TRIPLE,
)

# Voice indices (design S5: 0..V-1, lower index = upper-sounding line, matching the
# checker's canonical-first convention). VOICE_CS2 is the third line of the triple
# (design S8, docs/Tier3_Design/nvoice_cs2_source.md).
VOICE_SUBJECT: int = 0
VOICE_COUNTERSUBJECT: int = 1
VOICE_CS2: int = 2


@dataclass(frozen=True)
class SolveFrame:
    """One solve context. The counterpoint is TRANSPOSITION-INVARIANT, so there is NO
    key input -- only MODE matters, and it lives on each slot's `local_key` (the spelling
    context the warrant reads). `slots` is the harmonic skeleton (ascending, contiguous,
    covering [0, n_bars*bar_length)); pc is spelled per cell on the slot's local_key,
    warrant-aware. `voice_ranges`/`voice_max_leap` are concert-MIDI register and the
    actuator physical leap ceiling, threaded in for the range/physical_leap laws."""
    metre: tuple[int, int]
    window: DurationWindow
    slots: tuple[HarmonicSlot, ...]
    voice_ranges: dict[int, tuple[int, int]]
    voice_max_leap: dict[int, int]
    n_bars: int
    invertibility: str = MODE_PLAIN
    n_voices: int = 2
    # The fugal-subject contract: when set, the subject (voice 0) opens on this scale
    # degree (the brief's opening_degree, 1 = tonic or 5 = dominant). A frame parameter
    # like the skeleton, not a melodic-taste law -- None leaves the opening free.
    opening_degree: int | None = None
    # The head-first contract (design S11.4/S11.6): when set, the subject OPENS with
    # this abstract head -- its onsets, durations and pitch-level contour pinned
    # (law_head); the tail and the CS stay free, grown by the solve. Like the
    # opening degree it is a selection the frame states, not a legality law; None
    # leaves the whole subject free.
    head: Head | None = None
    # Per-voice note-length ceiling in grid cells (the _cap_gaps sustain cap). None caps
    # every voice at the window's max_cells (the shared default). A voice may be given a
    # HIGHER ceiling than the window -- the drawn-fill gives the countersubject a longer
    # ceiling so the bass can hold minims the subject window excludes (the bass idiom).
    voice_max_cells: dict[int, int] | None = None

    def cap_cells(self, voice: int) -> int:
        """The note-length ceiling for *voice* in grid cells: its per-voice override, or the
        window's max_cells when none is set."""
        return (self.voice_max_cells or {}).get(voice, self.window.max_cells)

    def __post_init__(self) -> None:
        assert self.invertibility in INVERTIBILITY_MODES, (
            f"unknown invertibility mode {self.invertibility!r}; "
            f"expected one of {INVERTIBILITY_MODES}"
        )
        assert self.n_voices in (2, 3), (
            "the counterpoint solver takes 2 voices (S+CS1) or 3 (S+CS1+CS2, the "
            "triple -- design S8, nvoice_cs2_source.md); a 4th folds in the same way"
        )
        assert self.slots, "a solve frame needs a non-empty harmonic skeleton"
        assert (
            self.head is None or self.opening_degree is None
            or self.head.degrees[0] == self.opening_degree
        ), (
            f"the frame's head opens on degree {self.head.degrees[0]} but "
            f"opening_degree is {self.opening_degree}; build the head pool with "
            f"start_degree = the brief's opening degree"
        )
        assert self.head is None or self.head.span <= self.span_end, (
            f"the frame's head spans {self.head.span} whole notes but the solve window "
            f"is only {self.span_end}; filter oversize heads before building the frame"
        )

    @property
    def key(self) -> str:
        """The canonical realisation key -- the opening slot's local_key. NOT a search
        axis (the counterpoint is key-invariant); only the render/output label and the
        spelling anchor. The mode is carried in this string (`Cm` = minor)."""
        return self.slots[0].local_key

    @property
    def bar_length(self) -> Fraction:
        return Fraction(self.metre[0], self.metre[1])

    @property
    def span_end(self) -> Fraction:
        """Exclusive end of the solved window in whole-note units."""
        return self.bar_length * self.n_bars
