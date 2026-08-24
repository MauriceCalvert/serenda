"""The SECOND-VOICE CONTRACT shared by every spun figuration family: one frozen request
object carrying everything ``render_spun_span`` hands a family's second voice for one bar.

Why an object rather than a keyword list. The span orchestrator (A007) drives four second
voices -- the held strong-beat support (spun_gesture), the suspension support
(spun_suspension), the parallel-6ths shadow (spun_parallel) and the moving peer
(spun_dialogue) -- and each consumes a DIFFERENT subset of what the orchestrator knows. The
contract used to be a bare ``Callable[..., ...]`` with the arguments spelled out four times,
once per implementation, and an ellipsis erases the parameter list, so nothing could compare
the four spellings against the one call site. When 47446dec widened the call site with
``max_leap`` (the physical-leap bound on the held support), three of the four implementations
were widened with it and the suspension support was not: every piece routed through that
family died at render with ``_suspension_support() got an unexpected keyword argument
'max_leap'``, and no checker in the tree could see it.

One request object removes the failure mode rather than detecting it. The orchestrator
constructs it once per bar; widening the contract means adding a FIELD, which every
implementation keeps compiling against because it reads only the fields it needs. Every field
is required -- the orchestrator knows all of them, so a default here would only hide a caller
that forgot one.
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from common.domain import Note
from register.skeleton import PosMidi
from realizer.spun_cell import RawNote


@dataclass(frozen=True)
class SecondVoiceRequest:
    """One bar's worth of span context for a family's second voice. ``prev_pos`` is the
    threaded voice-leading state (None at the piece's first bar) and ``prev_fig`` /
    ``prev_sup`` the previous bar's / span's closing pair (the SpunCarry, finding 0177);
    ``raised_pcs`` is empty off the elaborate path, and ``max_leap`` is the support
    instrument's physical leap ceiling."""
    fig_notes:    list[RawNote]        # this bar's figure notes, already seated and spelled
    base_pos:     int                  # the second voice's diatonic base position for the bar
    fig_is_upper: bool                 # True: the figure sounds ABOVE the second voice
    bar_start:    Fraction             # bar bounds, in whole notes from the piece's start
    bar_end:      Fraction
    metre:        tuple[int, int]      # (numerator, denominator)
    inst_low:     int                  # the second voice's instrument compass, sounding MIDI
    inst_high:    int
    prev_pos:     int | None           # the second voice's previous diatonic position
    pos_midi:     PosMidi              # diatonic position -> sounding MIDI, in the span's key
    raised_pcs:   frozenset[int]       # applied-dominant leading tones a drone must avoid
    quality_pcs:  frozenset[int]       # the slot's mandatory quality tones (7th, dim/aug 5th) a
                                       # moving voice should reach for; empty off the elaborate path
                                       # and on plain triads, so the quality bias is then inert
    prev_fig:     tuple[Note, ...]     # the seam carry: previous close, figure voice
    prev_sup:     tuple[Note, ...]     # the seam carry: previous close, second voice
    max_leap:     int | None           # physical leap ceiling for the second voice


# A second-voice builder: given the bar's request, produce the second voice's notes and its
# last diatonic position (threaded back for voice-leading). The spun_gesture family passes the
# strong-beat HELD support; the spun_dialogue family passes a MOVING peer -- the one axis the
# textures differ on (the rest of the span is shared).
SecondVoice = Callable[[SecondVoiceRequest], tuple[list[RawNote], int]]
