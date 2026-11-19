# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Instrument and voice-capability dataclasses (see common.domain facade)."""

from dataclasses import dataclass, field
from fractions import Fraction

# The General MIDI program range (0-based).
_GM_PROGRAMS: range = range(128)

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
    # timbre-agnostic), REQUIRED in every instrument file and read from it (a recorder
    # is 74, so the SAT consort does not play back as a harpsichord, TV-3). No default:
    # a missing program is refused, never silently the harpsichord's (nvoice_parts.md S9.3).
    gm_program: int = field(kw_only=True)
    # The instrument FILE this voice's actuator was read from, `data/instruments/<stem>.yaml`:
    # the instrument, where `name` is the voice's actuator ("harpsichord_rh") and `body`
    # the performer. Engraved as the instrument line of a one-player score.
    stem: str = field(kw_only=True)
    # The PERFORMER (L004; #0074, voice_instrument_model.md S3): the formation's body id
    # (`PartSpec.body`, "keyboard", "player_1"). Two voices with the same body are ONE
    # player -- a keyboard's two hands -- so they share one playable compass and keep
    # their order; distinct bodies are separate players, even on identical instruments.
    # Required: the body is stated once, in the formation (nvoice_parts.md S2.1).
    body: str = field(kw_only=True)
    # The key `voice_planning_band()` groups by (#0400). Empty = the `body`, so a
    # keyboard's `band: body` hands share the body's UNION planning band -- the historic
    # keyboard frame, where a hand wanders. A `band: own` part on a body of two or more
    # parts (a hand held for the whole piece: flute + harpsichord right hand + left hand)
    # sets `<body>/<actuator>` here instead, so it PLANS in that hand's own tessitura
    # while its COMPASS stays the body union (nvoice_parts.md S2.3). Body-scoped, never
    # the bare actuator: every wind actuator is `breath`, every string one `bow`.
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
    # hand-reach seam (playability_body_reach.body_can_hold); 1 by default.
    max_simultaneous: int = 1
    # The PHYSICAL breath constraint of the carrying actuator: a wind player's
    # lungs cap how long a line can sound without a rest. `requires_rest` is
    # True for a breath-driven body (recorders, flute, oboe, the natural brass);
    # False for the keyboards, the bowed strings, and the bellows-fed organ.
    # `breath_unit` is the longest continuous (gapless) span the body may sound
    # before a breath, in whole-note units; None when `requires_rest` is False.
    # Sourced from the instrument YAML actuator (driver_capability._capability_fields),
    # so the physical fact lives with the instrument, never the genre.
    requires_rest: bool = False
    breath_unit: Fraction | None = None
    appoggiatura_min_attack_ms: int | None = None
    turn_min_attack_ms: int | None = None
    # The concert MIDI of the OPEN strings of a bowed/plucked string body, off the same YAML
    # actuator (`reach.strings`, the map `StringGeometry` stops against); empty for every body
    # that has none. The physical fact lives with the instrument, never the genre -- exactly as
    # `requires_rest` above does -- and it is the one thing that tells a bariolage from a dead
    # repeat (#0491): a pitch sounds three times running only on an open string.
    open_strings: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        assert self.body and self.stem, (
            f"{self.name}: an Instrument needs its body (the formation's performer) and the stem of the "
            f"instrument file it was read from, got body={self.body!r} stem={self.stem!r}")
        assert self.gm_program in _GM_PROGRAMS, (
            f"{self.name}: gm_program {self.gm_program} is not a General MIDI program (0-127)")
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
    appoggiatura_min_attack_ms: int | None = None
    turn_min_attack_ms: int | None = None

    def allows(self, pitch: int) -> bool:
        """Is `pitch` playable on this voice -- in compass AND (natural brass)
        on the harmonic series? The per-note membership the generators filter
        candidate pitches through BEFORE selection (D010 prevent). For a
        chromatic voice this is exactly the compass test."""
        lo, hi = self.compass
        if not (lo <= pitch <= hi):
            return False
        return self.playable_pitches is None or pitch in self.playable_pitches
