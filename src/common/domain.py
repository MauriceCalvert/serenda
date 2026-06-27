# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

from dataclasses import dataclass, field
from fractions import Fraction

from common.constants import (
    DEFAULT_TEMPO_BPM,
    FIGURATION_LEAD_ROLES,
    FUNCTIONS,
    HUMANISATION_DEFAULT_INTENSITY,
    LEAD_FUNCTION,
    LEAD_STRATEGY_DEFAULT,
    MIDI_PROGRAM_HARPSICHORD,
    SIMULTANEITY_DEFAULT,
)


TREATMENT_VOCABULARY: frozenset[str] = frozenset({
    "statement",
    "imitation",
    "stretto",
    "inversion",
    "augmentation",
    "diminution",
    "fragmentation",
    "dialogue_invert",
})


@dataclass(frozen=True)
class SubjectZones:
    kopfmotiv_end:    int        # exclusive: degrees[0:kopfmotiv_end] is the Kopfmotiv
    fortspinnung_end: int        # exclusive: degrees[kopfmotiv_end:fortspinnung_end] is Fortspinnung
    kadenz_end:       int        # exclusive: degrees[fortspinnung_end:kadenz_end] is Kadenz
    codetta_end:      int | None # exclusive: degrees[kadenz_end:codetta_end] is Codetta; None if absent


@dataclass(frozen=True)
class ContinuationCandidate:
    """A fully assembled subject candidate (km + fort + kad) flowing through Phase 3."""
    km_degrees: tuple[int, ...]
    km_durations: tuple[Fraction, ...]
    km_stretto_offset: Fraction
    fort_degrees: list[int]
    kad_degrees: list[int]
    fort_rhythm: list[Fraction]
    kad_rhythm: list[Fraction]
    km_score: float
    pitch_levels: list[int]       # concatenated km + fort + kad pitch levels
    gesture: str | None = None    # Phase S S1: source head gesture, if any


@dataclass(frozen=True)
class IntervalVocabulary:
    step_bias:                        float  # fraction of moves that are stepwise; [0, 1]
    max_leap_semitones:               int    # soft ceiling from affect; InstrumentProfile.max_leap is hard
    ascending_bias:                   float  # fraction of moves that ascend; [0, 1]
    chromaticism:                     str    # "none" | "chromatic_passing" | "augmented_sixth"
    min_characteristic_leap_semitones: int    # kopfmotiv must contain >= 1 interval this wide


@dataclass(frozen=True)
class InstrumentProfile:
    name:          str
    max_leap:      int              # semitones; hard ceiling on melodic leap
    requires_rest: bool
    breath_unit:   Fraction | None  # None when requires_rest is False


@dataclass(frozen=True)
class Note:
    pitch:    int       # concert-pitch MIDI
    onset:    Fraction  # beats from piece start; bar 1 beat 1 = Fraction(0)
    duration: Fraction  # in beats; must be > 0
    voice:    int       # 0-based
    degree:   int       # 1-based diatonic degree in the local key


@dataclass(frozen=True)
class Instrument:
    name:          str
    sounding_low:  int   # concert-pitch MIDI
    sounding_high: int   # concert-pitch MIDI
    written_low:   int   # for transposing instruments; equals sounding for non-transposing
    written_high:  int
    transposition: int   # semitones: written = sounding + transposition; 0 for non-transposing
    monophonic:    bool
    # #0018 (OD-4) / v1_5 OD-C: the idiomatic planning band — period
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
    # Physical-instrument identity (#0074, voice_instrument_model.md §3):
    # two bindings with the same body are the SAME physical instrument — a
    # keyboard's two hands ride one harpsichord, so they share one body and
    # one playable compass; a consort's voices each have their own body.
    # Empty falls back to `name` in voice_compass(), so a bare Instrument
    # still groups sanely by its own name (one voice, one body).
    body: str = ""
    # The capability port's pitch-set lock (#0111, Phase-2 seam): the concert
    # MIDI of a valveless natural brass's 1st partial. None for every chromatic
    # body (the recorders, flute, the keyboard) — the data already lives in the
    # YAML actuator + `ActuatorReach.harmonics`, this is the field that lets it
    # flow through the object the planners read. Unused in Phase 1
    # (`playable_pitches()` returns None whenever this is None); Phase 2 fills
    # `VoiceCapability.playable_pitches` from it so a trumpet is a set-constructor
    # drop-in, not a generator-interface change.
    harmonics_fundamental: int | None = None
    # The PHYSICAL leap ceiling of the carrying actuator (semitones), distinct
    # from the stylistic `InstrumentProfile.max_leap` (forces/playability.py
    # job 3). Carried for the capability port's seam; None = the actuator file
    # declared none. Unconsumed in Phase 1 (the range dimension).
    physical_max_leap: int | None = None
    # Notes the carrying actuator can sound at once (1 for a monophonic line,
    # the keyboard hand's polyphony otherwise). The capability port's
    # simultaneity seam (chordal texture, Phase 3); 1 by default.
    max_simultaneous: int = 1

    def __post_init__(self) -> None:
        assert self.tessitura_high is None or (
            self.sounding_low < self.tessitura_high <= self.sounding_high
        ), (
            f"{self.name}: tessitura_high {self.tessitura_high} must lie "
            f"inside the sounding range "
            f"({self.sounding_low}, {self.sounding_high}]"
        )
        assert self.tessitura_low is None or (
            self.sounding_low <= self.tessitura_low < self.planning_high()
        ), (
            f"{self.name}: tessitura_low {self.tessitura_low} must lie "
            f"inside [{self.sounding_low}, planning_high "
            f"{self.planning_high()})"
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

    def playable_pitches(self) -> frozenset[int] | None:
        """The hard pitch SET this instrument can sound across its compass
        (#0111): None for every chromatic body (= every pitch in
        [sounding_low, sounding_high]); the harmonic series of
        `harmonics_fundamental` for a valveless natural brass. A range is the
        contiguous degenerate case of an allowed set; the series is the general
        case. The natural-brass branch reaches the one pure series-builder
        (A007) via a lazy import so the common chromatic path never touches the
        forces layer."""
        if self.harmonics_fundamental is None:
            return None
        from forces.playability import natural_harmonics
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

    `playable_pitches is None` means "every pitch in `compass`" — every
    chromatic body and the keyboard. `compass` is the HARD sounding gate (the
    range fault's authority, #0074); `planning_band` is the SOFT register frame
    octaves are budgeted against (#0079). `max_leap` / `max_simultaneous` are
    the Phase-2/3 seam (physical leap, chordal simultaneity), carried now so
    later genres are set-constructor drop-ins, not interface surgery."""
    compass:          tuple[int, int]        # hard sounding range (lo, hi), inclusive
    planning_band:    tuple[int, int]        # soft register-planning band (lo, hi)
    playable_pitches: frozenset[int] | None  # None = every pitch in compass (chromatic)
    max_leap:         int | None             # physical leap ceiling (semitones); None = none declared
    max_simultaneous: int                    # notes the carrying actuator holds at once

    def allows(self, pitch: int) -> bool:
        """Is `pitch` playable on this voice — in compass AND (natural brass)
        on the harmonic series? The per-note membership the generators filter
        candidate pitches through BEFORE selection (D010 prevent). For a
        chromatic voice this is exactly the compass test."""
        lo, hi = self.compass
        if not (lo <= pitch <= hi):
            return False
        return self.playable_pitches is None or pitch in self.playable_pitches


@dataclass(frozen=True)
class Scoring:
    assignments: dict[int, Instrument]  # voice_index -> Instrument
    preferences: dict[int, str]         # voice_index -> "high" | "mid" | "low"

    def voice_bodies(self) -> dict[int, str]:
        """Per-voice physical-body id (voice_instrument_model.md §3): the key
        that decides whether two voices ride the SAME physical instrument.
        Two voices share a body iff this returns the same id — a keyboard's
        two hands (one body) versus a consort's distinct instruments (one body
        each). The `body or name` fallback is the single convention for body
        identity (A007); `voice_compass()`, `voice_planning_band()`, and the
        crossing check (#0103) all derive their topology from it here and
        nowhere else."""
        return {
            voice: (inst.body or inst.name)
            for voice, inst in self.assignments.items()
        }

    def _voices_by_body(self) -> dict[str, list[int]]:
        """Voices grouped by physical body, in assignment order. The grouping
        `voice_compass()` and `voice_planning_band()` share (A007); both union
        a range across each body's voices."""
        by_body: dict[str, list[int]] = {}
        for voice, body in self.voice_bodies().items():
            by_body.setdefault(body, []).append(voice)
        return by_body

    def voice_compass(self) -> dict[int, tuple[int, int]]:
        """Per-voice hard playable compass (#0074, voice_instrument_model.md
        §5): each voice clamps to the full sounding range of the *physical
        instrument* it rides, grouped by `Instrument.body`.

        Voices sharing one body (a keyboard's two hands) share that body's
        UNION compass — a hand straying into the other's register is
        performance practice (S001), not a fault, so the union is the
        correct degenerate case there. Voices on distinct bodies (a
        consort) each clamp to their own instrument. The old driver
        collapsed EVERY voice to one piece-wide union, which is the
        consort-collapse hole this method closes: on a recorder consort
        the global union widens to [lowest_low, highest_high] and a
        soprano voice handed a bass pitch passed the gate.

        A keyboard (single body) returns the same union for both voices as
        the old code did, so the 2-voice corpus is byte-identical."""
        compass: dict[int, tuple[int, int]] = {}
        for voices in self._voices_by_body().values():
            lo: int = min(self.assignments[v].sounding_low for v in voices)
            hi: int = max(self.assignments[v].sounding_high for v in voices)
            for v in voices:
                compass[v] = (lo, hi)
        return compass

    def voice_planning_band(self) -> dict[int, tuple[int, int]]:
        """Per-voice register-planning band (#0079): the tessitura band
        (planning_low / planning_high) of the *physical body* a voice rides,
        grouped by `Instrument.body` exactly as `voice_compass()` groups the
        hard compass.

        This is the soft register frame generators budget octaves against —
        the planning analogue of `voice_compass()`'s hard gate. Voices sharing
        one body (a keyboard's two hands) share that body's UNION planning
        band, so a keyboard genre keeps the historic piece-wide planning
        frame and stays byte-identical. Voices on distinct bodies (a consort)
        each get their own instrument's planning band, so an octave chosen
        against this band lands a consort voice inside its own instrument
        rather than the consort-wide union (the consort-floor leak, A006).

        Single source of truth for the per-voice planning frame (A007/L017):
        the exordium exposition, the entry planner, and the episode planner
        all reach the instrument through this one method instead of each
        re-deriving a union across `assignments`."""
        band: dict[int, tuple[int, int]] = {}
        for voices in self._voices_by_body().values():
            lo: int = min(self.assignments[v].planning_low() for v in voices)
            hi: int = max(self.assignments[v].planning_high() for v in voices)
            for v in voices:
                band[v] = (lo, hi)
        return band

    def voice_capabilities(self) -> dict[int, "VoiceCapability"]:
        """Per-voice `VoiceCapability` — the capability port the generators
        choose within (#0111). compass / planning_band reuse the body-grouped
        methods above (A007: one source of register topology); playable_pitches
        is the instrument's harmonic-series lock (None for every chromatic body
        and the keyboard, Phase 1); max_leap / max_simultaneous carry the
        Phase-2/3 seam from the same instrument object the planners read (A006).
        Pure and deterministic (A005), built once at scoring time."""
        compass: dict[int, tuple[int, int]] = self.voice_compass()
        band: dict[int, tuple[int, int]] = self.voice_planning_band()
        caps: dict[int, VoiceCapability] = {}
        for voice, inst in self.assignments.items():
            caps[voice] = VoiceCapability(
                compass=compass[voice],
                planning_band=band[voice],
                playable_pitches=inst.playable_pitches(),
                max_leap=inst.physical_max_leap,
                max_simultaneous=inst.max_simultaneous,
            )
        return caps

    def voice_capability(self, voice: int) -> "VoiceCapability":
        """The capability of one voice (the per-voice accessor the generators
        reach for)."""
        assert voice in self.assignments, (
            f"voice {voice} not scored; assignments has {sorted(self.assignments)}"
        )
        return self.voice_capabilities()[voice]


@dataclass(frozen=True)
class SubjectPair:
    subject_degrees:         list[int]                    # 1-based diatonic degrees
    subject_durations:       list[Fraction]               # one per note, in beats
    cs_degrees:              list[int]                    # 1-based diatonic degrees
    cs_durations:            list[Fraction]               # one per note, in beats
    bar_length:              Fraction                     # e.g. Fraction(1) for 4/4
    inversion_interval:      int                          # 7, 9, or 11 diatonic steps
    skeleton:                list[tuple[Fraction, int]]   # (beat_offset, vertical_interval)
                                                          # vertical = steps from CS up to subject
                                                          # orientation 1 (subject above CS)
    harmonic_annotation:     list[str]                    # Roman numeral per bar, e.g. ["I","V"]
    tonal_answer_mutations:  list[tuple[int, int]]        # (note_index, delta_diatonic)
    answer_type:             str                          # "tonal" | "real"
    stretto_offsets:         list[tuple[Fraction, float]] # (beat_offset, quality 0-1)
                                                          # viable stretto offsets; empty = not viable
    cs2_degrees:             list[int] | None             # 1-based degrees for second CS; None if absent
    cs2_durations:           list[Fraction] | None        # one per note, in beats
    cs2_inversion_interval:  int | None                   # 7, 9, or 11; None if cs2 absent
    cs2_skeleton:            list[tuple[Fraction, int]] | None  # same format as skeleton; None if cs2 absent


@dataclass(frozen=True)
class EntrySpec:
    bar:        int                          # 1-based
    local_key:  str                          # key string, e.g. "C", "Am"
    lead_voice: int                          # 0-based voice index carrying the subject
    treatment:  str                          # see TREATMENT_VOCABULARY
    register:   dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    delay:      Fraction | None              # stretto/imitation offset in beats; None for all other treatments
    entry_bars: int                          # bars occupied: ceil(sum(pair.subject_durations) / pair.bar_length)
    octaves:    dict[int, list[int]]         # voice_index -> [octave per note in that voice's rendered sequence]


@dataclass(frozen=True)
class LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4,
    voice_instrument_model.md §2): which voice is melodically primary at
    each *rotating* entry (the development/peroration entries — the
    exposition states each voice once in `entry_voice_order` and is not
    rotated). `order` is the cycle of lead voices; `lead_for` indexes it by
    the rotating-entry index (D009: phrase_index-driven). Drawn once in the
    planner from the seed (A005) and replayed in the executor, so the
    schedule is deterministic per piece.

    The entry-grid lead view. The contrapuntal-function layer
    (`FunctionSchedule`, contrapuntal_function_model.md §3.2) generalises and
    subsumes this: a phrase's lead voice is the voice whose function is
    'lead'. The two are differently indexed — this by rotating-ENTRY index,
    FunctionSchedule by PHRASE index — so they are bridged, not merged:
    `FunctionSchedule.lead_order()` is the phrase-grid projection of the same
    lead concept, and the default schedule reproduces this `order` (a
    consistency test holds them in step). The executor still reads the lead
    here in F1; the function layer is inert until the consort path consumes
    it (F2)."""
    strategy: str
    order:    tuple[int, ...]   # the lead-voice cycle; never empty

    def __post_init__(self) -> None:
        assert self.order, "LeadSchedule.order must be non-empty"

    def lead_for(self, index: int) -> int:
        """The lead voice for the index-th rotating entry."""
        return self.order[index % len(self.order)]


@dataclass(frozen=True)
class FunctionSchedule:
    """voice × phrase → contrapuntal function (the Texture function/role layer,
    contrapuntal_function_model.md §3.2). Drawn once in the planner from the
    seed (A005), replayed deterministically in the executor. Generalises (and
    subsumes the lead concept of) `LeadSchedule`: the lead voice in a phrase is
    the voice whose function is 'lead'. Distinct from OD-2's instrument-binding
    schedule (timbre).

    `table[phrase_index][voice]` is the function name that voice holds in that
    phrase. The UNIVERSAL well-formedness invariants are asserted here:
    non-empty, rectangular (every phrase has the same voice count), every entry
    a known function (FUNCTIONS), and exactly one 'lead' per phrase (no
    headless or two-headed texture). One function per (voice, phrase) and every
    voice present are structural — the row IS the per-voice assignment.

    The CONTEXTUAL constraints — a harmonic foundation present every phrase,
    and no global re-deal between adjacent phrases (§3.2) — are
    consort/continuo-scoped and live in the planner's
    `validate_function_schedule`, NOT here: the 2-voice keyboard default
    (lead + follower) has no continuo floor, so a foundation assert would
    wrongly reject it."""
    table: tuple[tuple[str, ...], ...]   # table[phrase_index][voice] -> function

    def __post_init__(self) -> None:
        assert self.table, "FunctionSchedule.table must have at least one phrase"
        width: int = len(self.table[0])
        assert width > 0, (
            "FunctionSchedule: a phrase must assign at least one voice"
        )
        for p, row in enumerate(self.table):
            assert len(row) == width, (
                f"FunctionSchedule: phrase {p} assigns {len(row)} voices, "
                f"expected {width} — the table must be rectangular"
            )
            unknown: set[str] = set(row) - FUNCTIONS
            assert not unknown, (
                f"FunctionSchedule: phrase {p} has unknown functions "
                f"{sorted(unknown)}; the vocabulary is {sorted(FUNCTIONS)} (FD-5)"
            )
            leads: int = row.count(LEAD_FUNCTION)
            assert leads == 1, (
                f"FunctionSchedule: phrase {p} has {leads} '{LEAD_FUNCTION}' "
                f"voices, expected exactly one (no headless/two-headed texture)"
            )

    @property
    def phrase_count(self) -> int:
        return len(self.table)

    @property
    def voice_count(self) -> int:
        return len(self.table[0])

    def function_for(self, *, voice: int, phrase_index: int) -> str:
        """The function `voice` holds in the given phrase."""
        assert 0 <= phrase_index < self.phrase_count, (
            f"phrase_index {phrase_index} out of [0, {self.phrase_count})"
        )
        row: tuple[str, ...] = self.table[phrase_index]
        assert 0 <= voice < len(row), (
            f"voice {voice} out of [0, {len(row)}) in phrase {phrase_index}"
        )
        return row[voice]

    def lead_for(self, *, phrase_index: int) -> int:
        """The voice whose function is 'lead' in this phrase (exactly one,
        guaranteed by the invariant). The phrase-grid analogue of
        `LeadSchedule.lead_for` (which is entry-grid indexed)."""
        assert 0 <= phrase_index < self.phrase_count, (
            f"phrase_index {phrase_index} out of [0, {self.phrase_count})"
        )
        return self.table[phrase_index].index(LEAD_FUNCTION)

    def lead_order(self) -> tuple[int, ...]:
        """The lead voice per phrase, in order — the lead projection of the
        table, and the bridge to `LeadSchedule` (the entry-grid lead view).
        The default schedule's `lead_order` reproduces the `LeadSchedule`
        order, so the function layer subsumes it without the executor changing
        what it reads in F1 (inert)."""
        return tuple(
            self.lead_for(phrase_index=p) for p in range(self.phrase_count)
        )


@dataclass(frozen=True)
class PairedSkeleton:
    """Two-voice structural skeleton for episode sequencing."""
    upper_degrees:       tuple[int, ...]
    upper_durations:     tuple[Fraction, ...]
    upper_pitch_levels:  tuple[int, ...]
    lower_degrees:       tuple[int, ...]
    lower_durations:     tuple[Fraction, ...]
    lower_pitch_levels:  tuple[int, ...]
    total_duration:      Fraction               # time span of one full statement
    source:              str                    # "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"
    lower_onset_offset:  Fraction               # temporal displacement of lower voice from upper;
                                                # chosen at extraction for maximal rhythmic independence


@dataclass(frozen=True)
class EpisodeSpec:
    start_bar:              int
    bars:                   int
    from_key:               str
    to_key:                 str
    lead_voice:             int
    skeleton:               PairedSkeleton
    transposition_interval: int                          # signed diatonic steps per repetition
    repetition_count:       int
    fragmentation_schedule: tuple[int, ...]              # per repetition: skeleton notes to use
    transform_schedule:     tuple[str, ...]              # per repetition: leader transform name
    follower_transform_schedule: tuple[str, ...]         # per repetition: follower transform name
    register:               dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    opening_octave:         dict[int, int]               # voice_index -> opening octave (planner decides)
    pl_offset:              int = 0                       # diatonic shift applied to all PLs (register drift)
    exchange_at:            int | None = None             # rep index where voices swap material; None = no exchange
    target_pitch_level:     tuple[int, int] | None = None  # (upper_pl, lower_pl) endpoint for free passage


@dataclass(frozen=True)
class GaitVariant:
    """The per-piece melodic-surface choices for the periodic gait (the
    minuet's tune), drawn in the planner (A005: RNG in the planner) so a
    piece's tune varies by seed yet renders deterministically. The renderer
    maps each choice onto whatever legal candidates the metre/key admit
    (the ranks index modulo the candidate count), so EVERY variant yields a
    valid tune by construction — there is no illegal draw. One variant per
    piece: a minuet has a single recurring motif, so the choice is shared
    across the body's spans, not redrawn per span."""
    motif_rank:      int       # rank into the ranked statement-motif candidates (primary cell)
    secondary_rank:  int       # rank of the contrasting secondary statement cell
    rhythm_plan_rank: int      # which per-phrase arrangement of primary/secondary
    cadence_rank:    int       # rank into the ranked cadence-cell candidates
    peak_fraction:   Fraction  # where the phrase arch peaks (fraction of the phrase)
    peak_steps:      int       # diatonic steps the arch climbs to its peak


@dataclass(frozen=True)
class FigurationSpec:
    """One figuration span of a prelude (composition_model: figuration).

    The non-imitative sibling of EpisodeSpec: it carries section
    *placement* only (start_bar, bars, the local key it sounds in, and
    the upper figuring voice), never a subject-derived skeleton. Its
    content is generated by figuration_renderer directly from the
    progression-driven harmonic grid (figure over bass), not by
    sequencing a PairedSkeleton. See docs/Tier3_Design/prelude_probe.md
    §4.3-4.5."""
    start_bar:    int                # 1-based
    bars:         int                # bars covered
    from_key:     str                # local key the span sounds in (constant across the span)
    lead_voice:   int                # the figuring (upper) voice; the other supports the bass
    progression:  tuple[int, ...]    # one root degree per bar (the model-supplied
                                     # through-composed harmony; len == bars)
    gait_variant: "GaitVariant | None" = None  # periodic model only: the per-piece
                                     # melodic variety draw (None for the prelude,
                                     # which renders a figure, not a gait)
    # Which REGISTER carries the running figure this span (finding #0072, the
    # BWV 856 trade). "soprano" (the default) runs the fast figure in the HIGH
    # register over a slow melodic walking line below; "bass" runs the figure
    # in the LOW register under a slow melodic line above. The figure voice is
    # always the louder-attacking line and the slow line its melodic complement;
    # which voice INDEX each maps to is owned by the renderer, which keeps voice
    # 0 above voice 1 (L004). Defaults to "soprano" so a non-trading prelude is
    # byte-identical. Validated against FIGURATION_LEAD_ROLES at construction.
    lead_role:    str = "soprano"

    def __post_init__(self) -> None:
        assert self.lead_role in FIGURATION_LEAD_ROLES, (
            f"FigurationSpec.lead_role must be one of "
            f"{sorted(FIGURATION_LEAD_ROLES)}, got {self.lead_role!r}; fix the "
            f"figuration model's span builder, not the spec"
        )


@dataclass(frozen=True)
class CadenceSpec:
    bar:          int        # resolution bar, 1-based
    cadence_type: str        # "PAC" | "HC" | "IAC" | "DC" | "PHRYGIAN"
    local_key:    str
    suspension:   str | None # "4-3" | "7-6" | "9-8" | None
    bars:         int        # bars consumed: 2 for PAC/IAC/DC, 1 or 2 for HC/PHRYGIAN
    octaves:      dict[int, list[int]]  # voice_index -> [octave per note in this voice's template sequence]
    template:     str | None = None     # template name; None = type default (CADENCE_TEMPLATE_FOR_TYPE)
    # Canonical cadence policy provenance (finding #0071). Defaulted so isolated
    # renderer fixtures/tools can build a spec without the policy layer.
    slot:         str | None = None             # structural slot it fills (cadence_policy)
    strength:     int | None = None             # target strength 1-5
    tells:        tuple[str, ...] = ()           # period ornaments it carries


@dataclass(frozen=True)
class DramaturgicArc:
    climax_bar:          int
    tension_curve:       list[float]  # one per bar, 0.0-1.0; index 0 = bar 1
    register_apex_upper: int          # MIDI pitch apex for highest voice
    register_apex_lower: int          # MIDI pitch apex for lowest voice


@dataclass(frozen=True)
class HarmonicSlot:
    """One cell of the HarmonicGrid (v1_2_plan Phase H item 1).

    Chord content is chromatic pitch classes, not degrees, so consumers
    in any degree frame (episode from_key, cadence local_key) read the
    same harmony. raised_natural_pcs lists NATURAL scale pcs of
    local_key that sound one semitone higher in this slot (the OD-1/B2
    chromatic warrant: leading tones under dominant function, including
    tonicised degrees of secondary dominants)."""
    start:              Fraction        # absolute onset, whole-note units
    end:                Fraction        # exclusive
    local_key:          str             # journey key active in the slot
    function:           str             # "T" | "PD" | "D"
    numeral:            str             # Roman numeral in local_key; "V/V" = secondary dominant
    root_pc:            int             # chromatic pitch class of the chord root
    chord_pcs:          frozenset[int]  # chromatic pitch classes of the slot chord
    raised_natural_pcs: frozenset[int]  # natural pcs sounding raised (+1 semitone)
    is_dominant_prep:   bool            # pre-cadential dominant prolongation


@dataclass(frozen=True)
class HarmonicGrid:
    """Contiguous functional-harmony slots covering the whole piece."""
    slots: tuple[HarmonicSlot, ...]     # ascending, contiguous, cover [0, piece_end)


@dataclass(frozen=True)
class FormalPlan:
    genre:              str
    voice_count:        int
    total_bars:         int
    bar_length:         Fraction
    entries:            list[EntrySpec]
    episodes:           list[EpisodeSpec]
    cadences:           list[CadenceSpec]
    arc:                DramaturgicArc
    harmonic_grid:      HarmonicGrid
    coverage_validated: bool  # True iff _validate_coverage has been run and passed
    # Figuration (prelude) sections. Empty for the imitative model; the
    # figuration model carries its body here and leaves entries/episodes
    # empty (docs/Tier3_Design/prelude_probe.md §4). Kept as a distinct
    # typed section list rather than overloading `episodes` because a
    # figuration span has no skeleton/transposition machinery — the
    # branch-in-place precursor to the genre_pluralism R1 typed-sections
    # generalisation.
    figurations:        list[FigurationSpec] = field(default_factory=list)
    # The contrapuntal-function schedule (voice x phrase -> function, the Texture
    # function/role layer, contrapuntal_function_model.md section 3.2). Drawn in
    # the planner from the seed (A005), replayed in the executor. Defaulted None
    # for plans built before the function layer; the driver populates it (a
    # consort draws plan_function_schedule, a keyboard the inert default).
    function_schedule:  FunctionSchedule | None = None


@dataclass(frozen=True)
class GeneratedSubjectPair:
    subject_degrees:   list[int]              # 1-based diatonic degrees
    subject_durations: list[Fraction]         # one per note, whole-note units
    answer_degrees:    list[int]              # 1-based; tonal or real
    answer_durations:  list[Fraction]         # same rhythm as subject (tonal) or modified (real)
    answer_type:       str                    # "tonal" | "real" | "octave"
    cs1_degrees:       list[int]              # 1-based; generated against subject by generate_cs1
    cs1_durations:     list[Fraction]         # interlocks with subject rhythm; same total duration
    cs2_degrees:       list[int] | None       # 1-based; None for 2-voice
    cs2_durations:     list[Fraction] | None  # same total duration as subject; None for 2-voice
    subject_pitch_levels: list[int]           # cumulative diatonic offsets; pl[0] = 0
    cs1_pitch_levels:  list[int]              # cumulative diatonic offsets; pl[0] = 0
    cs2_pitch_levels:  list[int] | None       # None for 2-voice
    zones:             SubjectZones
    home_key:          str                    # key string, e.g. "C", "Am"
    metre:             tuple[int, int]        # (numerator, denominator)
    cs1_transform:     str = ""               # name of transformation used for CS1
    stretto_offset:    Fraction | None = None  # kopfmotiv stretto offset; None if no stretto
    cs2_transform:     str | None = None      # name of transformation used for CS2; None if absent
    cell_catalogue:    object | None = None   # CellCatalogue; None only during construction
    cell_tables: object | None = None           # CellTables
    gesture: str | None = None  # Phase S S1: head gesture that seeded the kopfmotiv; None = v8 enumeration


@dataclass(frozen=True)
class ExordiumEventSpec:
    voice:    int     # 0-based voice index
    material: str     # from VALID_MATERIALS
    onset:    str     # symbolic onset string


@dataclass(frozen=True)
class ExordiumRecipe:
    name:        str
    voice_count: tuple[int, int]          # (min, max) supported
    events:      tuple[ExordiumEventSpec, ...]


@dataclass(frozen=True)
class ExordiumEvent:
    voice:        int              # 0-based voice index
    material:     str              # from VALID_MATERIALS
    onset:        Fraction         # resolved whole-note offset
    degrees:      list[int]        # 1-based diatonic degrees
    durations:    list[Fraction]   # whole-note units
    pitch_levels: list[int]        # cumulative diatonic offsets


@dataclass(frozen=True)
class ResolvedBrief:
    genre:                  str
    affect:                 str
    mode:                   str              # "major" | "minor"
    home_key:               str
    subject_key_path:       list[str]        # concrete key strings
    answer_key_path:        list[str] | None # None unless subject_modulates
    archetype:              str
    metre:                  tuple[int, int]
    voice_count:            int
    subject_length_bars:    int              # fixed subject length in bars
    inversion_distances:    list[int]
    stretto:                str              # "none" | "optional" | "expected" | "required"
    opening_degree:         int              # 1 or 5
    harmonic_rhythm:        str              # "bar" | "half_bar" | "beat"
    scope:                  str              # "short" | "medium" | "extended"
    opening_octave:         int
    codetta:                str              # "none" | "optional" | "required"
    subject_modulates:      bool
    answer_interval:        int              # 5 (5th) or 8 (octave)
    exordium:               str              # recipe name, e.g. "standard_exposition"
    instrument_profile:     InstrumentProfile
    seed:                   int
    sequenceability_weight: float            # from affect; in [0.0, 1.0]
    rhythmic_archetype:     str              # from affect
    notes_per_bar:          tuple[int, int]  # from affect: (min, max) target notes per bar
    contour:                str              # from affect: "arch" | "ascending" | "descending" | "mixed"
    interval_vocabulary:    IntervalVocabulary
    # Humanisation expressive intensity in [0, 1], owned by the genre
    # (performance is otherwise out of scope; humanisation is the
    # exception). The single knob the operator twiddles per genre; it
    # scales the whole performance layer at render time.
    humanisation_intensity: float = HUMANISATION_DEFAULT_INTENSITY
    # Playback tempo (quarter-note BPM), owned by the genre like the
    # humanisation knob: a dance carries its characteristic speed. The CLI
    # may override it; absent both, DEFAULT_TEMPO_BPM applies. Derived in the
    # planner from tempo_term x metre x notes_per_bar (finding #0065) when the
    # genre/CLI declare no explicit tempo.
    tempo_bpm:              int = DEFAULT_TEMPO_BPM
    # Tempo *character* sourced from the affect tables (finding #0065): an
    # Italian tempo term (e.g. "Allegro", "Grave") or None. The engraved score
    # prints the term (never a bare number); None means "leave the score
    # unmarked" -- the honest default for an urtext Bach invention, where a
    # fabricated marking would be less authentic than nothing. The bpm above
    # is derived FROM this term (intent flows down, D002/D005), not bucketed
    # from the number.
    tempo_term:             str | None = None
    anacrusis:              Fraction = Fraction(0)  # entrance breath: subject/answer first notes delayed+shortened by this
    # The composition_model (Form axis): the spine-grammar selector
    # (docs/Tier3_Design/genre_pluralism.md). "imitative" is today's
    # subject/answer machine; "figuration" is the prelude (all-figuration,
    # no subject). Many genres share one model. Defaults to "imitative" so
    # every existing genre and construction site is unaffected.
    composition_model:      str = "imitative"
    # The figure family for the figuration model (Probe 2, the #0070 idiom
    # lock): "arpeggio" (broken chord) or "chromatic" (chromatic neighbours).
    # Deterministic per piece (A005). Inert for the imitative model.
    figure_family:          str = "arpeggio"
    # Figure-trading opt-in (finding #0072, figuration model only): when True the
    # running figure alternates between the soprano and bass registers across
    # spans (the BWV 856 trade — the lead voice runs the fast figure while the
    # other sings a slow melodic walking line, roles trading between sections).
    # Defaults off so a composed prelude is byte-identical; an opt-in auditioned
    # by ear. Inert for every non-figuration model.
    figure_trading:         bool = False
    # The Forces axis (docs/Tier3_Design/three_voice_texture.md, TV-3): one
    # monophonic instrument file name per voice, e.g.
    # ("recorder_soprano", "recorder_alto", "recorder_tenor"). When set, the
    # driver scores each voice on its own instrument (a consort) instead of
    # the default harpsichord RH/LH pair. None = the keyboard default; len
    # equals voice_count when present.
    forces:                 tuple[str, ...] | None = None
    # The ensemble (render_mix spec section 2): a named data/ensembles/<name>.yaml
    # that binds an instrument to each voice AND carries the render mix (profile /
    # mix / pan / send / balance). It SUPERSEDES forces (operator ruling
    # 2026-06-26): the binding drives the same Scoring forces does, while the mix
    # half drives the post-engraving render. None = no ensemble (forces or the
    # keyboard default). Mutually exclusive with forces.
    ensemble:               str | None = None
    # The Texture axis simultaneity (voice_instrument_model.md §2): how the
    # voices align in time — "independent" (free counterpoint, today),
    # "chordal" (attack together as intervals over a bass), or "mixed".
    # Read by the grid solve; defaults to independent so every existing
    # genre is unchanged (Phase 3).
    simultaneity:           str = SIMULTANEITY_DEFAULT
    # The Form-axis lead-rotation strategy (Phase 4): how the lead hands off
    # across the development/peroration entries. "round_robin" is the
    # historical fixed alternation; "woven" is seed-varied. Drawn in the
    # planner (A005); defaults to round_robin so every existing genre is
    # byte-identical.
    lead_strategy:          str = LEAD_STRATEGY_DEFAULT
    # True only when the brief EXPLICITLY pinned `archetype` (the lab Family
    # control / an operator brief), False when `archetype` was seed-drawn from
    # the model's `archetype_bias` (#0101). The kopfmotiv archetype steer fires
    # ONLY on a pin (A005): corpus pieces never pin, so the engraved corpus is
    # byte-identical and no golden regen is needed; only pinned lab outputs
    # change, and those are ear-gated. Defaults False so every existing brief
    # and construction site is unaffected.
    archetype_pinned:       bool = False


@dataclass(frozen=True)
class SubjectScore:
    stretto_viability:          float  # [0, 1]; 1 = passes all stretto checks
    inversion_consonance:       float  # [0, 1]; fraction of strong beats consonant at all distances
    tonal_answer_compat:        float  # [0, 1]; 1 = stretto also passes against tonal answer
    cell_independence:          float  # [0, 1]; 0 = cells identical, 1 = fully independent
    melodic_quality:            float  # [0, 1]; heuristic: no augmented leaps, step recovery etc.
    cell_sequenceability:       float  # [0, 1]; weighted by sequenceability_weight from affect
    overall:                    float  # weighted sum using per-genre priority table
    genre_type:                 str    # "fugue" | "invention"
    cs_rhythmic_complementarity: float = 0.0  # fraction of CS onsets between subject onsets
    cs_melodic_quality:          float = 0.0  # solo melodic quality of CS voice
    pair_sequenceability:        float = 0.0  # clean transposition levels for full pair
    fragment_yield:              float = 0.0  # validated two-voice fragment count
    cs_stretto_compatibility:    float = 0.0  # CS vs incoming subject at stretto offsets


@dataclass(frozen=True)
class VoiceEvent:
    onset:  Fraction
    end:    Fraction
    degree: int
    midi:   int


@dataclass(frozen=True)
class IntervalPoint:
    onset:       Fraction
    interval_st: int
    dir_a:       int
    dir_b:       int


@dataclass(frozen=True)
class ParallelFault:
    onset_from:     Fraction
    onset_to:       Fraction
    interval_st:    int
    treatment:      str
    key:            str
    stretto_offset: Fraction | None


@dataclass(frozen=True)
class EntryValidityMap:
    faults: tuple[ParallelFault, ...]


@dataclass(frozen=True)
class CellStretchMap:
    cell_a_clean: frozenset[tuple[int, Fraction]]
    cell_b_clean: frozenset[tuple[int, Fraction]] | None


@dataclass(frozen=True)
class CompatEntry:
    """One transposition level's clean offsets for a cell pair."""
    transposition: int
    clean_offsets: frozenset[Fraction]


@dataclass(frozen=True)
class CellTables:
    """Vertical compatibility + horizontal chaining tables for episode cells."""
    cells: tuple                                       # tuple[Cell, ...]
    vertical: dict[tuple[int, int], list]              # (i,j) -> list[CompatEntry]
    horizontal: dict[tuple[int, int], float]           # (i,j) -> boundary smoothness (ordered)
    episode_fit_cells: frozenset[int]                  # cells in at least one clean vertical pair
    best_pair: tuple[int, int]
    best_pair_clean_count: int
