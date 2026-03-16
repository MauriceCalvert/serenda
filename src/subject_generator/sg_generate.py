"""Top-level generate() entry point: five-layer pipeline with relaxation loop."""

import logging
import random
from fractions import Fraction

from src.answer_generator import generate_answer as _generate_answer
from src.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from src.subject_generator.sg_codetta import generate_codetta
from src.subject_generator.sg_constants import (
    CHORD_TONES,
    MAX_LAYER2_RETRIES,
    MAX_RELAXATION_STEPS,
)
from src.subject_generator.sg_countersubject import (
    generate_cs1,
    generate_cs2,
    has_leap_crossing,
)
from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    has_consonant_pair,
)
from src.subject_generator.sg_layer1_harmony import build_harmonic_skeleton
from src.subject_generator.sg_layer2_degrees import (
    kopfmotiv_from_template,
    select_strong_beat_degrees,
)
from src.subject_generator.sg_layer3_rhythm import apply_rhythmic_archetype
from src.subject_generator.sg_layer4_fill import fill_weak_beats
from src.subject_generator.sg_layer5_verify import (
    detect_answer_type,
    verify_stretto_and_inversion,
)
from src.subject_generator.sg_metre import (
    bar_length,
    is_strong_beat_onset,
    slots_per_bar,
)
from src.subject_generator.sg_relaxation import apply_relaxation
from src.subject_generator.sg_zones import zone_note_counts

_logger: logging.Logger = logging.getLogger(__name__)


def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
    """Run the five-layer model and return a GeneratedSubjectPair."""
    rng: random.Random = random.Random(brief.seed)
    current_brief: ResolvedBrief = brief

    degrees: list[int] = []
    durations: list[Fraction] = []
    harmonic_slots: list[str] = []
    length_bars: int = 0
    zones: SubjectZones = SubjectZones(
        kopfmotiv_end=0,
        fortspinnung_end=0,
        kadenz_end=0,
        codetta_end=None,
    )

    # Relaxation loop (L011: guarded).
    success: bool = False
    for relaxation_step in range(MAX_RELAXATION_STEPS + 1):
        n_rhythm_fail: int = 0
        n_inversion_fail: int = 0
        n_stretto_fail: int = 0
        n_leap_cross: int = 0

        _logger.info(
            "Relaxation level %d: harmonic_rhythm=%s "
            "subject_length_bars=%s stretto=%s stretto_offset=%s "
            "kopfmotiv_length=%s inversion_distances=%s mode=%s",
            relaxation_step,
            current_brief.harmonic_rhythm,
            current_brief.subject_length_bars,
            current_brief.stretto,
            current_brief.stretto_offset,
            current_brief.kopfmotiv_length,
            current_brief.inversion_distances,
            current_brief.mode,
        )

        for _attempt in range(MAX_LAYER2_RETRIES):
            # Layer 0: choose length.
            length_bars = rng.randint(
                current_brief.subject_length_bars[0],
                current_brief.subject_length_bars[1],
            )

            # Layer 1: harmonic skeleton.
            harmonic_slots = build_harmonic_skeleton(
                brief=current_brief,
                length_bars=length_bars,
                rng=rng,
            )

            # Zone onset ranges (whole-note units).
            bl: Fraction = bar_length(metre=current_brief.metre)
            total_dur: Fraction = bl * length_bars
            kopf_end_t: Fraction = current_brief.kopfmotiv_length
            kadenz_start_t: Fraction = total_dur - bl
            fort_start_t: Fraction = kopf_end_t
            fort_end_t: Fraction = max(kopf_end_t, kadenz_start_t)

            # Layer 2: strong-beat degrees per zone.
            kopf_degrees: list[int]
            if current_brief.stretto == "required":
                kopf_degrees = kopfmotiv_from_template(
                    brief=current_brief,
                    opening_degree=current_brief.opening_degree,
                    rng=rng,
                )
            else:
                kopf_degrees = select_strong_beat_degrees(
                    brief=current_brief,
                    harmonic_slots=harmonic_slots,
                    zone_onset=Fraction(0),
                    zone_end=kopf_end_t,
                    zone="kopfmotiv",
                    rng=rng,
                )

            fort_degrees: list[int] = select_strong_beat_degrees(
                brief=current_brief,
                harmonic_slots=harmonic_slots,
                zone_onset=fort_start_t,
                zone_end=fort_end_t,
                zone="fortspinnung",
                rng=rng,
            ) if fort_end_t > fort_start_t else []

            kadenz_degrees: list[int] = select_strong_beat_degrees(
                brief=current_brief,
                harmonic_slots=harmonic_slots,
                zone_onset=kadenz_start_t,
                zone_end=total_dur,
                zone="kadenz",
                rng=rng,
            )

            strong_degrees: list[int] = kopf_degrees + fort_degrees + kadenz_degrees

            # Layer 3: note counts from density.
            znc: dict[str, int] = zone_note_counts(
                brief=current_brief,
                length_bars=length_bars,
            )
            if current_brief.stretto == "required":
                znc["kopfmotiv"] = len(kopf_degrees)

            # apply_rhythmic_archetype may raise ValueError when the
            # fortspinnung boundary requirement cannot be satisfied.
            try:
                rhythm_grid: dict[str, list[Fraction]] = apply_rhythmic_archetype(
                    brief=current_brief,
                    length_bars=length_bars,
                    zone_note_counts=znc,
                    rng=rng,
                )
            except ValueError:
                n_rhythm_fail += 1
                continue

            # Compute SubjectZones as note indices.
            kopf_note_end: int = znc["kopfmotiv"]
            fort_note_end: int = kopf_note_end + znc["fortspinnung"]
            kadenz_note_end: int = fort_note_end + znc["kadenz"]
            zones = SubjectZones(
                kopfmotiv_end=kopf_note_end,
                fortspinnung_end=fort_note_end,
                kadenz_end=kadenz_note_end,
                codetta_end=None,
            )

            # Layer 4: fill weak beats.
            degrees, durations = fill_weak_beats(
                brief=current_brief,
                strong_degrees=strong_degrees,
                rhythm_grid=rhythm_grid,
                harmonic_slots=harmonic_slots,
                rng=rng,
            )

            # Layer 5: verify stretto and inversion.
            kopfmotiv_end_idx: int = len(kopf_degrees)
            ok: bool = verify_stretto_and_inversion(
                brief=current_brief,
                degrees=degrees,
                durations=durations,
                kopfmotiv_end_idx=kopfmotiv_end_idx,
                harmonic_slots=harmonic_slots,
            )

            if ok and has_leap_crossing(degrees=degrees):
                n_leap_cross += 1
                continue

            if not ok:
                diag_safe: frozenset[int] = combined_safe_intervals(
                    distances=current_brief.inversion_distances,
                )
                diag_bl: Fraction = bar_length(metre=current_brief.metre)
                diag_spb: int = slots_per_bar(
                    harmonic_rhythm=current_brief.harmonic_rhythm,
                    metre=current_brief.metre,
                )
                onset_chk: Fraction = Fraction(0)
                inv_ok: bool = True
                for deg_chk, dur_chk in zip(degrees, durations):
                    if is_strong_beat_onset(onset=onset_chk, metre=current_brief.metre):
                        diag_slot: int = min(
                            int(onset_chk / diag_bl * diag_spb),
                            len(harmonic_slots) - 1,
                        )
                        diag_ct: frozenset[int] = CHORD_TONES[harmonic_slots[diag_slot]]
                        if not has_consonant_pair(
                            degree=deg_chk,
                            chord_tones=diag_ct,
                            safe_set=diag_safe,
                        ):
                            inv_ok = False
                            break
                    onset_chk += dur_chk
                if not inv_ok:
                    n_inversion_fail += 1
                else:
                    n_stretto_fail += 1

            if ok:
                success = True
                break

        if success:
            break

        _logger.info(
            "Level %d exhausted: rhythm_fail=%d inversion_fail=%d "
            "stretto_fail=%d leap_cross=%d",
            relaxation_step,
            n_rhythm_fail,
            n_inversion_fail,
            n_stretto_fail,
            n_leap_cross,
        )

        if relaxation_step < MAX_RELAXATION_STEPS:
            current_brief = apply_relaxation(
                brief=current_brief,
                step=relaxation_step,
            )

    if not success:
        raise RuntimeError(
            f"generate: all {MAX_RELAXATION_STEPS} relaxation steps "
            f"exhausted ({MAX_LAYER2_RETRIES} attempts each); "
            f"stretto/inversion constraints unsatisfied "
            f"for genre={brief.genre}, stretto={brief.stretto}"
        )

    # Step 8: answer type.
    answer_type: str
    mutations: list[tuple[int, int]]
    answer_type, mutations = detect_answer_type(
        degrees=degrees,
        opening_degree=current_brief.opening_degree,
    )

    # Step 9: generate answer.
    answer_degrees: list[int]
    answer_durations: list[Fraction]
    answer_degrees, answer_durations = _generate_answer(
        subject_degrees=degrees,
        subject_durations=durations,
        answer_type=answer_type,
        opening_degree=current_brief.opening_degree,
        subject_modulates=current_brief.subject_modulates,
        answer_key_path=current_brief.answer_key_path,
        home_key=current_brief.home_key,
    )

    # Step 10: CS1.
    cs1_degrees: list[int]
    cs1_durations: list[Fraction]
    cs1_degrees, cs1_durations = generate_cs1(
        brief=current_brief,
        subject_degrees=degrees,
        subject_durations=durations,
        harmonic_slots=harmonic_slots,
        rng=rng,
    )

    # Step 11: CS2 (only for 3-voice).
    cs2_degrees: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    if len(current_brief.inversion_distances) == 2:
        cs2_degrees, cs2_durations = generate_cs2(
            brief=current_brief,
            subject_degrees=degrees,
            subject_durations=durations,
            cs1_degrees=cs1_degrees,
            cs1_durations=cs1_durations,
            harmonic_slots=harmonic_slots,
            rng=rng,
        )

    # Step 12-15: codetta.
    kadenz_last_degree: int = degrees[zones.kadenz_end - 1]
    answer_opening_degree: int = answer_degrees[0]
    codetta_result = generate_codetta(
        brief=current_brief,
        kadenz_last_degree=kadenz_last_degree,
        answer_opening_degree=answer_opening_degree,
        rng=rng,
    )

    if codetta_result is not None:
        codetta_degrees_out: list[int]
        codetta_durations_out: list[Fraction]
        codetta_degrees_out, codetta_durations_out = codetta_result
        degrees = list(degrees) + codetta_degrees_out
        durations = list(durations) + codetta_durations_out
        zones = SubjectZones(
            kopfmotiv_end=zones.kopfmotiv_end,
            fortspinnung_end=zones.fortspinnung_end,
            kadenz_end=zones.kadenz_end,
            codetta_end=len(degrees),
        )

    return GeneratedSubjectPair(
        subject_degrees=degrees,
        subject_durations=durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
        cs1_degrees=cs1_degrees,
        cs1_durations=cs1_durations,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        zones=zones,
        home_key=current_brief.home_key,
        metre=current_brief.metre,
    )
