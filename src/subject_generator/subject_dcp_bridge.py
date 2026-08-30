# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Bridge the DCP subject sweep to the counterpoint solver (design S8, HEAD-FIRST
per S11.4/S11.6).

Replaces collect_pairs' pair-production core (the kopfmotiv/continuation cascade) with
counterpoint.library.fill_library, driven HEAD-FIRST: the abstract head pool
(counterpoint.head_pool -- top memorable shapes coupled to km-template rhythms) is
built once per unit, each pooled head is PINNED as the subject's opening
(SolveFrame.head -> law_head), and the solver grows the tail + CS across the
invertibility modes. Enumerating the raw legal set surfaced the least-varied
solutions first (static, dull-but-legal subjects); pinning the heads makes the
library's subjects open memorably by construction. The solve FRAME is built from the
DCP brief:

 * register/leap come from the keyboard Scoring's per-hand actuators -- subject = right
   hand (upper), CS = left hand (lower) -- the actuator plumbing, never authored bands;
 * the harmonic skeleton (a list of Roman-numeral strings) resolves to HarmonicSlots
   carrying local_key and the warranted leading tone (the only slot facts the solver's
   spelling reads -- root/chord pcs are out of scope, chord_not_stated being off).

The solver enumerates each head's invertibility-stratified legal set; the DCP layer
(evaluate_pair) certifies + strettos each pair exactly as before. This module lives on
the CONSUMER side (subject_generator), so importing counterpoint here is the allowed
direction (counterpoint never imports subject_generator)."""

import logging
import random
from collections.abc import Callable
from fractions import Fraction

from common.domain import GeneratedSubjectPair, HarmonicSlot, ResolvedBrief
from counterpoint.duration_window import default_window
from counterpoint.frame import INVERTIBILITY_MODES, SolveFrame
from counterpoint.head import Head
from counterpoint.head_pool import head_pool
from counterpoint.library import fill_library
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve_layered import FrozenVoice, solve_layered
from theory.grid_harmony import (
    alterations_from_chord, dominant_triad_pcs, natural_scale_pcs, triad_pcs,
)
from theory.metre import bar_length

from subject_generator.subject_dcp_harmony import build_harmonic_skeleton

_logger: logging.Logger = logging.getLogger(__name__)

_KEYBOARD: str = "harpsichord"
# The diatonic vocabulary build_harmonic_skeleton emits (subject_dcp_harmony:
# MAJOR/MINOR_PROGRESSIONS + tonic + "V"); the Roman string names its root degree.
_ROMAN_ROOT_DEGREE: dict[str, int] = {
    "I": 1, "i": 1, "ii": 2, "iii": 3, "III": 3,
    "IV": 4, "iv": 4, "V": 5, "vi": 6, "VI": 6,
}
_DOMINANT: str = "V"
# Diverse bounded sample per invertibility mode (design S7: coverage, not exhaustion).
# The budget is TOTAL per mode across the head pool: each pinned head gets
# max(1, PER_MODE_LIMIT // pool) solutions per mode, so the sweep cost stays at the
# pre-head-first order while the pool spreads the budget over memorable openings.
PER_MODE_LIMIT: int = 40


def _solver_ranges(brief: ResolvedBrief) -> tuple[dict[int, tuple[int, int]], dict[int, int]]:
    """Per-voice concert-MIDI compass and physical max_leap from the keyboard Scoring's
    own actuators (RH = voice 0 upper, LH = voice 1 lower). max_leap None -> the compass
    span, which never binds (matching check_piece skipping physical_leap when None)."""
    from driver_scoring import keyboard_scoring   # lazy: driver pulls a wide graph
    scoring = keyboard_scoring(_KEYBOARD, voice_count=brief.voice_count)
    ranges: dict[int, tuple[int, int]] = {}
    max_leap: dict[int, int] = {}
    for v, inst in scoring.assignments.items():
        lo, hi = inst.sounding_low, inst.sounding_high
        ranges[v] = (lo, hi)
        max_leap[v] = inst.physical_max_leap if inst.physical_max_leap is not None else hi - lo
    return ranges, max_leap


def _resolve_slots(
    home_key: str, skeleton: list[str], n_bars: int, metre: tuple[int, int],
) -> tuple[HarmonicSlot, ...]:
    """Roman-numeral skeleton -> contiguous HarmonicSlots over [0, n_bars*bar). local_key
    is the home key throughout (a subject does not modulate); the dominant slot carries the
    warranted leading tone via alterations_from_chord."""
    total: Fraction = bar_length(metre=metre) * n_bars
    slot_dur: Fraction = total / len(skeleton)
    slots: list[HarmonicSlot] = []
    for i, numeral in enumerate(skeleton):
        root_degree: int = _ROMAN_ROOT_DEGREE[numeral]
        chord = dominant_triad_pcs(home_key) if numeral == _DOMINANT else triad_pcs(home_key, root_degree)
        raised, lowered = alterations_from_chord(chord_pcs=chord, local_key=home_key)
        function: str = "D" if numeral == _DOMINANT else ("T" if root_degree == 1 else "PD")
        slots.append(HarmonicSlot(
            start=slot_dur * i, end=slot_dur * (i + 1), local_key=home_key,
            function=function, numeral=numeral,
            root_pc=natural_scale_pcs(home_key)[root_degree - 1], chord_pcs=chord,
            raised_natural_pcs=raised, is_dominant_prep=(numeral == _DOMINANT),
            lowered_natural_pcs=lowered,
        ))
    return tuple(slots)


def _frame_for_mode(
    brief: ResolvedBrief, slots: tuple[HarmonicSlot, ...],
    ranges: dict[int, tuple[int, int]], max_leap: dict[int, int],
    head: Head,
) -> Callable[[str], SolveFrame]:
    window = default_window()

    def build(mode: str) -> SolveFrame:
        # `mode` here is the INVERTIBILITY mode; the major/minor mode lives on the slots'
        # local_key. No key on the frame -- the counterpoint is key-invariant.
        return SolveFrame(
            metre=brief.metre, window=window, slots=slots,
            voice_ranges=ranges, voice_max_leap=max_leap,
            n_bars=brief.subject_length_bars, invertibility=mode,
            opening_degree=brief.opening_degree, head=head,
        )

    return build


def _fitting_heads(*, brief: ResolvedBrief, seed: int, rng: random.Random) -> list[Head]:
    """The head pool for this unit (tied score bands drawn on the unit's rng, so each
    unit pins a different memorable pool), filtered to heads that fit the solve window.
    Dropped heads are logged, never silently capped -- a 1-bar debug frame cannot seat
    a head longer than its bar."""
    pool: list[Head] = head_pool(
        window=default_window(), start_degree=brief.opening_degree,
        contour=brief.contour, rng=rng,
    )
    span: Fraction = bar_length(metre=brief.metre) * brief.subject_length_bars
    fitting: list[Head] = [h for h in pool if h.span <= span]
    if len(fitting) < len(pool):
        _logger.info(
            "seed %d: %d/%d pool heads dropped (span > the %s-whole-note window)",
            seed, len(pool) - len(fitting), len(pool), span,
        )
    assert fitting, (
        f"no pool head fits the {span}-whole-note solve window; the frame is shorter "
        f"than every km-template head rhythm -- widen the frame or the window"
    )
    return fitting


def collect_pairs_via_solver(
    *, brief: ResolvedBrief, seed: int, harmonic_slots: list[str] | None = None,
    per_mode_limit: int = PER_MODE_LIMIT, modes: tuple[str, ...] = INVERTIBILITY_MODES,
) -> tuple[list[GeneratedSubjectPair], list[str]]:
    """Every clean pair the solver yields for this unit's frame, HEAD-FIRST and
    invertibility-stratified: each pooled head is pinned as the subject's opening and
    the solver grows the BEST tail + CS per invertibility mode (solve_best maximises
    the S11.9 preference objective; the unit's rng drives the pool draw and the
    skeleton). *harmonic_slots* pins the skeleton (the --skeletons sweep); None draws
    it from *seed* exactly as the old cascade did. Returns (pairs, the skeleton
    actually solved over) -- the catalogue records the real skeleton, never a
    heuristic."""
    rng: random.Random = random.Random(seed)
    skeleton: list[str] = (
        list(harmonic_slots) if harmonic_slots is not None
        else build_harmonic_skeleton(
            brief=brief, length_bars=brief.subject_length_bars, rng=rng,
        )
    )
    slots = _resolve_slots(
        home_key=brief.home_key, skeleton=skeleton,
        n_bars=brief.subject_length_bars, metre=brief.metre,
    )
    ranges, max_leap = _solver_ranges(brief=brief)
    heads: list[Head] = _fitting_heads(brief=brief, seed=seed, rng=rng)
    per_head_limit: int = max(1, per_mode_limit // len(heads))
    pairs: list[GeneratedSubjectPair] = []
    for head in heads:
        pairs.extend(fill_library(
            frame_for_mode=_frame_for_mode(
                brief=brief, slots=slots, ranges=ranges, max_leap=max_leap, head=head,
            ),
            per_mode_limit=per_head_limit, rng=rng, modes=modes,
        ))
    return pairs, skeleton


def layer_cs2_on_survivor(
    *, brief: ResolvedBrief, subject: FrozenVoice, cs1: FrozenVoice,
    skeleton: list[str], distances: tuple[int, int], seed: int, limit: int,
) -> list[GeneratedSubjectPair]:
    """Layer a third invertible line (CS2) onto ONE committed S+CS1 survivor (design S8
    sec 3, nvoice_cs2_source.md). The ADDITIVE sinfonia driver -- unlike
    collect_pairs_via_solver (fresh head-first 2-voice generation), this FREEZES a
    certified library pair and solves only the third voice:

     * the 3-voice SolveFrame reuses the survivor's OWN harmonic skeleton (the row records
       the real one it solved over) and the keyboard scoring's THREE bands (`_solver_ranges`
       returns three iff brief.voice_count == 3); opening_degree/head are None (the frozen
       subject already opens the frame);
     * `solve_layered` draws *limit* CS2 rhythm templates from the bass mix and solves each
       octave-invertible against BOTH frozen neighbours (distances (7, 7)); an infeasible
       draw yields nothing -- reject-on-infeasible (#0076);
     * each feasible solve maps back to a cs2-bearing GeneratedSubjectPair, whose ADMISSION
       (every pair octave-invertible + the home tessitura clean) is gated downstream by
       evaluate_pair via counterpoint.certify.certify_triple.

    Returns the (possibly empty) cs2-bearing pairs; the caller gates + ranks them."""
    slots = _resolve_slots(
        home_key=brief.home_key, skeleton=skeleton,
        n_bars=brief.subject_length_bars, metre=brief.metre,
    )
    ranges, max_leap = _solver_ranges(brief=brief)
    frame: SolveFrame = SolveFrame(
        metre=brief.metre, window=default_window(), slots=slots,
        voice_ranges=ranges, voice_max_leap=max_leap,
        n_bars=brief.subject_length_bars, n_voices=3,
    )
    solved = solve_layered(
        frame=frame, subject=subject, cs1=cs1, distances=distances,
        rng=random.Random(seed), limit=limit,
    )
    return [to_generated_pair(s) for s in solved]
