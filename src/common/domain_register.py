"""Register-authority domain types: the frame, its events, and the solved script.

The one register fabric (register_authority.md S4, register_authority_specs.md S4.1). A
per-piece RegisterFrame (drawn), a chain of RegisterEvents (the only motivated register
moves), and the RegisterScript (per voice, bar and chord window, solved globally). Everything here is a
frozen plan-side value (A005/L022); the draw lives in register_frame_draw, the solve in
register_script_solve, the proofs in the SeamLedger (domain_register_ledger).

Voice keys are the part-index convention (int; 0 = the formation's first part). Bars are 1-based
absolute; onsets are whole-note Fractions from piece start. Home/apex/gather MIDI values are
SOUNDING-CENTRE space (the mined 54.0/71.5 space); BarWindow.target is SEAT space
(root-anchor), converted per span by register_script_solve (S4.4) -- save a joint secondary node's POINT window
(KB3.8a.2), whose target is the member's sounding pitch, lo = target = hi. Structural invariants that
need only the object's own fields are asserted here; compass/joint/event-adjacency proofs that
need Scoring or the span chain live in plan_invariants_register (report-only, S4.5).
"""
from collections.abc import Mapping
from dataclasses import dataclass, field
from fractions import Fraction

REGISTER_EVENT_KINDS: tuple[str, ...] = (
    "continuation", "entry", "sequence_walk", "exchange", "gather")
REGISTER_SHAPE_CLASSES: tuple[str, ...] = (
    "early_corridor", "mid_crest", "late_singleton", "flat")


@dataclass(frozen=True)
class HomeBand:
    centre: float        # sounding-centre MIDI; rounded to nearest st only at window build
    half_width: int      # half-band, semitones


@dataclass(frozen=True)
class ApexSpan:
    bar_lo: int
    bar_hi: int
    midi_by_voice: Mapping[int, int]


@dataclass(frozen=True)
class GatherSpec:
    bars_from_end: int
    target_by_voice: Mapping[int, int]


@dataclass(frozen=True)
class HomeShift:
    joint_bar: int
    delta_by_voice: Mapping[int, int]


@dataclass(frozen=True)
class RegisterFrame:
    """The per-piece frame, one entry per framed part (nvoice_parts.md S3.1). The S2 inner-rank frame
    (`inner` / `InnerRank`: phi per runner state, reach) and its outer-pair guard were deleted at the parts
    core's K8 (S9.1 A22), and a middle part is framed by its own row. KB3.8a.1 (S10.6 item 224) adds the COMPANION
    GEOMETRY the N>=3 register DP's secondary rows read, by part: `pair_floors` (R7(b) per within-body adjacent pair,
    both orientations), `companion_floor` (A2, keyed by a part whose artefact row is an OUTER one -- the row order,
    not the K8 rank frame) and `member_band` (each part's band of bar medians, MIDI in sounding-centre space, re-centred
    on its drawn home); all three empty on every 2-row frame."""
    home: Mapping[int, HomeBand]        # voice -> band
    shape: Mapping[int, str]            # voice -> shape class (REGISTER_SHAPE_CLASSES)
    apex: ApexSpan
    opening: Mapping[int, int]          # voice -> disposition st vs home
    gather: GatherSpec
    home_shift: HomeShift | None        # None unless M1 attests bimodality (S1: always None)
    # The COMPANION GEOMETRY the N>=3 register DP's secondary rows read (KB3.8a.1, nvoice_parts.md S10.6 item 224;
    # planner.register_companion_floors): R7(b) per (runner part, adjacent companion part), A2 per outer runner part,
    # and each part's member band (lo, hi) in MIDI. Empty on every 2-row frame.
    pair_floors: Mapping[tuple[int, int], float] = field(default_factory=dict)
    companion_floor: Mapping[int, float] = field(default_factory=dict)
    member_band: Mapping[int, tuple[float, float]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        assert set(self.home) == set(self.shape) == set(self.opening), (
            f"frame voice keys disagree: home {sorted(self.home)}, shape "
            f"{sorted(self.shape)}, opening {sorted(self.opening)}")
        assert {v for pair in self.pair_floors for v in pair} | set(self.companion_floor) | set(
            self.member_band) <= set(self.home) and all(lo <= hi for lo, hi in self.member_band.values()), (
            f"frame companion geometry names parts outside the framed {sorted(self.home)}, or an inverted band: "
            f"pair floors {dict(self.pair_floors)}, A2 {dict(self.companion_floor)}, bands {dict(self.member_band)}")
        for voice, klass in self.shape.items():
            assert klass in REGISTER_SHAPE_CLASSES, (
                f"voice {voice} shape {klass!r} not in {REGISTER_SHAPE_CLASSES}")
        assert self.apex.bar_lo <= self.apex.bar_hi, (
            f"apex range inverted: {self.apex.bar_lo}..{self.apex.bar_hi}")

    def breaks_apex(self, *, voice: int, bar: int, hi: int) -> bool:
        """APEX SUPREMACY (register_authority_specs.md S4.1): a window sounding up to *hi* in *bar* passes the
        voice's summit -- anywhere for a corridor shape, outside the apex span for a late singleton. The one
        statement of the rule: the register DP refuses such a seat where it is chosen (S1.0 C29) and the
        validator reports one that reaches the script."""
        in_span: bool = self.shape[voice] == "late_singleton" and self.apex.bar_lo <= bar <= self.apex.bar_hi
        return hi > self.apex.midi_by_voice[voice] and not in_span


@dataclass(frozen=True)
class RegisterEvent:
    kind: str                                    # REGISTER_EVENT_KINDS
    onset: Fraction                              # event onset, absolute whole-note units
    carriage: Mapping[int, tuple[str, str]]      # voice -> (material_before, material_after);
                                                 # exchange = the permutation mapping (before !=
                                                 # after); every other kind before == after

    def __post_init__(self) -> None:
        assert self.kind in REGISTER_EVENT_KINDS, (
            f"event kind {self.kind!r} not in {REGISTER_EVENT_KINDS}")
        if self.kind != "exchange":
            for voice, (before, after) in self.carriage.items():
                assert before == after, (
                    f"non-exchange {self.kind} carriage for voice {voice} moves "
                    f"{before!r}->{after!r}; only exchange permutes material")


@dataclass(frozen=True)
class BarWindow:
    target: int          # SEAT space (root-anchor), converted from the home per S4.4; a secondary's point window
                         # (KB3.8a.2) holds its member's sounding pitch
    lo: int
    hi: int              # SOUNDING-SURFACE space: reserves CHROMATIC_RAISE_SEMITONES on
                         # raised-pc slots and ORNAMENT_HEADROOM_ST on ornament slots (S12 risk 5)

    def __post_init__(self) -> None:
        assert self.lo <= self.hi, f"window inverted: [{self.lo}, {self.hi}]"


@dataclass(frozen=True)
class RegisterScript:
    """Keyed (voice, bar, window) (prelude_voices.md S4.3, S1.0 C12). `bars` holds each bar's FIRST
    window, w=0 -- the bar's whole window where the harmony holds, and the one every validator and ledger
    builder reads. `later` holds a split bar's later windows, w >= 1, for the voices the plan seats there
    (from S1.0 the principal's, derived by the render's own seat rule; from KB3.8a.2 a joint node's secondaries,
    solved); `register_lanes` stamps both as
    lanes the render seats from (S1.0 C14), and nothing judges the later ones until S1.3."""
    bars: Mapping[int, tuple[BarWindow | None, ...]]  # voice -> per-bar, 1-based, whole piece;
                                                      # None = TACET, never forward-filled
    events: tuple[RegisterEvent, ...]
    later: Mapping[tuple[int, int, int], BarWindow] = field(default_factory=dict)  # (voice, bar, w>=1)

    def __post_init__(self) -> None:
        lengths = {len(windows) for windows in self.bars.values()}
        assert len(lengths) <= 1, (
            f"voices cover different bar spans: {[(v, len(w)) for v, w in self.bars.items()]}")
        for voice, bar, w in self.later:
            assert voice in self.bars and 1 <= bar <= len(self.bars[voice]) and w >= 1, (
                f"later window {(voice, bar, w)}: a later window is (a scripted voice, a bar of the piece, w >= 1)"
                f" -- w=0 is the bar's own entry in `bars`")
            assert self.bars[voice][bar - 1] is not None, (
                f"later window {(voice, bar, w)} on a TACET bar: a voice silent at the bar's first window has "
                f"no seat for its later ones to follow -- script the first window or drop the later one")
            assert w == 1 or (voice, bar, w - 1) in self.later, (
                f"later window {(voice, bar, w)} skips window {w - 1}: a bar's windows are consecutive")

    def window(self, *, voice: int, bar: int, bar_length: Fraction,
               onset: Fraction | None = None, w: int = 0) -> BarWindow | None:
        """The window for (voice, bar, *w*); None = TACET (never forward-filled). *w* is the chord
        window within the bar (S1.0 C12): 0 reads `bars`, w >= 1 reads `later` and refuses a window
        the plan does not script. `onset` is a GUARD, not a selector: a window has no before/after
        sides at an event, so the accessor cannot key an event's side. At an event bar a caller that passes no `onset` has
        not reckoned with the event -- window() refuses that read (pass the onset to acknowledge
        it). `bar_length` maps each event's absolute onset to its bar (`event_bar`), so the guard
        is correct at ANY bar length, not only unit bars."""
        assert voice in self.bars, f"voice {voice} not in script {sorted(self.bars)}"
        windows = self.bars[voice]
        assert 1 <= bar <= len(windows), (
            f"bar {bar} out of range 1..{len(windows)} for voice {voice}")
        if onset is None:
            for event in self.events:
                assert event_bar(onset=event.onset, bar_length=bar_length) != bar, (
                    f"bar {bar} carries event {event.kind} at {event.onset}; window() needs "
                    f"an onset to acknowledge the event bar")
        if w == 0:
            return windows[bar - 1]
        assert (voice, bar, w) in self.later, (
            f"window {w} of bar {bar} is not scripted for voice {voice}: the bar has no such window, or the "
            f"plan does not seat this voice in it (later windows scripted: "
            f"{sorted(k for k in self.later if k[:2] == (voice, bar))})")
        return self.later[(voice, bar, w)]


def event_bar(*, onset: Fraction, bar_length: Fraction) -> int:
    """The 1-based bar containing an absolute onset (register_events / ledger keying)."""
    return int(onset // bar_length) + 1
