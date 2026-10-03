"""DTO fixture builders for the `common.domain` value contracts (Phase 0).

Each builder constructs a VALID frozen dataclass with obvious defaults and
accepts keyword overrides, so tests build the data they need here instead of
re-deriving valid field combinations. A builder never relaxes a DTO invariant:
the dataclass `__post_init__` asserts stay the falsifier, so a deliberately
invalid override is rejected by the DTO, not smuggled past it.

Mutable defaults are passed as `None` sentinels and materialised in the body so
no two calls share a list/dict (the frozen-default trap). See
docs/Tier2_Architecture/component_interfaces.md Part 4.1.
"""
from dataclasses import replace
from fractions import Fraction

from common.constants import MIDI_PROGRAM_HARPSICHORD
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from common.constants_texture import OWNER_CAUSE_SOLO, OWNER_CAUSE_SPIN
from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from common.domain_seat_targets import SeatTargets
from common.domain_formation import Formation
from common.formation_binding import default_instrument, load_default_formation
from common.domain_span_texture import seated_texture
from common.seat_targets_load import load_seat_target_table
from counterpoint.answer import derive_answer_type
from realizer.realize_companion_draw import HOLDER_WALK
from common.constants_formation import SIDE_BELOW
from register.span_frame import seat_target
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    GaitVariant,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
    Note,
    PairedSkeleton,
    ResolvedBrief,
    Scoring,
    SubjectZones,
)

_Q: Fraction = Fraction(1, 4)
# The one body a hand-built keyboard's hands share: a neutral performer id (the formations' keyboard body is
# named so too), never an instrument (M011).
_KEYBOARD_BODY: str = "keyboard"


def a_note(
    *, pitch: int = 60, onset: Fraction = Fraction(0),
    duration: Fraction = _Q, voice: int = 0, degree: int = 1, local_key: str = "C",
) -> Note:
    """A crotchet middle-C in voice 0 (the universal boundary note). ``local_key`` defaults
    to C, matching ``a_slot``/``a_grid``, so a note built here carries the spelling frame
    the speller reads off it (finding 0179)."""
    return Note(
        pitch=pitch, onset=onset, duration=duration, voice=voice, degree=degree,
        local_key=local_key,
    )


def a_instrument(
    *, name: str = "rh", sounding_low: int = 53, sounding_high: int = 89,
    written_low: int | None = None, written_high: int | None = None,
    transposition: int = 0, monophonic: bool = True,
    tessitura_high: int | None = None, tessitura_low: int | None = None,
    body: str = _KEYBOARD_BODY, stem: str | None = None, gm_program: int = MIDI_PROGRAM_HARPSICHORD,
) -> Instrument:
    """One hand of the default binding's keyboard (its right-hand compass), body-grouped by default. The
    instrument is not named here (M011): `stem` defaults to the default binding's instrument
    (data/formations/_defaults.yaml), the file an engraved instrument line reads."""
    return Instrument(
        name=name, sounding_low=sounding_low, sounding_high=sounding_high,
        written_low=sounding_low if written_low is None else written_low,
        written_high=sounding_high if written_high is None else written_high,
        transposition=transposition, monophonic=monophonic,
        tessitura_high=tessitura_high, tessitura_low=tessitura_low, body=body,
        stem=default_instrument() if stem is None else stem, gm_program=gm_program,
    )


def a_scoring(*, assignments: dict[int, Instrument] | None = None) -> Scoring:
    """The default binding's two-hand keyboard (RH 53-89, LH 29-65) sharing one body."""
    return Scoring(
        assignments=assignments if assignments is not None else {
            0: a_instrument(name="rh", sounding_low=53, sounding_high=89),
            1: a_instrument(name="lh", sounding_low=29, sounding_high=65),
        },
    )


def a_slot(
    *, start: Fraction = Fraction(0), end: Fraction = Fraction(1),
    local_key: str = "C", function: str = "T", numeral: str = "I",
    root_pc: int = 0, chord_pcs: frozenset[int] | None = None,
    raised_natural_pcs: frozenset[int] | None = None,
    is_dominant_prep: bool = False,
    seam_grade: str = "",
) -> HarmonicSlot:
    """A one-whole-note tonic slot in C major."""
    return HarmonicSlot(
        start=start, end=end, local_key=local_key, function=function,
        numeral=numeral, root_pc=root_pc,
        chord_pcs=chord_pcs if chord_pcs is not None else frozenset({0, 4, 7}),
        raised_natural_pcs=(
            raised_natural_pcs if raised_natural_pcs is not None else frozenset()
        ),
        is_dominant_prep=is_dominant_prep,
        seam_grade=seam_grade,
    )


def a_grid(*, slots: tuple[HarmonicSlot, ...] | None = None) -> HarmonicGrid:
    """A grid of a single tonic slot."""
    return HarmonicGrid(slots=slots if slots is not None else (a_slot(),))


def a_arc(
    *, climax_bar: int = 4, tension_curve: list[float] | None = None,
    register_apex: dict[int, int] | None = None,
) -> DramaturgicArc:
    """An eight-bar flat-tension arc peaking mid-piece."""
    return DramaturgicArc(
        climax_bar=climax_bar,
        tension_curve=tension_curve if tension_curve is not None else [0.5] * 8,
        register_apex=register_apex if register_apex is not None else {0: 84, 1: 48},
    )


def a_entry_spec(
    *, bar: int = 1, local_key: str = "C", lead_voice: int = 0,
    treatment: str = "statement",
    register: dict[int, tuple[int, int]] | None = None,
    delay: Fraction | None = None, entry_bars: int = 1,
    octaves: dict[int, list[int]] | None = None, cause: str = "",
) -> EntrySpec:
    """A bar-1 statement of the subject in voice 0."""
    return EntrySpec(
        bar=bar, local_key=local_key, lead_voice=lead_voice, treatment=treatment,
        register=register if register is not None else {0: (60, 84), 1: (36, 60)},  # lawcheck: L029 test-fixture default, not a composed musical decision -- no draw exists for a DTO builder
        delay=delay, entry_bars=entry_bars,
        octaves=octaves if octaves is not None else {0: [0], 1: [0]}, cause=cause,
    )


def a_skeleton(
    *, upper_degrees: tuple[int, ...] = (1, 2, 3),
    upper_durations: tuple[Fraction, ...] = (_Q, _Q, _Q),
    upper_pitch_levels: tuple[int, ...] = (0, 1, 2),
    lower_degrees: tuple[int, ...] = (1, 7, 1),
    lower_durations: tuple[Fraction, ...] = (_Q, _Q, _Q),
    lower_pitch_levels: tuple[int, ...] = (0, -1, 0),
    total_duration: Fraction = Fraction(3, 4),
    source: str = "kopfmotiv",
    lower_onset_offset: Fraction = Fraction(0),
) -> PairedSkeleton:
    """A three-note two-voice statement skeleton (the de-paired solver input)."""
    return PairedSkeleton(
        upper_degrees=upper_degrees, upper_durations=upper_durations,
        upper_pitch_levels=upper_pitch_levels, lower_degrees=lower_degrees,
        lower_durations=lower_durations, lower_pitch_levels=lower_pitch_levels,
        total_duration=total_duration, source=source,
        lower_onset_offset=lower_onset_offset,
    )


def a_episode_spec(
    *, start_bar: int = 1, bars: int = 2, from_key: str = "C", to_key: str = "G",
    lead_voice: int = 0, follower_voice: int | None = None, skeleton: PairedSkeleton | None = None,
    transposition_interval: int = -1, repetition_count: int = 2,
    fragmentation_schedule: tuple[int, ...] = (3, 3),
    transform_schedule: tuple[str, ...] = ("original", "original"),
    follower_transform_schedule: tuple[str, ...] = ("original", "original"),
    register: dict[int, tuple[int, int]] | None = None,
    opening_octave: dict[int, int] | None = None,
    pl_offset: int = 0, exchange_at: int | None = None,
    target_pitch_level: tuple[int, int] | None = None,
    harmonic_progression: tuple[int, ...] | None = None,
) -> EpisodeSpec:
    """A two-bar sequential episode C->G over the default skeleton. *follower_voice* defaults to the
    lead's companion on a two-part formation (part 1 beside part 0, part 0 beside any other lead)."""
    # A valid moving half-bar progression (one root per half-bar, 2 per bar): the grid
    # builder asserts len == 2 * bars and never falls back to a held chord, so a test spec
    # must carry one. A non-repeating cycle stands in for the mined walk.
    progression: tuple[int, ...] = (
        harmonic_progression if harmonic_progression is not None
        else tuple((1, 4, 5, 2)[i % 4] for i in range(2 * bars))
    )
    return EpisodeSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, to_key=to_key,
        lead_voice=lead_voice,
        follower_voice=follower_voice if follower_voice is not None else (1 if lead_voice == 0 else 0),
        skeleton=skeleton if skeleton is not None else a_skeleton(),
        transposition_interval=transposition_interval,
        repetition_count=repetition_count,
        fragmentation_schedule=fragmentation_schedule,
        transform_schedule=transform_schedule,
        follower_transform_schedule=follower_transform_schedule,
        register=register if register is not None else {0: (60, 84), 1: (36, 60)},  # lawcheck: L029 test-fixture default, not a composed musical decision -- no draw exists for a DTO builder
        opening_octave=opening_octave if opening_octave is not None else {0: 5, 1: 3},
        pl_offset=pl_offset, exchange_at=exchange_at,
        target_pitch_level=target_pitch_level,
        harmonic_progression=progression,
    )


def a_figuration_spec(
    *, start_bar: int = 1, bars: int = 2, from_key: str = "C",
    progression: tuple[int, ...] | None = None,
    gait_variant: GaitVariant | None = None,
    lead_part: int | None = None,
) -> FigurationSpec:
    """A two-bar prelude figuration span over a tonic-only progression, led by *lead_part* (None: the formation's
    first part, as on a Form that plans no owner schedule)."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key,
        progression=progression if progression is not None else tuple([1] * bars),
        gait_variant=gait_variant,
        lead_part=lead_part,
    )


def a_seat_targets(*, voice_count: int = 2) -> SeatTargets:
    """The ear-approved seat targets on a *voice_count*-part keyboard, resolved as a keyboard formation resolves
    them (the first part `first_in_order`, the last the `foundation`; inner parts none) -- for a test scoring that
    carries no formation."""
    assert voice_count >= 2, f"a_seat_targets seats a first part and a foundation: {voice_count} parts is too few"
    table = dict(load_seat_target_table(name="ear_approved_2v").targets)
    inner: tuple[None, ...] = (None,) * (voice_count - 2)
    return SeatTargets(name="ear_approved_2v", by_part=(table["first_in_order"], *inner, table["foundation"]),
                       principal_lift=load_seat_target_table(name="ear_approved_2v").principal_lift)


def a_textured(*, spec: FigurationSpec, scoring: Scoring, tacet: bool = False,
               seats: SeatTargets | None = None) -> FigurationSpec:
    """*spec* with a planned texture SHAPED as `planner.texture_plan` stamps one, not drawn by it (no owner
    schedule): its runner and principal seated through the formation's rules (its first part where the span names
    none, `principal_of`, `partner_side`); a formation-less test scoring reads the default keyboard formation of its
    part count (the same `seated_texture`), the family its own or, where it names none, `spun_dialogue` on a spun
    span (a cell) and `pedal` on an unspun one; a pedal holds a walk every bar (not the render's drawn holders); the
    cause is `spin`, or, *tacet*, `solo` with the principal resting `(T, rest)` (S1.0 C7; S1.4 B1). The register
    plan reads it (S1.4 B2: a voice back from a tacet enters)."""
    formation: Formation | None = scoring.formation
    if formation is None:
        formation = load_default_formation()
        assert len(formation.parts) == len(scoring.assignments), (
            f"a_textured: a scoring of {len(scoring.assignments)} parts carries no formation, and the default "
            f"keyboard formation {formation.name!r} has {len(formation.parts)}: form it (tests.formed_scoring.formed)")
    runner: int = formation.first_in_order() if spec.lead_part is None else spec.lead_part
    principal: int = formation.principal_of(runner)
    above: bool = formation.partner_side(runner, principal) == SIDE_BELOW
    seat_targets = seats if seats is not None else a_seat_targets(voice_count=len(scoring.assignments))
    family: str = spec.figure_family or (
        FIGURE_FAMILY_DIALOGUE if spec.spun_cell is not None else FIGURE_FAMILY_PEDAL)
    pedal: bool = family == FIGURE_FAMILY_PEDAL
    return replace(spec, figure_family=family, texture=seated_texture(
        runner=runner, principal=principal, family=family, runner_above=above,
        runner_target=seat_target(seats=seat_targets, part=runner, above_runner=False),
        principal_target=seat_target(seats=seat_targets, part=principal, above_runner=not above),
        cause=OWNER_CAUSE_SOLO if tacet else OWNER_CAUSE_SPIN, principal_tacet=tacet,
        holder_by_bar=(HOLDER_WALK,) * spec.bars if pedal else (), phrase_index=0 if pedal else None,
        drawn_at_bar=spec.start_bar if pedal else None))


def a_cadence_spec(
    *, bar: int = 8, cadence_type: str = "PAC", local_key: str = "C",
    suspension: str | None = None, bars: int = 2,
    octaves: dict[int, list[int]] | None = None, template: str | None = None,
    slot: str | None = None, strength: int | None = None,
    tells: tuple[str, ...] = (),
) -> CadenceSpec:
    """A two-bar perfect authentic cadence in C at bar 8."""
    return CadenceSpec(
        bar=bar, cadence_type=cadence_type, local_key=local_key,
        suspension=suspension, bars=bars,
        octaves=octaves if octaves is not None else {0: [0, 0], 1: [0, 0]},
        template=template, slot=slot, strength=strength, tells=tells,
    )


def a_variant(
    *, motif_rank: int = 0, secondary_rank: int = 0, rhythm_plan_rank: int = 0,
    cadence_rank: int = 0, peak_fraction: Fraction = Fraction(1, 2),
    peak_steps: int = 3, head_name: str = "", head_intervals: tuple[int, ...] = (),
    head_durations: tuple[Fraction, ...] = (),
    register_targets: tuple[int, ...] = (), bass_targets: tuple[int, ...] = (),
) -> GaitVariant:
    """The legacy-gait variant (empty head selects the legacy path)."""
    return GaitVariant(
        motif_rank=motif_rank, secondary_rank=secondary_rank,
        rhythm_plan_rank=rhythm_plan_rank, cadence_rank=cadence_rank,
        peak_fraction=peak_fraction, peak_steps=peak_steps, head_name=head_name,
        head_intervals=head_intervals, head_durations=head_durations,
        register_targets=register_targets, bass_targets=bass_targets,
    )


def a_zones(
    *, kopfmotiv_end: int = 2, fortspinnung_end: int = 4, kadenz_end: int = 6,
    codetta_end: int | None = None,
) -> SubjectZones:
    """Subject zone boundaries for the default six-note pair."""
    return SubjectZones(
        kopfmotiv_end=kopfmotiv_end, fortspinnung_end=fortspinnung_end,
        kadenz_end=kadenz_end, codetta_end=codetta_end,
    )


def a_pair(
    *, subject_degrees: list[int] | None = None,
    subject_durations: list[Fraction] | None = None,
    answer_degrees: list[int] | None = None,
    answer_durations: list[Fraction] | None = None, answer_type: str | None = None,
    cs1_degrees: list[int] | None = None, cs1_durations: list[Fraction] | None = None,
    subject_pitch_levels: list[int] | None = None,
    cs1_pitch_levels: list[int] | None = None, zones: SubjectZones | None = None,
    home_key: str = "C", metre: tuple[int, int] = (4, 4),
) -> GeneratedSubjectPair:
    """A two-voice (cs2 absent) generated subject pair in C major.

    `answer_type` is DERIVED from the subject's own notes when not given, by the one authority for
    that decision (`counterpoint.answer.derive_answer_type`), so the fixture can never stamp a kind
    its own line contradicts. It used to default to the literal "tonal" beside default degrees
    [1, 2, 3, 1] -- a head of [1, 2] holding no structural dominant, so the deriver says "real" --
    and default answer degrees [5, 6, 7, 5], which ARE the real answer's uniform fifth. Around
    twenty test modules build on it. Pass the kind explicitly only to exercise a kind the notes do
    not call for (`"octave"`, which no derivation produces).
    """
    degrees: list[int] = subject_degrees if subject_degrees is not None else [1, 2, 3, 1]
    levels: list[int] = (
        subject_pitch_levels if subject_pitch_levels is not None else [0, 1, 2, 0]
    )
    return GeneratedSubjectPair(
        subject_degrees=degrees,
        subject_durations=(
            subject_durations if subject_durations is not None else [_Q, _Q, _Q, _Q]
        ),
        answer_degrees=answer_degrees if answer_degrees is not None else [5, 6, 7, 5],
        answer_durations=(
            answer_durations if answer_durations is not None else [_Q, _Q, _Q, _Q]
        ),
        answer_type=answer_type if answer_type is not None else derive_answer_type(degrees, levels),
        cs1_degrees=cs1_degrees if cs1_degrees is not None else [1, 7, 1, 3],
        cs1_durations=cs1_durations if cs1_durations is not None else [_Q, _Q, _Q, _Q],
        cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=levels,
        cs1_pitch_levels=(
            cs1_pitch_levels if cs1_pitch_levels is not None else [0, -1, 0, 2]
        ),
        cs2_pitch_levels=None,
        zones=zones if zones is not None else a_zones(),
        home_key=home_key, metre=metre,
    )


def a_brief(
    *, genre: str = "invention", affect: str = "neutral", mode: str = "major",
    home_key: str = "C", subject_key_path: list[str] | None = None,
    answer_key_path: list[str] | None = None, archetype: str = "balanced",
    metre: tuple[int, int] = (4, 4), voice_count: int = 2, thematic_voices: int | None = None,
    subject_length_bars: int = 2, inversion_distances: list[int] | None = None,
    stretto: str = "none", opening_degree: int = 1, harmonic_rhythm: str = "bar",
    scope: str = "short", opening_octave: int = 5,
    subject_modulates: bool = False, answer_interval: int = 5,
    exordium: str = "standard_exposition", seed: int = 0,
    rhythmic_archetype: str = "even",
    composition_model: str = "imitative", invertible: bool = True,
    contract: str = CONTRACT_SWAP_DIALOGUE,
) -> ResolvedBrief:
    """A short two-voice C-major invention brief (the imitative default). *invertible* False makes it a
    LINE-frame brief (sg_engaging_subjects_solution.md 4.6)."""
    return ResolvedBrief(
        genre=genre, affect=affect, mode=mode, home_key=home_key,
        subject_key_path=subject_key_path if subject_key_path is not None else ["C", "G"],
        answer_key_path=answer_key_path, archetype=archetype, metre=metre,
        voice_count=voice_count, thematic_voices=voice_count if thematic_voices is None else thematic_voices,
        subject_length_bars=subject_length_bars,
        inversion_distances=(
            inversion_distances if inversion_distances is not None else [7]  # lawcheck: L029 test-fixture default, not a composed musical decision -- no draw exists for a DTO builder
        ),
        stretto=stretto, opening_degree=opening_degree,
        harmonic_rhythm=harmonic_rhythm, scope=scope, opening_octave=opening_octave,
        subject_modulates=subject_modulates,
        answer_interval=answer_interval, exordium=exordium,
        seed=seed,
        rhythmic_archetype=rhythmic_archetype,
        composition_model=composition_model,
        invertible=invertible,
        contract=contract,
    )


def a_plan(
    *, genre: str = "invention", voice_count: int = 2, total_bars: int = 8,
    body_bars: int | None = None,
    bar_length: Fraction = Fraction(1), entries: list[EntrySpec] | None = None,
    episodes: list[EpisodeSpec] | None = None,
    cadences: list[CadenceSpec] | None = None, arc: DramaturgicArc | None = None,
    harmonic_grid: HarmonicGrid | None = None, coverage_validated: bool = True,
    figurations: list[FigurationSpec] | None = None,
) -> FormalPlan:
    """A short imitative formal plan with one entry and a closing cadence.

    `body_bars` defaults to `total_bars`, the plan-time equality (S4.3 step 5); a fixture
    exercising the POST-close state passes them apart.
    """
    return FormalPlan(
        genre=genre, voice_count=voice_count, total_bars=total_bars,
        body_bars=total_bars if body_bars is None else body_bars,
        bar_length=bar_length,
        entries=entries if entries is not None else [a_entry_spec()],
        episodes=episodes if episodes is not None else [],
        cadences=cadences if cadences is not None else [a_cadence_spec()],
        arc=arc if arc is not None else a_arc(),
        harmonic_grid=harmonic_grid if harmonic_grid is not None else a_grid(),
        coverage_validated=coverage_validated,
        figurations=figurations if figurations is not None else [],
    )


def a_per_voice_reach(bounds: dict[str, int], voices: int = 2) -> dict[int, dict[str, int]]:
    """One reach table read by every voice -- the register ledger's bounds shape (voice -> kind -> bound) for a
    2-row, corpus-wide table (KB3.8b, `planner.register_rank_bounds`)."""
    return {voice: dict(bounds) for voice in range(voices)}
