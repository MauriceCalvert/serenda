# Degree convention: 1-based. Duration convention: whole-note units.

"""The engine orchestrator the `canon_engine` model delegates to (design section 5, Stage 2).

Draws a subject that the cell solver can build a strict canon from (feasibility at the draw,
L021), and re-solves it deterministically at render. Both use a fixed NOTIONAL compass (not
the seated one, which the draw cannot see -- the shipped canon does the same, `notional_band`),
so the draw's solve and the render's solve are byte-identical. Stage 2: one generator,
delay-only maps, a single key, no free voice.
"""

import dataclasses
from fractions import Fraction

from subject_source import SubjectSource
from theory.metre import bar_length

from canon.canon_admit import admits
from canon.canon_candidate import SolveCtx
from canon.canon_compass import notional_compass
from canon.canon_solution import CanonSolution
from canon.canon_solver import solve
from canon.canon_vocab import cell_vocabulary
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
_DRAW_ATTEMPTS: int = 8
_DRAW_SEED_STRIDE: int = 100_003
# The strict body spans _BODY_CYCLES lags. This is a FEASIBILITY ratio, not decoration: the pair
# solve backtracks over body/lag self-consonance cycles, and ~4 stays tractable while ~8 thrashes
# (measured 2026-09-02: delay 4 / 16 bars fast, delay 2 / 16 bars times out). So a shorter lag (a
# shorter lead-in, R-9) necessarily gives a shorter piece -- the two are coupled by the solve.
_BODY_CYCLES: int = 4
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


def subject_line(pair: GeneratedSubjectPair) -> WeaveLine:
    return WeaveLine(tuple(pair.subject_degrees), tuple(pair.subject_durations),
                     tuple(pair.subject_pitch_levels), "S")


def body_bars_for(*, brief: ResolvedBrief, spec: CanonSpec) -> int:
    """The strict-body length: the widest image lag, in bars, times _BODY_CYCLES -- a feasibility
    ratio (see _BODY_CYCLES), so a shorter lead-in gives a shorter piece."""
    bl: Fraction = bar_length(metre=brief.metre)
    delays = [int(v.map.delay / bl) for v in spec.voices if v.kind == "image" and v.map.delay > 0]
    return max(delays or [1]) * _BODY_CYCLES


def build_ctx(
    *, spec: CanonSpec, subject: WeaveLine, key: str, metre: tuple[int, int],
    bar_length_: Fraction, body_end: Fraction, compass: dict[int, Band],
) -> SolveCtx:
    """The solve context both the draw and the render build identically."""
    seats: dict[int, int] = {}
    for v in spec.voices:
        if v.kind != "image":
            continue
        band = compass[v.voice]
        seats[v.voice] = seat_octave_for(
            line=subject, key=key, level=v.map.level, band=band,
            centre=(band[0] + band[1]) // 2)
    return SolveCtx(
        spec=spec, key=key, metre=metre, compass=compass, seats=seats,
        vocab=cell_vocabulary(subject=subject), steps=_STEPS, weights=spec.solver,
        lookback=_LOOKBACK_BARS * bar_length_, body_end=body_end,
        node_budget=spec.solver.node_budget, target_pl=0, arch_span=_DUX_ARCH_SPAN)


def draw_engine_pair(
    *, brief: ResolvedBrief, subject_source: SubjectSource, spec: CanonSpec,
    body_end: Fraction, bar_length_: Fraction,
) -> GeneratedSubjectPair:
    """The first drawn subject the solver builds a strict canon from; refuses after the budget."""
    compass = notional_compass(brief=brief)
    for attempt in range(_DRAW_ATTEMPTS):
        seeded = dataclasses.replace(
            brief, seed=brief.seed + attempt * _DRAW_SEED_STRIDE,
            voice_count=_SUBJECT_VOICE_COUNT)
        pair = subject_source.generate(brief=seeded)
        subject = subject_line(pair)
        if not admits(subject=subject, spec=spec, key=brief.home_key, metre=brief.metre,
                      compass=compass):
            continue
        ctx = build_ctx(spec=spec, subject=subject, key=brief.home_key, metre=brief.metre,
                        bar_length_=bar_length_, body_end=body_end, compass=compass)
        if solve(ctx=ctx, subject=subject) is not None:
            return pair
    assert False, (
        f"no subject builds a strict engine canon in {brief.home_key} after "
        f"{_DRAW_ATTEMPTS} draws; widen the notional compass, the step set, or the node "
        f"budget -- and re-audition (each changes what the canon sounds like)"
    )


def solve_pair(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, spec: CanonSpec,
    bar_length_: Fraction, body_end: Fraction,
) -> CanonSolution:
    """Re-solve the drawn pair (deterministic -> the draw's solution)."""
    subject = subject_line(pair)
    compass = notional_compass(brief=brief)
    ctx = build_ctx(spec=spec, subject=subject, key=brief.home_key, metre=brief.metre,
                    bar_length_=bar_length_, body_end=body_end, compass=compass)
    sol = solve(ctx=ctx, subject=subject)
    assert sol is not None, (
        "the pair that solved at the draw no longer solves at render -- the draw and "
        "render solve contexts disagree; fix the seam, do not relax the canon"
    )
    return sol
