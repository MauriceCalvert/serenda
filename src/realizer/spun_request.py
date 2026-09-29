"""The SECOND-VOICE CONTRACT shared by every spun figuration family: one frozen request
object carrying everything ``render_spun_span`` hands a family's second voice for one bar.

Why an object rather than a keyword list. The span orchestrator (A007) drives five second
voices -- the held strong-beat support (spun_gesture), the suspension support
(spun_suspension), the parallel-6ths shadow (spun_parallel), the moving peer (spun_dialogue)
and the leaping bass (spun_leapbass) -- and each consumes a DIFFERENT subset of what the
orchestrator knows. The contract used to be a bare ``Callable[..., ...]`` with the arguments
spelled out once per implementation, and an ellipsis erases the parameter list, so nothing
could compare the spellings against the one call site: a widened call site could reach an
implementation that was not widened, and no checker in the tree could see it.

One request object removes the failure mode rather than detecting it. The orchestrator
constructs it once per bar; widening the contract means adding a FIELD, which every
implementation keeps compiling against because it reads only the fields it needs. Every field
is required -- the orchestrator knows all of them, so a default here would only hide a caller
that forgot one.

The orchestrator's own RETURN is stated here too, beside the request its second voice is handed:
``SpunSpanRender``, the span's notes and each sounding voice's close (prelude_voices.md S10 S1.5a).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from common.constants import (
    ROOT_PIN_WINDOW_BAR_START,
    ROOT_PIN_WINDOW_EVERY,
    ROOT_PIN_WINDOW_NONE,
    ROOT_PIN_WINDOW_TONIC,
)
from common.domain import HarmonicSlot, Note, RootPin, RootPinRule
from register.skeleton import PosMidi
from realizer.spun_cell import RawNote
from theory.harmony import parse_key
from theory.metre import is_strong_beat_onset, strong_beat_onsets_in_range

# The function label a key's own tonic chord carries on the grid (data/harmony/functions.yaml).
_TONIC_FUNCTION: str = "T"


@dataclass(frozen=True)
class SecondVoiceRequest:
    """One CHORD WINDOW's worth of span context for a family's second voice -- the whole bar, or
    one half of it on a half-bar-clock piece (prelude_break_plan.md S5.3 B3). ``prev_pos`` is the
    threaded voice-leading state -- the previous window's, and at a span's first window the span's
    companion seed (``render_spun_span``'s ``seed_pos``), None at every unseeded span start -- and ``prev_fig`` /
    ``prev_sup`` the previous window's / span's closing pair (the seam carry, `seam_carry.SeamCarry`, finding 0177);
    ``raised_pcs`` is empty on a diatonic slot."""
    fig_notes:    list[RawNote]        # this window's figure notes, already seated and spelled
    base_pos:     int                  # the second voice's diatonic base position for the window
    fig_is_upper: bool                 # True: the figure sounds ABOVE the second voice
    bar_start:    Fraction             # the WINDOW's bounds, in whole notes from the piece's start --
    bar_end:      Fraction             # the bar's own bounds wherever the harmony holds the bar
    bar_span:     tuple[Fraction, Fraction]  # the BAR's bounds, for what is drawn per bar (a peer rhythm)
    window_index: int                  # the chord window's index in its bar (0 = the first): the key of the
                                       # plan's lane for it, (bar, window_index) (S1.0 C14)
    metre:        tuple[int, int]      # (numerator, denominator)
    inst_low:     int                  # the second voice's instrument compass, sounding MIDI
    inst_high:    int
    prev_pos:     int | None           # the second voice's previous diatonic position
    pos_midi:     PosMidi              # diatonic position -> sounding MIDI, in the span's key
    raised_pcs:   frozenset[int]       # applied-dominant leading tones a drone must avoid
    quality_pcs:  frozenset[int]       # the slot's mandatory quality tones (7th, dim/aug 5th) a
                                       # moving voice should reach for; empty on plain triads,
                                       # so the quality bias is then inert
    chord_pcs:    frozenset[int]       # the window's chord: what a moving voice sounds where a chord
                                       # changes INSIDE the bar (the B3 refit's line onset)
    prev_fig:     tuple[Note, ...]     # the seam carry (SeamCarry): previous close, figure voice
    prev_sup:     tuple[Note, ...]     # the seam carry (SeamCarry): previous close, second voice
    root_pin:     "RootPin | None"    # the plan's ROOT PIN for this window's second voice
                                       # (#0381), or None where it owes no root statement:
                                       # the family reads it, never re-derives it


@dataclass(frozen=True)
class SpunSpanRender:
    """What ``render_spun_span`` returns for one span: its spelled notes and, per SOUNDING voice, its CLOSE -- the
    voice's last NATURAL pitch (MIDI): the figure's last raw note, and the second voice's threaded position read
    through the span's key, never a spelled or shadow-raised pitch. The N-voice companion thread carries the closes
    into the next span (``realizer.companion_state``, prelude_voices.md S10 S1.5a). A runner-alone render (a
    D.solo, S1.4 B1) closes its runner only."""
    notes:  list[Note]
    closes: Mapping[int, int]          # voice -> its last natural pitch


# A second-voice builder: given the bar's request, produce the second voice's notes and its
# last diatonic position (threaded back for voice-leading). The spun_gesture family passes the
# strong-beat HELD support; the spun_dialogue family passes a MOVING peer -- the one axis the
# textures differ on (the rest of the span is shared).
SecondVoice = Callable[[SecondVoiceRequest], tuple[list[RawNote], int]]


def window_strikes(req: SecondVoiceRequest) -> list[Fraction]:
    """The onsets a HELD second voice strikes in the request's window: its strong beats, and the
    window's own start -- a new chord is struck where it begins even on a weak beat (the second half
    of a 2/4 bar), or the support would sustain the previous chord's tone under it. A whole bar
    starts on its downbeat, which is already strong, so a bar-clock bar strikes exactly as before."""
    return sorted(set(strong_beat_onsets_in_range(
        start=req.bar_start, end=req.bar_end, metre=req.metre)) | {req.bar_start})


def window_root_pin(
    *, rule: "RootPinRule | None", slot: HarmonicSlot, second_voice: int,
    win_start: Fraction, bar_start: Fraction, metre: tuple[int, int],
) -> "RootPin | None":
    """The plan's ROOT PIN for one chord window's second voice, or None where it owes no root.

    THE one home of the root-statement decision in the executor (#0381, L017). It used to be
    re-derived inline in four families as ``fig_is_upper and j == 0`` (and, in the moving peer, as
    ``is_downbeat and fig_is_upper``); all four now read the pin this returns.

    Two questions, both answered from the PLANNER's stamped rule and neither from a register name:
    is this second voice the one the plan pinned (``rule.voice`` -- the formation's foundation, which is
    exactly what ``fig_is_upper`` used to stand for), and is this window one the family pins
    (``rule.windows``). The moving peer pins only a window that STARTS its bar, because a mid-bar
    window's first onset is a LINE onset onto the new chord and carries no root obligation
    (prelude_break_plan.md S5.3, the B3 refit (f)); the held families pin every window; the locked
    parallel shadow pins none. The pin's ANCHOR is the window's own start -- the family then states
    it at its own first onset in the window (``owes_root``).

    The imitative episode's bass pins only a HOME chord on a strong beat (``ROOT_PIN_WINDOW_TONIC``,
    operator ruling 2026-09-28): function T on its local key's own root -- so the relative major III
    and an applied V/iv on the tonic root are not pinned -- starting where *metre* accents."""
    if rule is None or rule.voice != second_voice or rule.windows == ROOT_PIN_WINDOW_NONE:
        return None
    assert rule.windows in (ROOT_PIN_WINDOW_EVERY, ROOT_PIN_WINDOW_BAR_START, ROOT_PIN_WINDOW_TONIC), (
        f"root-pin window rule {rule.windows!r} has no resolve here: a rule admitted by "
        f"ROOT_PIN_WINDOW_RULES must be answered in window_root_pin, or a span silently takes the "
        f"pin on every window. Teach this function the new rule, never widen the constant alone")
    if rule.windows == ROOT_PIN_WINDOW_BAR_START and win_start != bar_start:
        return None
    if rule.windows == ROOT_PIN_WINDOW_TONIC and not _is_strong_home_chord(
            slot=slot, win_start=win_start, metre=metre):
        return None
    return RootPin(voice=rule.voice, onset=win_start, root_pc=slot.root_pc)


def _is_strong_home_chord(*, slot: HarmonicSlot, win_start: Fraction, metre: tuple[int, int]) -> bool:
    """True when *slot* is its local key's own tonic chord and *win_start* is a metrical accent."""
    return (
        slot.function == _TONIC_FUNCTION and slot.root_pc == parse_key(slot.local_key)[0]
        and is_strong_beat_onset(onset=win_start, metre=metre))


def owes_root(*, pin: "RootPin | None", onset_index: int) -> bool:
    """True where this second-voice onset is the one that states the window's pinned ROOT.

    The pin anchors on the window (``window_root_pin``); a family realises it at its OWN first
    onset there -- the window's first strike for the held support and the suspension support, its
    first beat for the leaping bass, its first drawn onset for the moving peer. That is the
    earliest moment the voice can sound the root, and it is the onset all four families already
    used; carrying the rule as planner data changed which SPELLING they read, not which note."""
    return pin is not None and onset_index == 0
