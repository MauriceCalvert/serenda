# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Instrument and voice-capability dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction
from common.constants import MIDI_PROGRAM_HARPSICHORD

@dataclass(frozen=True)
class IntervalVocabulary:
    step_bias:                        float  # fraction of moves that are stepwise; [0, 1]
    max_leap_semitones:               int    # STYLISTIC ceiling from affect (clamped at generation)
    ascending_bias:                   float  # fraction of moves that ascend; [0, 1]
    chromaticism:                     str    # "none" | "chromatic_passing" | "augmented_sixth"
    min_characteristic_leap_semitones: int    # kopfmotiv must contain >= 1 interval this wide

def assert_tessitura_in_compass(
    *, name: str, sounding_low: int, sounding_high: int,
    tessitura_low: int | None, tessitura_high: int | None,
) -> None:
    """The one planning-band rule (#0018, v1_5 OD-C): a tessitura ceiling lies inside the sounding
    range, and a tessitura floor lies in [sounding_low, planning_high). Shared by `Instrument` (when
    a piece composes) and the instrument-schema validator (when the YAML loads, #0380), so the file
    and the object answer to the same bounds."""
    assert tessitura_high is None or sounding_low < tessitura_high <= sounding_high, (
        f"{name}: tessitura_high {tessitura_high} must lie inside the sounding range "
        f"({sounding_low}, {sounding_high}]"
    )
    planning_high: int = sounding_high if tessitura_high is None else tessitura_high
    assert tessitura_low is None or sounding_low <= tessitura_low < planning_high, (
        f"{name}: tessitura_low {tessitura_low} must lie inside [{sounding_low}, planning_high "
        f"{planning_high})"
    )


@dataclass(frozen=True)
class Instrument:
    name:          str
    sounding_low:  int   # concert-pitch MIDI
    sounding_high: int   # concert-pitch MIDI
    written_low:   int   # for transposing instruments; equals sounding for non-transposing
    written_high:  int
    transposition: int   # semitones: written = sounding + transposition; 0 for non-transposing
    monophonic:    bool
    # #0018 (OD-4) / v1_5 OD-C: the idiomatic planning band -- period
    # keyboard writing VISITS the extreme keys, it does not live
    # there. Planners cap registers and arc apexes inside
    # [planning_low, planning_high] (L003 soft hints); the sounding
    # range stays the hard limit and the checker's range fault is
    # unchanged.
    tessitura_high: int | None = None
    tessitura_low: int | None = None
    # General MIDI program for a truthful rendered audition (the .note score is
    # timbre-agnostic). Defaults to the harpsichord so the keyboard genres are
    # unchanged; a consort instrument (recorder = 74) overrides it from its
    # YAML, so the SAT consort no longer plays back as a harpsichord (TV-3).
    gm_program: int = MIDI_PROGRAM_HARPSICHORD
    # Physical-instrument identity (#0074, voice_instrument_model.md S3):
    # two bindings with the same body are the SAME physical instrument -- a
    # keyboard's two hands ride one harpsichord, so they share one body and
    # one playable compass; a consort's voices each have their own body.
    # Empty falls back to `name` in voice_compass(), so a bare Instrument
    # still groups sanely by its own name (one voice, one body).
    body: str = ""
    # The key `voice_planning_band()` groups by (#0400). Empty = the physical `body`,
    # so a keyboard's two hands share the body's UNION planning band -- the historic
    # keyboard frame, where voice:hand is not a fixed binding and a hand wanders. A
    # voice bound to ONE hand for the whole piece (a mixed consort: flute + harpsichord
    # right hand + left hand) sets its own name here instead, so it PLANS in that hand's
    # own tessitura while its COMPASS stays the body union -- the hand can still reach
    # into the other's keys, it just does not plan there.
    planning_body: str = ""
    # The capability port's pitch-set lock (#0111, Phase-2 seam): the concert
    # MIDI of a valveless natural brass's 1st partial. None for every chromatic
    # body (the recorders, flute, the keyboard) -- the data already lives in the
    # YAML actuator + `ActuatorReach.harmonics`, this is the field that lets it
    # flow through the object the planners read. Unused in Phase 1
    # (`playable_pitches()` returns None whenever this is None); Phase 2 fills
    # `VoiceCapability.playable_pitches` from it so a trumpet is a set-constructor
    # drop-in, not a generator-interface change.
    harmonics_fundamental: int | None = None
    # Notes the carrying actuator can sound at once (1 for a monophonic line,
    # the keyboard hand's polyphony otherwise). The capability port's
    # hand-reach seam (playability vertical veto); 1 by default.
    max_simultaneous: int = 1
    # The PHYSICAL breath constraint of the carrying actuator: a wind player's
    # lungs cap how long a line can sound without a rest. `requires_rest` is
    # True for a breath-driven body (recorders, flute, oboe, the natural brass);
    # False for the keyboards, the bowed strings, and the bellows-fed organ.
    # `breath_unit` is the longest continuous (gapless) span the body may sound
    # before a breath, in whole-note units; None when `requires_rest` is False.
    # Sourced from the instrument YAML actuator (driver_scoring._capability_fields),
    # so the physical fact lives with the instrument, never the genre.
    requires_rest: bool = False
    breath_unit: Fraction | None = None

    def __post_init__(self) -> None:
        assert_tessitura_in_compass(
            name=self.name, sounding_low=self.sounding_low, sounding_high=self.sounding_high,
            tessitura_low=self.tessitura_low, tessitura_high=self.tessitura_high,
        )

    def planning_high(self) -> int:
        """The register ceiling planners budget against (#0018)."""
        if self.tessitura_high is None:
            return self.sounding_high
        return self.tessitura_high

    def planning_low(self) -> int:
        """The register floor planners budget against (v1_5 OD-C)."""
        if self.tessitura_low is None:
            return self.sounding_low
        return self.tessitura_low

    def in_range(self, *, pitch: int) -> bool:
        """Whether this instrument can sound *pitch* (operator law 2026-06-29:
        voice==instrument; the instrument owns its allowable notes). A chromatic
        body admits every pitch in its contiguous sounding range; a restricted
        body (natural brass) admits only its harmonic subset. This is the
        predicate the generators' single-exit range assert calls -- a note that
        fails it is a born-in-compass bug to fix at the generator's source, never
        a pitch to fold/clamp."""
        allowed: frozenset[int] | None = self.playable_pitches()
        if allowed is None:
            return self.sounding_low <= pitch <= self.sounding_high
        return pitch in allowed

    def playable_pitches(self) -> frozenset[int] | None:
        """The hard pitch SET this instrument can sound across its compass
        (#0111): None for every chromatic body (= every pitch in
        [sounding_low, sounding_high]); the harmonic series of
        `harmonics_fundamental` for a valveless natural brass. A range is the
        contiguous degenerate case of an allowed set; the series is the general
        case. The natural-brass branch reaches the one pure series-builder
        (A007) via a lazy import so the common chromatic path never touches the
        instrumentation layer."""
        if self.harmonics_fundamental is None:
            return None
        from playability.playability import natural_harmonics
        return natural_harmonics(
            fundamental=self.harmonics_fundamental,
            lo=self.sounding_low, hi=self.sounding_high,
        )

@dataclass(frozen=True)
class VoiceCapability:
    """The per-voice instrument capability the generators choose WITHIN
    (#0111): the canonical capability PORT carried by the domain, so every
    generator reads ONE object (A007) instead of re-deriving a voice's means
    from `Scoring.assignments`. A range is the contiguous degenerate case of an
    allowed pitch set (`playable_pitches is None`); a natural-brass harmonic
    series is the general case (Phase 2). Built once at brief/scoring time and
    deterministic (A005: no RNG), one per voice.

    `playable_pitches is None` means "every pitch in `compass`" -- every
    chromatic body and the keyboard. `compass` is the HARD sounding gate (the
    range fault's authority, #0074); `planning_band` is the SOFT register frame
    octaves are budgeted against (#0079). `max_simultaneous` is the Phase-3 seam
    (chordal simultaneity), carried now so later genres are set-constructor
    drop-ins, not interface surgery."""
    compass:          tuple[int, int]        # hard sounding range (lo, hi), inclusive
    planning_band:    tuple[int, int]        # soft register-planning band (lo, hi)
    playable_pitches: frozenset[int] | None  # None = every pitch in compass (chromatic)
    max_simultaneous: int                    # notes the carrying actuator holds at once
    # The physical breath capability of the carrying actuator (mirrors
    # Instrument): whether the body must rest to breathe, and the longest
    # gapless span it may sound before a breath (whole-note units). Consumed by
    # the breath pass (playability.breath) that opens a rest when a wind line would
    # overrun it. Defaults to the non-wind case so a keyboard/string voice and
    # every partial fixture are unaffected.
    requires_rest:    bool = False
    breath_unit:      Fraction | None = None

    def allows(self, pitch: int) -> bool:
        """Is `pitch` playable on this voice -- in compass AND (natural brass)
        on the harmonic series? The per-note membership the generators filter
        candidate pitches through BEFORE selection (D010 prevent). For a
        chromatic voice this is exactly the compass test."""
        lo, hi = self.compass
        if not (lo <= pitch <= hi):
            return False
        return self.playable_pitches is None or pitch in self.playable_pitches
