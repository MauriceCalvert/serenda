# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Bridge the DCP subject sweep to the counterpoint solver (design S8; the complex product,
sg_engaging_subjects_solution.md 4.3).

One sweep unit's pairs are the COMPLEX product (subject_dcp_complex): a batch of product-A
subjects composed gesture-first, each FROZEN against a countersubject solved across the
invertibility modes -- or, on a LINE frame, constructed from Bach's countersubject figures. The
solve FRAME is built here from the DCP brief:

 * the pitch domain is REGISTER-NEUTRAL (counterpoint.solve_register, counterpoint_solver_legal_set.md
   sec 20): every voice shares one range derived from what a register-free stack needs, and only the
   voices' order is decided. No instrument enters the sweep -- the harpsichord's hands it once read gave
   the countersubject a floor to slide to and the triple's two upper voices one centre;
 * the harmonic skeleton (a list of Roman-numeral strings) resolves to HarmonicSlots
   carrying local_key and the warranted leading tone (the only slot facts the solver's
   spelling reads -- root/chord pcs are out of scope, chord_not_stated being off).

The DCP layer (evaluate_pair) certifies + strettos each pair. The joint head-first S+CS solve
and its enumerated head pool that this bridge once drove were retired after the ear preferred the
complex frame (Session 4). This module lives on the CONSUMER side (subject_generator), so
importing counterpoint here is the allowed direction (counterpoint never imports
subject_generator)."""

import random
from collections.abc import Iterator
from fractions import Fraction

from common.domain import GeneratedSubjectPair, HarmonicSlot, ResolvedBrief, Subject
from counterpoint.duration_window import default_window
from counterpoint.rhythm_draw import close_cap_cells
from counterpoint.subject_search_rhythm import frozen_window
from counterpoint.cs_build_pairs import constructed_pairs
from counterpoint.cs_build_table import cs_figure_table
from counterpoint.frame import (
    INVERTIBILITY_MODES, MODE_PLAIN, SolveFrame, VOICE_SUBJECT)
from counterpoint.gesture_close import triad_degrees
from counterpoint.library import fill_library
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve_layered import FrozenVoice, solve_layered
from counterpoint.solve_register import neutral_voice_ranges
from theory.grid_harmony import (
    alterations_from_chord, dominant_triad_pcs, natural_scale_pcs, triad_pcs,
)
from theory.metre import bar_length

from subject_generator.subject_dcp_complex import PairDraw, collect_complex_pairs, iter_complex_pair_draws
from subject_generator.subject_dcp_harmony import build_harmonic_skeleton

# The diatonic vocabulary build_harmonic_skeleton emits (subject_dcp_harmony:
# MAJOR/MINOR_PROGRESSIONS + tonic + "V"); the Roman string names its root degree.
_ROMAN_ROOT_DEGREE: dict[str, int] = {
    "I": 1, "i": 1, "ii": 2, "iii": 3, "III": 3,
    "IV": 4, "iv": 4, "V": 5, "vi": 6, "VI": 6,
}
_DOMINANT: str = "V"


def _solver_ranges(brief: ResolvedBrief) -> dict[int, tuple[int, int]]:
    """The register-neutral domain for the brief's voice count and subject length: one shared range."""
    return neutral_voice_ranges(n_voices=brief.voice_count, n_bars=brief.subject_length_bars)


def resolve_slots(
    home_key: str, skeleton: list[str], n_bars: int, metre: tuple[int, int],
) -> tuple[HarmonicSlot, ...]:
    """Roman-numeral skeleton -> contiguous HarmonicSlots over [0, n_bars*bar). Public because the
    `.mid` import asks the slots what they can SPELL before spending a solve on them
    (subject_import_spelling). local_key
    is the home key throughout (a subject does not modulate); the dominant slot carries the
    warranted leading tone via alterations_from_chord."""
    total: Fraction = bar_length(metre=metre) * n_bars
    slot_dur: Fraction = total / len(skeleton)
    slots: list[HarmonicSlot] = []
    for i, numeral in enumerate(skeleton):
        root_degree: int = _ROMAN_ROOT_DEGREE[numeral]
        chord = dominant_triad_pcs(home_key) if numeral == _DOMINANT else triad_pcs(home_key, root_degree)
        raised = alterations_from_chord(chord_pcs=chord, local_key=home_key)
        function: str = "D" if numeral == _DOMINANT else ("T" if root_degree == 1 else "PD")
        slots.append(HarmonicSlot(
            start=slot_dur * i, end=slot_dur * (i + 1), local_key=home_key,
            function=function, numeral=numeral,
            root_pc=natural_scale_pcs(home_key)[root_degree - 1], chord_pcs=chord,
            raised_natural_pcs=raised, is_dominant_prep=(numeral == _DOMINANT),
        ))
    return tuple(slots)


def numeral_root_degree(numeral: str) -> int:
    """The root degree of a skeleton slot *numeral* (the DCP vocabulary), for a Form that plans a grid from a
    skeleton (`composition_model.cantus_beat_grid`)."""
    assert numeral in _ROMAN_ROOT_DEGREE, (
        f"skeleton numeral {numeral!r} is not in the DCP vocabulary {sorted(_ROMAN_ROOT_DEGREE)}")
    return _ROMAN_ROOT_DEGREE[numeral]


def arrival_degrees_for(numeral: str) -> frozenset[int]:
    """The degrees a composed subject may ARRIVE on over the skeleton slot *numeral*: that slot's
    diatonic triad (I -> {1,3,5}, V -> {5,7,2}; sg_engaging_subjects_solution.md 4.2 step 4). The minor
    V's raised seventh is a spelling, not a degree: the composer's melodic rule raises a final 7."""
    assert numeral in _ROMAN_ROOT_DEGREE, (
        f"skeleton numeral {numeral!r} is not in the DCP vocabulary {sorted(_ROMAN_ROOT_DEGREE)}")
    return triad_degrees(_ROMAN_ROOT_DEGREE[numeral])


def collect_pairs_via_solver(
    *, brief: ResolvedBrief, seed: int, restrike_max: int | None, harmonic_slots: list[str] | None = None,
    modes: tuple[str, ...] = INVERTIBILITY_MODES, subjects: list[Subject] | None = None,
) -> tuple[list[GeneratedSubjectPair], list[str]]:
    """Every clean pair one sweep unit yields: the complex product over this unit's frame -- composed
    subjects, each frozen against its countersubjects, solved per invertibility mode (or constructed on a
    LINE frame), each arriving on the skeleton's final slot. *harmonic_slots* pins the skeleton (the
    --skeletons sweep); None draws it from *seed*. Returns (pairs, the skeleton actually solved over) --
    the catalogue records the real skeleton, never a heuristic. *restrike_max* caps every countersubject's
    re-strikes (R1: the library sweep passes LIBRARY_LINE_RESTRIKE_MAX)."""
    skeleton = _sweep_skeleton(brief=brief, seed=seed, pinned=harmonic_slots)
    slots = resolve_slots(
        home_key=brief.home_key, skeleton=skeleton,
        n_bars=brief.subject_length_bars, metre=brief.metre,
    )
    pairs: list[GeneratedSubjectPair] = collect_complex_pairs(
        brief=brief, seed=seed, slots=slots, ranges=_solver_ranges(brief=brief), modes=modes,
        arrival_degrees=arrival_degrees_for(slots[-1].numeral), restrike_max=restrike_max, subjects=subjects)
    return pairs, skeleton


def _sweep_skeleton(*, brief: ResolvedBrief, seed: int, pinned: list[str] | None) -> list[str]:
    return list(pinned) if pinned is not None else build_harmonic_skeleton(
        brief=brief, length_bars=brief.subject_length_bars, rng=random.Random(seed))


def sweep_pair_draws(
    *, brief: ResolvedBrief, seed: int, restrike_max: int | None,
    harmonic_slots: list[str] | None, subjects: list[Subject] | None, develop_phrasing: bool = True,
    clean_counterpoint: bool = False, clean_exchanges: tuple[int, ...] = (),
) -> tuple[Iterator[tuple[Subject, PairDraw]], list[str]]:
    """Yield all counterpoint combinations for one frozen subject at a time."""
    skeleton = _sweep_skeleton(brief=brief, seed=seed, pinned=harmonic_slots)
    slots = resolve_slots(brief.home_key, skeleton, brief.subject_length_bars, brief.metre)
    return iter_complex_pair_draws(
        brief=brief, seed=seed, slots=slots, ranges=_solver_ranges(brief=brief), modes=(MODE_PLAIN,) if clean_exchanges else INVERTIBILITY_MODES,
        arrival_degrees=arrival_degrees_for(slots[-1].numeral), restrike_max=restrike_max, subjects=subjects,
        develop_phrasing=develop_phrasing, clean_counterpoint=clean_counterpoint, clean_exchanges=clean_exchanges), skeleton


def frozen_subject_pairs(
    *, brief: ResolvedBrief, subject: Subject, skeleton: list[str], seed: int,
    per_mode_limit: int, modes: tuple[str, ...] = INVERTIBILITY_MODES,
) -> list[GeneratedSubjectPair]:
    """Every countersubject grown against one ALREADY-FROZEN subject over *skeleton*: the complex
    product's second half, with an IMPORTED subject (subject_dcp_import) standing where
    collect_pairs_via_solver composes one. Nothing else differs -- same slots, same register-neutral
    domain, and the brief's own frame kind: an INVERTIBLE frame SOLVES a countersubject per
    invertibility mode, a LINE frame (`invertible: false`) CONSTRUCTS one from Bach's
    countersubject figures, exactly as subject_dcp_complex does for a composed subject.

    The subject's own longest note lifts voice 0's sustain ceiling. A frozen voice is pinned cell by
    cell (law_freeze.add_frozen_voice), so the duration window's cap on it constrains no solved
    note; it is a feasibility artefact. Without the lift an imported subject holding longer than the
    window's crotchet makes EVERY solve infeasible, and the run reports an empty result with nothing
    to explain it.

    The countersubjects carry NO re-strike cap (restrike_max None): R1 caps the LIBRARY SWEEP only, and
    an imported subject and its countersubjects are the operator's own (ruling 2026-09-29)."""
    slots = resolve_slots(
        home_key=brief.home_key, skeleton=skeleton,
        n_bars=brief.subject_length_bars, metre=brief.metre,
    )
    window = default_window()
    held: int = max(  # lawcheck: L028 note length (time) over the grid unit (time), a same-unit coordinate conversion
        int(d / window.unit) for d in subject.durations)
    ranges: dict[int, tuple[int, int]] = _solver_ranges(brief=brief)

    def frame_for_mode(mode: str) -> SolveFrame:
        return SolveFrame(
            metre=brief.metre, window=window, slots=slots, voice_ranges=ranges,
            n_bars=brief.subject_length_bars, invertibility=mode,
            voice_max_cells={VOICE_SUBJECT: max(held, window.max_cells)})

    rng: random.Random = random.Random(seed)
    if not brief.invertible:
        return constructed_pairs(
            subject=subject, frame=frame_for_mode(MODE_PLAIN), draws=per_mode_limit * len(modes),
            arrival_degrees=arrival_degrees_for(slots[-1].numeral), table=cs_figure_table(),
            rng=rng, restrike_max=None)
    return fill_library(
        frame_for_mode=frame_for_mode, per_mode_limit=per_mode_limit,
        rng=rng, modes=modes, subject=subject, restrike_max=None,
        # An imported subject's countersubjects are the operator's to pick by ear (M3c.1 m6): no class price.
        price_class=False)


def layer_cs2_on_survivor(
    *, brief: ResolvedBrief, subject: FrozenVoice, cs1: FrozenVoice,
    skeleton: list[str], distances: tuple[int, int], seed: int, limit: int, restrike_max: int | None,
    price_shadow: bool, develop_phrasing: bool = False,
) -> list[GeneratedSubjectPair]:
    """Layer a third invertible line (CS2) onto ONE committed S+CS1 survivor (design S8
    sec 3, nvoice_cs2_source.md). The ADDITIVE sinfonia driver -- unlike
    collect_pairs_via_solver (fresh 2-voice generation), this FREEZES a certified library
    pair and solves only the third voice:

     * the 3-voice SolveFrame reuses the survivor's OWN harmonic skeleton (the row records
       the real one it solved over) and the register-neutral domain for three voices
       (`_solver_ranges`); the frozen subject already opens the frame;
     * `solve_layered` draws *limit* CS2 rhythms from the bass mix, each with a span bound from
       Bach's countersubject spans, and solves each octave-invertible against BOTH frozen
       neighbours (distances (7, 7)); an infeasible draw yields nothing -- reject-on-infeasible
       (#0076);
     * each feasible solve maps back to a cs2-bearing GeneratedSubjectPair, whose ADMISSION
       (every pair octave-invertible + the home tessitura clean) is gated downstream by
       evaluate_pair via counterpoint.certify.certify_triple;
     * CS2 re-strikes at most *restrike_max* notes (R1: the layered library sweep's cap; None when an
       imported pair is layered);
     * *price_shadow* (the library sweep) prices CS2 landing on the subject's note (counterpoint.law_shadow;
       False when an imported pair is layered).

    Returns the (possibly empty) cs2-bearing pairs; the caller gates + ranks them."""
    slots = resolve_slots(
        home_key=brief.home_key, skeleton=skeleton,
        n_bars=brief.subject_length_bars, metre=brief.metre,
    )
    ranges = _solver_ranges(brief=brief)
    window = frozen_window(subject.durations, cs1.durations, metre=brief.metre)
    frame: SolveFrame = SolveFrame(
        metre=brief.metre, window=window, slots=slots, voice_ranges=ranges,
        n_bars=brief.subject_length_bars, n_voices=3, develop_countersubject=develop_phrasing, natural_minor=True,
        voice_max_cells={VOICE_SUBJECT: close_cap_cells(window=window, close=max(subject.durations))},
    )
    solved = solve_layered(
        frame=frame, subject=subject, cs1=cs1, distances=distances,
        rng=random.Random(seed), limit=limit, restrike_max=restrike_max, price_shadow=price_shadow,
    )
    return [to_generated_pair(s) for s in solved]
