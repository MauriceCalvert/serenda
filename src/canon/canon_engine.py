# Degree convention: 1-based. Duration convention: whole-note units.

"""The engine orchestrator the `canon_engine` model delegates to (design section 5, Stage 2).

Draws a subject that the cell solver can build a strict canon from (feasibility at the draw,
L021), and re-solves it deterministically at render. Both use a fixed NOTIONAL compass (not
the seated one, which the draw cannot see -- the shipped canon does the same, `notional_band`),
so the draw's solve and the render's solve are byte-identical. Stage 2: one generator,
delay-only maps, a single key, no free voice.
"""

import dataclasses
import random
from fractions import Fraction

from subject_source import SubjectSource
from theory.metre import bar_length

from canon.canon_admit import admits
from canon.canon_candidate import SolveCtx
from canon.canon_compass import notional_compass
from canon.canon_rhythm import has_sub_fast, max_fast_run as subject_fast_run
from canon.canon_schedule import key_spans
from canon.canon_solution import CanonSolution
from canon.canon_solver import solve
from canon.canon_span_plan import span_schedule
from canon.canon_vocab import cell_vocabulary
from common.constants import CANON_LINK_MAX_BEATS, CANON_LINK_STEPS
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.domain_canon import CanonSpec
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from weave.weave_place import seat_octave_for

# The register the draw and the render seat and gate in is `canon_compass.notional_compass` (a
# keyboard's two-hand split, or a distinct-body consort's per-voice instrument compass) -- derived
# from the brief so the two solves agree. Stage 3 seats interval canons on their consort's own
# registers; the keyboard octave canon keeps the shipped split (byte-unchanged).
_STEPS: tuple[int, ...] = (-2, -1, 1, 2)
# A breathing non-octave canon (section 11.5) rejects a drawn subject with a 32nd or an unbroken
# fast run, so it needs more draws to find one; the octave canon still returns on the first draw
# (byte-unchanged). The draw refuses honestly if none of these qualify.
_DRAW_ATTEMPTS: int = 40
_DRAW_SEED_STRIDE: int = 100_003
# The canon's dux SUBJECT is a two-voice imitative subject (the pair); a free bass, where the
# preset carries one (the accompanied canon), is COMPOSED by counterpoint, never drawn. So the
# subject is drawn from the 2-voice frame whatever the genre's sounding voice_count -- the count
# that drives the scoring and the checker, not the subject library (design R-5, Stage 4).
_SUBJECT_VOICE_COUNT: int = 2
# The window gate's lookback (design section 8). One bar leaks a parallel across a cell seam
# (check_piece's consecutive-pair detection needs the note before the seam); two bars give it
# that context and stay fast. The final piece gate is the authority; a residual escape is a
# demoted warning, never an error.
_LOOKBACK_BARS: int = 2
# The dux's register ARCH half-width (design section 6): the composed dux stays within +-_DUX_ARCH_SPAN
# diatonic steps of its opening register, so the cell-walk cannot drift monotonically to the compass
# extreme. Two octaves of total range (a real dux's span); without it a descending drift, mirrored by
# an inversion image, drives the follower to the instrument's shrill top (the too-high-follower root).
_DUX_ARCH_SPAN: int = 7
# The span schedule's seed salt (spec section 7, A005: the engine's ONE RNG use). Salted off the
# brief's seed so the DRAW and the RENDER tile identically -- a schedule differing between them
# would make the pair that solved at the draw fail at render.
_SPAN_SALT: int = 0x5A17


def subject_line(pair: GeneratedSubjectPair) -> WeaveLine:
    return WeaveLine(tuple(pair.subject_degrees), tuple(pair.subject_durations),
                     tuple(pair.subject_pitch_levels), "S")


def countersubject_lines(pair: GeneratedSubjectPair) -> tuple[WeaveLine, ...]:
    """The pair's countersubject line(s), the cell vocabulary's EXTRAS (design section 8: cells are
    slices of the subject "and of its countersubjects, CS1/CS2 from the 2v/3v library frames"). The
    canon draws at `_SUBJECT_VOICE_COUNT` 2 so CS2 is normally absent; both are read where present.
    Without them every cell slices ONE line and so shares its single contour and rhythm."""
    return tuple(
        WeaveLine(tuple(degrees), tuple(durations), tuple(levels), name)
        for name, degrees, durations, levels in (
            ("CS1", pair.cs1_degrees, pair.cs1_durations, pair.cs1_pitch_levels),
            ("CS2", pair.cs2_degrees, pair.cs2_durations, pair.cs2_pitch_levels))
        if degrees and durations and levels)


def body_bars_for(*, brief: ResolvedBrief, spec: CanonSpec) -> int:
    """The strict-body length: the widest image lag, in bars, times the preset's
    `time_structure.body_cycles` -- a feasibility ratio (see CANON_DEFAULT_BODY_CYCLES), so a
    shorter lead-in gives a shorter piece and the non-octave journey preset can ask for a longer
    body than the octave echo could solve."""
    bl: Fraction = bar_length(metre=brief.metre)
    delays = [int(v.map.delay / bl) for v in spec.voices if v.kind == "image" and v.map.delay > 0]
    return max(delays or [1]) * spec.time_structure.body_cycles


def build_ctx(
    *, spec: CanonSpec, subject: WeaveLine, extras: tuple[WeaveLine, ...], key: str,
    key_journey: list[tuple[int, str]], metre: tuple[int, int], bar_length_: Fraction,
    body_end: Fraction, compass: dict[int, Band], seed: int,
) -> SolveCtx:
    """The solve context both the draw and the render build identically. `key_journey` (the
    pipeline's `allocate_key_bars` arrivals, so the melody mints in the harmonic grid's own keys)
    becomes the per-span journey schedule -- a single-arrival journey is one span (design section
    11.3) -- which the MATERIAL span schedule then subdivides, drawing a cell family per span from
    `seed` (spec section 7)."""
    assert spec.cell_families, (
        "the canon spec carries no cell_families, so no span schedule can be drawn; a v2 canon "
        "block fills the default at parse -- a spec reaching the engine without one is a v1 lock"
    )
    seats: dict[int, int] = {}
    for v in spec.voices:
        if v.kind != "image":
            continue
        band = compass[v.voice]
        seats[v.voice] = seat_octave_for(
            line=subject, key=key, level=v.map.level, band=band,
            centre=(band[0] + band[1]) // 2)
    keys = key_spans(key_journey=key_journey, body_end=body_end, bar_length=bar_length_)
    return SolveCtx(
        spec=spec, key=key, metre=metre, compass=compass, seats=seats,
        vocab=cell_vocabulary(subject=subject, extras=extras, run_cap=spec.solver.max_fast_run),
        steps=_STEPS, weights=spec.solver,
        lookback=_LOOKBACK_BARS * bar_length_, body_end=body_end,
        node_budget=spec.solver.node_budget, target_pl=0, arch_span=_DUX_ARCH_SPAN,
        spans=keys, link_max=CANON_LINK_MAX_BEATS * Fraction(1, metre[1]),
        link_steps=CANON_LINK_STEPS,
        schedule=span_schedule(
            keys=keys, opening_end=subject.total, body_end=body_end, bar_length=bar_length_,
            families=spec.cell_families, rng=random.Random(seed + _SPAN_SALT)))


def draw_engine_pair(
    *, brief: ResolvedBrief, subject_source: SubjectSource, spec: CanonSpec,
    key_journey: list[tuple[int, str]], body_end: Fraction, bar_length_: Fraction,
) -> GeneratedSubjectPair:
    """The first drawn subject the solver builds a strict canon from; refuses after the budget. The
    `key_journey` is the pipeline's harmonic-grid journey, reproduced here so the draw solves the
    SAME journey the render will (else the pair that solved at the draw fails at render)."""
    compass = notional_compass(brief=brief)
    for attempt in range(_DRAW_ATTEMPTS):
        seeded = dataclasses.replace(
            brief, seed=brief.seed + attempt * _DRAW_SEED_STRIDE,
            voice_count=_SUBJECT_VOICE_COUNT)
        pair = subject_source.generate(brief=seeded)
        subject = subject_line(pair)
        cap: int = spec.solver.max_fast_run
        if cap and (has_sub_fast(subject.durations) or subject_fast_run(subject.durations) > cap):
            continue                      # breathing canon: no 32nds, no unbroken fast run (11.5)
        if not admits(subject=subject, spec=spec, key=brief.home_key, metre=brief.metre,
                      compass=compass):
            continue
        ctx = build_ctx(spec=spec, subject=subject, extras=countersubject_lines(pair),
                        key=brief.home_key, key_journey=key_journey, metre=brief.metre,
                        bar_length_=bar_length_, body_end=body_end, compass=compass,
                        seed=brief.seed)
        if solve(ctx=ctx, subject=subject) is not None:
            return pair
    assert False, (
        f"no subject builds a strict engine canon in {brief.home_key} after "
        f"{_DRAW_ATTEMPTS} draws; widen the notional compass, the step set, or the node "
        f"budget -- and re-audition (each changes what the canon sounds like)"
    )


def solve_pair(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, spec: CanonSpec,
    key_journey: list[tuple[int, str]], bar_length_: Fraction, body_end: Fraction,
) -> CanonSolution:
    """Re-solve the drawn pair (deterministic -> the draw's solution)."""
    subject = subject_line(pair)
    compass = notional_compass(brief=brief)
    ctx = build_ctx(spec=spec, subject=subject, extras=countersubject_lines(pair),
                    key=brief.home_key, key_journey=key_journey, metre=brief.metre,
                    bar_length_=bar_length_, body_end=body_end, compass=compass,
                    seed=brief.seed)
    sol = solve(ctx=ctx, subject=subject)
    assert sol is not None, (
        "the pair that solved at the draw no longer solves at render -- the draw and "
        "render solve contexts disagree; fix the seam, do not relax the canon"
    )
    return sol
