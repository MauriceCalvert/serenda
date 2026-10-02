"""The SECOND-VOICE CONTRACT shared by every spun figuration family (docs/Tier3_Design/figure_memory.md S6): one
per-window object, ``SpunWindow``, and one per-onset object over it, ``SpunOnset``.

Why objects rather than keyword lists. Five second voices -- the held strong-beat support (spun_support), the
suspension support (spun_suspension), the parallel-6ths shadow (spun_parallel), the moving peer (spun_peer, bound by
spun_dialogue) and the leaping bass (spun_leapbass) -- each consume a DIFFERENT subset of what their caller knows.
The contract used to be a bare ``Callable[..., ...]`` with the arguments spelled out once per implementation, and an
ellipsis erases the parameter list, so a widened call site could reach an implementation that was not widened.

One window object removes that failure mode rather than detecting it. It is built once per chord window by the
plan's fill 2 (`spun_window.second_window`, called from `planner.spun_line_span`), and widening the contract means
adding a FIELD, which every family keeps compiling against because it reads only the fields it needs. Every field is
required: the builder knows all of them, so a default here would only hide a caller that forgot one. Every field is
pitch-independent of the second voice, so a planner builds the objects before it chooses a pitch.

Each family exposes the same per-onset functions over these objects -- its onsets, ``onset(window, j, onsets) ->
SpunOnset``, ``candidates(onset)``, ``ordered(onset, state)``, ``start(window, prev_pos)`` and ``advance(state,
onset, pos)`` -- and G is the line kernel's greedy walk over exactly them (`planner.line_kernel.greedy_line`, through
the adapters of `planner.spun_line_families`).

The render's own RETURN is stated here too: ``SpunEmit``, the span's spelled notes and the S7.5 trace lines its line
plan states (figure_memory.md S6).
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    HARMONIC_FUNCTION_TONIC,
    ROOT_PIN_WINDOW_BAR_START,
    ROOT_PIN_WINDOW_EVERY,
    ROOT_PIN_WINDOW_NONE,
    ROOT_PIN_WINDOW_TONIC,
)
from common.domain import HarmonicSlot, Note, RootPin, RootPinRule
from common.domain_breath import BreathTouch
from common.domain_leapbass import BassOnset
from common.domain_line_plan import RawNote
from register.skeleton import PosMidi
from theory.harmony import parse_key
from theory.metre import is_strong_beat_onset, strong_beat_onsets_in_range


@dataclass(frozen=True)
class WindowSeat:
    """Where the second voice sits in one chord window: its diatonic SEAT against the window's planned root (the
    support seat, `register.support_seat.planned_support_seat`), its instrument compass (sounding low, high), the
    position -> sounding MIDI map of the span's key, and its planned LANE (lo, hi), which the moving peer ranks toward
    (S1.0 C14)."""
    base_pos: int
    compass: tuple[int, int]
    pos_midi: PosMidi
    lane: tuple[int, int]


@dataclass(frozen=True)
class WindowChord:
    """The window's harmony as the second voice reads it: the applied-dominant leading tones it must avoid (empty
    on a diatonic slot), the mandatory quality tones (7th, dim/aug 5th; empty on a plain triad), the chord's pitch
    classes, and the plan's ROOT PIN for this voice (`window_root_pin`; None where it owes no root, #0381)."""
    raised_pcs: frozenset[int]
    quality_pcs: frozenset[int]
    chord_pcs: frozenset[int]
    root_pin: "RootPin | None"


@dataclass(frozen=True)
class PeerWindow:
    """The moving peer's planned rhythm in this window: its bar's DRAWN 16th slots, the metre's slot rates (the
    cap's priority), and today's hand-over APPROACH target (MIDI) on a window that ends a hand-over bar, else None
    (#0333 Part 2; figure_memory.md A.0 R20)."""
    pattern: tuple[int, ...]
    rates: tuple[float, ...]
    approach: int | None


@dataclass(frozen=True)
class SpunWindow:
    """One CHORD WINDOW of a spun span as its second voice sees it -- the whole bar, or one half of it on a
    half-bar-clock piece (prelude_break_plan.md S5.3 B3). ``part`` / ``runner`` are the second voice's part and the
    runner's; ``key`` is (bar, window index); ``bounds`` the window's, ``bar_span`` the bar's (what is drawn per
    bar). ``runner_notes`` are the window's runner notes and ``clear_midi`` their extreme on the second voice's side
    (`spun_vertical.figure_clear_midi`). ``peer`` is None exactly on a non-dialogue family. ``prev_runner`` /
    ``prev_second`` are the two SEEDS, keyed by part: each part's last notes before the window (EMPTY at the piece's
    start, after a pedal span, and for a part that did not sound there). ``breath`` is the phrase breath touching the
    window (stage BR.1, `common.domain_breath.BreathTouch`, read off the runner's window at the same key by
    `planner.spun_line_span`), None elsewhere: every family reads its part of the breath off it through the role
    table (`realizer.spun_breath`). ``bass`` is the leaping bass's DRAWN bar (stage M1w, a Bach model bar
    stamped on the span, `common.domain_leapbass`), bound by `planner.spun_line_span.bind_window`; None on every other
    family, and today on every leaping bass too: the drawn bass is BUILT, NOT ENABLED (Bob refused it; no compose
    stamps a drawn bar), so the leaping bass keeps BWV 850's every-beat strike."""
    part: int
    runner: int
    key: tuple[int, int]
    bounds: tuple[Fraction, Fraction]
    bar_span: tuple[Fraction, Fraction]
    metre: tuple[int, int]
    runner_notes: tuple[RawNote, ...]
    runner_above: bool
    clear_midi: int
    seat: WindowSeat
    chord: WindowChord
    peer: PeerWindow | None
    prev_runner: tuple[Note, ...]
    prev_second: tuple[Note, ...]
    breath: BreathTouch | None
    bass: tuple[BassOnset, ...] | None

    def __post_init__(self) -> None:
        assert self.part != self.runner, (
            f"window {self.key}: the second voice and the runner share part {self.part} -- the span's planned texture "
            f"seats its runner and principal on different parts (L004)")
        assert self.bar_span[0] <= self.bounds[0] < self.bounds[1] <= self.bar_span[1], (
            f"window {self.key}: bounds {self.bounds} do not lie inside the bar {self.bar_span} -- a chord window is "
            f"its slot clipped to the bar (register.chord_window.bar_windows)")


@dataclass(frozen=True)
class SpunOnset:
    """One second-voice onset of a window, with every per-onset value a family reads (`spun_vertical.spun_onset`
    builds it): its index ``j``, attack and sounding ``end``; whether it is a strong beat; the figure note sounding
    at the attack and the figure's direction into it; the pitch classes a semitone off every figure note sounding
    under it (`semitone_rub_pcs`); whether it states the window's pinned root (`owes_root`); the window's chord where
    it is the first onset of a window that opens inside its bar (else empty); and the peer's approach target at its
    last onset (else None)."""
    window: SpunWindow
    j: int
    onset: Fraction
    end: Fraction
    strong: bool
    fig_midi: int
    fig_dir: int
    rub_pcs: frozenset[int]
    states_root: bool
    change_pcs: frozenset[int]
    approach: int | None


@dataclass(frozen=True)
class SpunEmit:
    """What the render returns for one span (`spun_gesture.render_spun_span`, figure_memory.md S6): its spelled
    notes and its S7.5 trace lines (`realizer.spun_plan_trace`), which the span loop writes. A pedal span's emit
    carries no line (`realize_span`)."""
    notes: tuple[Note, ...]
    lines: tuple[str, ...]


def unstated_quality(window: SpunWindow) -> frozenset[int]:
    """The window's mandatory QUALITY tones (7th, dim/aug 5th: `WindowChord.quality_pcs`) its planned runner does not
    sound: what a second voice wants to state so a planned seventh or altered chord is heard (#0329 sub-case 3). The
    peer's, the suspension's and the held support's want start from it, each shrinking it as it states a tone; its
    one home (L017). Empty on a triad, and wherever the figure sounds the tone itself."""
    return window.chord.quality_pcs - frozenset(m % 12 for _o, _d, m, _g in window.runner_notes)  # lawcheck: L028 midi -> pitch class


def window_strikes(window: SpunWindow) -> list[Fraction]:
    """The onsets a HELD second voice strikes in *window*: its strong beats, and the window's own start -- a new
    chord is struck where it begins even on a weak beat (the second half of a 2/4 bar), or the support would sustain
    the previous chord's tone under it. A whole bar starts on its downbeat, which is already strong, so a bar-clock
    bar strikes exactly as before."""
    start, end = window.bounds
    return sorted(set(strong_beat_onsets_in_range(start=start, end=end, metre=window.metre)) | {start})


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
        slot.function == HARMONIC_FUNCTION_TONIC and slot.root_pc == parse_key(slot.local_key)[0]
        and is_strong_beat_onset(onset=win_start, metre=metre))


def owes_root(*, pin: "RootPin | None", onset_index: int) -> bool:
    """True where this second-voice onset is the one that states the window's pinned ROOT.

    The pin anchors on the window (``window_root_pin``); a family realises it at its OWN first
    onset there -- the window's first strike for the held support and the suspension support, its
    first beat for the leaping bass, its first drawn onset for the moving peer. That is the
    earliest moment the voice can sound the root, and it is the onset all four families already
    used; carrying the rule as planner data changed which SPELLING they read, not which note."""
    return pin is not None and onset_index == 0
