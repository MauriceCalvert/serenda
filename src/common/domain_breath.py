"""The PHRASE BREATH, a plan event (stage BR of the N-voice parts lane; the BR design's S6): where a spun piece's two
parts land together on a phrase end, hold, and fall silent together before the next unit's downbeat -- his exemplar,
`invention_C_1008` bars 17 and 26 (2026-10-01: "All of them lack breath pauses, like inventions").

- `BreathSite`: a SUITABLE phrase end, its tier and its geometry in whole notes from the piece's start (S3.3, S4.1),
  with its landing's time in seconds at the brief's tempo -- what the walk of S3.2 chooses among
  (`planner.phrase_breath_suit` builds it).
- `PhraseBreath`: a site the walk TOOK, with the motion that ran before it and the plain phrase end a comma was
  preferred over (`planner.phrase_breath_plan`). It is the event fill 1 builds at source and fill 2 lands with.
- `BreathTouch`: fill 1's RESOLUTION of a breath (`planner.phrase_breath_runner`), carried on every line-plan window
  the breath touches (`PlannedWindow.breath`): how the runner meets it, who carries the approach rhythm over P, the
  runner's landing member, and the rhythms -- the one fact the trace, fill 2 and the gesture's assert read.

Not `PresenceRest`: that is ONE part's planned silence, its `breath` cause an INSTRUMENT's breath. A phrase breath is
a joint two-part gesture whose silence is its last quarter (docs/Tier1_Normative/vocabulary.md, "phrase breath").
Every invariant the design states on the event is asserted here, never relaxed.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants_breath import (
    BREATH_AFTER_SECONDS,
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_KINDS,
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
    BREATH_MODE_LANDS_AT_P,
    BREATH_MODES,
    BREATH_TIER_COMMA,
    BREATH_TIER_PLAIN,
    BREATH_TIER_THINNING,
    COMMA_MAX_FELT_BEATS,
    COMMA_PREFERENCE_SECONDS,
)
from common.constants_duration import VALID_DURATIONS
from common.constants_figuration import DIATONIC_DEGREE_COUNT


@dataclass(frozen=True)
class BreathSite:
    """A suitable phrase end: its tier and geometry. Offsets are whole notes from the piece's start (bar 1 at 0)."""
    bar: int                          # the phrase end's last bar (1-based): the breath sounds at its end
    kinds: frozenset[str]             # why it is a phrase end, within BREATH_KINDS
    tier: str                         # BREATH_TIER_COMMA | BREATH_TIER_THINNING | BREATH_TIER_PLAIN
    window_start: Fraction            # W's start: the phrase end's last chord window, which ends at the barline
    barline: Fraction                 # the bar's end, the next unit's downbeat
    release: Fraction                 # where both parts fall silent: the barline less the release R
    landing: Fraction                 # t, the joint landing
    arrival: Fraction | None          # a, the thinning comma's arrival (W's start: the bass lands), else None
    approach: Fraction                # P, the approach's start (into the arrival at a thinning comma, else the landing)
    span: Fraction                    # S, the landing and the release
    felt: Fraction                    # the felt beat (`theory.tempo_notation.felt_beat_length`)
    seconds: Fraction                 # the landing's time in seconds from the piece's start, at the brief's tempo
    root_pc: int                      # W's root: the lower part's landing tone
    upper_landing_pc: int             # the upper part's landing tone: the tonic at a full comma, else W's third
    dominant_root_pc: int | None      # V's root, held over the approach at a comma; None at a plain breath

    def __post_init__(self) -> None:
        assert self.bar >= 1 and self.kinds and self.kinds <= BREATH_KINDS, (
            f"a breath site at bar {self.bar} names kinds {sorted(self.kinds)}: kinds are a non-empty subset of "
            f"{sorted(BREATH_KINDS)} (BR design S3.1)")
        assert self.tier in (BREATH_TIER_COMMA, BREATH_TIER_THINNING, BREATH_TIER_PLAIN), (
            f"bar {self.bar}: the tier {self.tier!r} is not comma, thinning or plain")
        into = self.landing if self.arrival is None else self.arrival
        assert into - self.span <= self.approach <= into and self.landing < self.release < self.barline, (
            f"bar {self.bar}: the approach {self.approach}, landing {self.landing}, release {self.release} and barline "
            f"{self.barline} are out of order (P <= t < release < barline, the approach at most one span long)")
        assert self.barline - self.release in VALID_DURATIONS, (
            f"bar {self.bar}: the release {self.barline - self.release} is no legal value: R is the legal value nearest "
            f"a quarter of the span (S4.1)")
        assert self.span == self.barline - self.landing and self.window_start <= self.landing, (
            f"bar {self.bar}: the landing {self.landing} crosses W's chord change at {self.window_start}, or the span "
            f"{self.span} is not the landing to the barline")
        assert (self.arrival is None) == (self.tier != BREATH_TIER_THINNING), (
            f"bar {self.bar}: only a thinning comma has an arrival (tier {self.tier}, arrival {self.arrival})")
        assert self.arrival is None or self.arrival == self.window_start < self.landing, (
            f"bar {self.bar}: a thinning comma's arrival {self.arrival} is the landing window's start "
            f"{self.window_start}, before its landing {self.landing}")
        assert self.tier != BREATH_TIER_COMMA or (
            self.landing == self.window_start and self.span <= COMMA_MAX_FELT_BEATS * self.felt), (
            f"bar {self.bar}: a full comma lands at W's start and spans at most {COMMA_MAX_FELT_BEATS} felt beats "
            f"(landing {self.landing}, W {self.window_start}, span {self.span}, felt {self.felt}): a longer tonic "
            f"window is a thinning comma")
        assert (self.dominant_root_pc is None) == (self.tier == BREATH_TIER_PLAIN), (
            f"bar {self.bar}: a comma (and only a comma) holds the dominant root (tier {self.tier}, "
            f"dominant {self.dominant_root_pc})")


@dataclass(frozen=True)
class PhraseBreath(BreathSite):
    """A site the walk took (S3.2): *motion* is the seconds of motion since the last breath's barline (or the piece's
    start); *preferred_over* the plain phrase end it was preferred over as a comma, (its bar, its landing's seconds)."""
    motion: Fraction
    preferred_over: tuple[int, Fraction] | None

    def __post_init__(self) -> None:
        super().__post_init__()
        assert BREATH_AFTER_SECONDS <= self.motion <= self.seconds, (
            f"bar {self.bar}: a breath lands {float(self.motion):.3f} s after the last breath's barline: his rule "
            f"breathes only after {BREATH_AFTER_SECONDS} s of motion")
        assert self.preferred_over is None or (
            self.tier != BREATH_TIER_PLAIN and self.preferred_over[0] < self.bar
            and 0 < self.seconds - self.preferred_over[1] <= COMMA_PREFERENCE_SECONDS), (
            f"bar {self.bar}: preferred over {self.preferred_over}: only a comma is preferred, over an earlier plain "
            f"phrase end landing at most {COMMA_PREFERENCE_SECONDS} s before it")


@dataclass(frozen=True)
class BreathTouch:
    """Fill 1's resolution of *breath* (the BR design's S4.3, S6), on every window the breath touches: the runner's
    (fill 1 sets it) and the principal's (`planner.spun_lines` copies it). *runner_mode*: the runner walks the slowed
    approach, HOLDS the comma's dominant root (a runner below its principal), or lands at P (the residual: its one
    approach note is its landing). *carrier*: the part sounding the approach rhythm over P -- the runner where it
    walks, else the principal. *runner_member*: the runner's landing member over W's root. *approach_rhythm*: the one
    approach rhythm of the breath (S5.2), the IOIs it tiles from P; *continuation_rhythm*: the thinning comma's over
    [arrival, landing), else None. *slowed*: whether the approach rhythm is the span's cell SLOWED (S4.2), else the
    cell's own; *opening*: the member, over the approach window's planned seat, the runner sounds at P -- the dominant
    root where it holds, its landing member where it lands at P. The last two are the trace's (D003; the BR design's
    S8), read by `realizer.spun_plan_trace`."""
    breath: PhraseBreath
    runner_mode: str
    carrier: str
    runner_member: int
    approach_rhythm: tuple[Fraction, ...]
    continuation_rhythm: tuple[Fraction, ...] | None
    slowed: bool
    opening: int

    def __post_init__(self) -> None:
        tier = self.breath.tier
        assert self.runner_mode in BREATH_MODES and self.carrier == (
            BREATH_CARRIER_RUNNER if self.runner_mode == BREATH_MODE_APPROACH else BREATH_CARRIER_PRINCIPAL), (
            f"bar {self.breath.bar}: runner mode {self.runner_mode!r} with carrier {self.carrier!r}: the runner carries "
            f"the approach rhythm exactly when it walks the approach (S4.3)")
        assert (self.runner_mode != BREATH_MODE_HOLD or tier != BREATH_TIER_PLAIN) and (
            self.runner_mode != BREATH_MODE_LANDS_AT_P or tier == BREATH_TIER_PLAIN), (
            f"bar {self.breath.bar}: a {tier} breath with runner mode {self.runner_mode!r}: only a comma holds its "
            f"dominant, and only a plain breath's residual lands at P")
        assert self.runner_member in (BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD) and (
            tier != BREATH_TIER_COMMA or self.runner_member == BREATH_MEMBER_ROOT), (
            f"bar {self.breath.bar}: the runner lands on member {self.runner_member}: the root or the third, and the "
            f"tonic (the root) at a full comma")
        assert self.approach_rhythm and min(self.approach_rhythm) > 0 and (self.continuation_rhythm is None) == (
            tier != BREATH_TIER_THINNING), (
            f"bar {self.breath.bar}: approach rhythm {self.approach_rhythm}, continuation {self.continuation_rhythm}: "
            f"a positive approach rhythm, and a continuation exactly at a thinning comma")
        assert 0 <= self.opening < DIATONIC_DEGREE_COUNT and (
            self.runner_mode != BREATH_MODE_HOLD or self.opening == BREATH_MEMBER_ROOT) and (
            self.runner_mode != BREATH_MODE_LANDS_AT_P or self.opening == self.runner_member), (
            f"bar {self.breath.bar}: the runner ({self.runner_mode}) opens on member {self.opening}: a diatonic offset "
            f"over the seated root, the dominant root where it holds, its landing member where it lands at P (S4.3)")

    def landed(self, *, onset: Fraction, end: Fraction, held: bool) -> bool:
        """Whether the last note of a part's window holding the landing -- sounding from *onset* to *end* -- is its
        joint landing (S6, critique 2 build MAJOR 1): it sounds at the landing, unbroken to the release and no further
        (no note sounds in the release), and it is ATTACKED at the landing, at the thinning comma's arrival, at P by
        the residual's runner, or on a HELD voice's own earlier strike (*held*)."""
        b = self.breath
        return onset <= b.landing < end == b.release and (held or onset in {
            b.landing, b.arrival, b.approach if self.runner_mode == BREATH_MODE_LANDS_AT_P else b.landing})
