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
from tracer import NULL_TRACER, Tracer

from canon.canon_admit import refusal
from canon.canon_candidate import SolveCtx
from canon.canon_compass import notional_compass, seat_centres
from canon.canon_progress import progress
from canon.canon_rhythm import has_sub_fast, max_fast_run as subject_fast_run
from canon.canon_schedule import key_spans
from canon.canon_select import load_bands, rank_key
from canon.canon_solution import CanonSolution
from canon.canon_solver import solve
from canon.canon_span_plan import span_schedule
from canon.canon_vocab import cell_family, cell_vocabulary
from common.constants import CANON_LINK_MAX_BEATS, CANON_LINK_STEPS, CANON_SEQUENCE_SHAPES
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.domain_canon import CanonSpec
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from canon.canon_image_seat import image_seat_octave

# The register is two decisions, both from `canon_compass` and both derived from the brief so the
# draw's solve and the render's agree: the hard GATE compass (`notional_compass` -- a keyboard's
# whole instrument, a distinct-body consort's per-voice instrument) and the SEAT centre each image
# voice is drawn toward (`seat_centres` -- the preset's own maps off the keyboard's tessitura
# anchor, or the consort band's centre). Seating every keyboard canon an authored octave apart was
# a cage the solver then had to search its way out of (#0354).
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
# The marker `subject_source_dcp.pair_from_subject` stamps on a product-A (solo) pair. Its CS1
# fields carry the SUBJECT's own line as a legal placeholder, so a solo pair has no countersubject
# material and `countersubject_lines` returns none for it.
_SOLO_MARKER: str = "solo"


def subject_line(pair: GeneratedSubjectPair) -> WeaveLine:
    """The dux material as a weave line, carrying the subject's SOUNDING lengths where it has them
    (a composed subject that breathes at its seam, Stage A2) -- so the rest travels through every
    image exactly as every other property of the material does."""
    return WeaveLine(tuple(pair.subject_degrees), tuple(pair.subject_durations),
                     tuple(pair.subject_pitch_levels), "S",
                     None if pair.subject_sounding is None else tuple(pair.subject_sounding))


def countersubject_lines(pair: GeneratedSubjectPair) -> tuple[WeaveLine, ...]:
    """The pair's countersubject line(s), the cell vocabulary's EXTRAS (design section 8: cells are
    slices of the subject "and of its countersubjects, CS1/CS2 from the 2v/3v library frames"). The
    canon draws at `_SUBJECT_VOICE_COUNT` 2 so CS2 is normally absent; both are read where present.
    Without them every cell slices ONE line and so shares its single contour and rhythm.

    A SOLO pair (product A, `cs1_transform == "solo"`) has NO countersubject by construction: the
    wrapper carries the SUBJECT's own line in the CS1 fields as a legal placeholder
    (`subject_source_dcp.pair_from_subject`). Feeding that back as an extra would slice one line
    twice under two names, doubling the vocabulary and making the schedule's `cs` family a mislabel
    for more of the same material. It returns empty instead -- fixed at source, not filtered later."""
    if pair.cs1_transform == _SOLO_MARKER:
        return ()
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


def image_seats(
    *, spec: CanonSpec, subject: WeaveLine, key: str, compass: dict[int, Band],
    centres: dict[int, int],
) -> dict[int, int]:
    """Each image voice's seat octave. The seat realises the IMAGE (#0355) -- the same search
    `canon_admit` screened the draw with, so the octave the engine builds on is the octave that was
    admitted. ONE definition, three readers (L017): the solve context, `canon_admit`'s screen, and
    the draw's selection ranking, which must judge a candidate at the very register it would sound
    at or it is ranking a piece that will not be composed."""
    return {
        v.voice: image_seat_octave(line=subject, key=key, m=v.map, band=compass[v.voice],
                                   centre=centres[v.voice])
        for v in spec.voices if v.kind == "image"}


def build_ctx(
    *, spec: CanonSpec, subject: WeaveLine, extras: tuple[WeaveLine, ...], key: str,
    key_journey: list[tuple[int, str]], metre: tuple[int, int], bar_length_: Fraction,
    body_end: Fraction, compass: dict[int, Band], centres: dict[int, int], seed: int,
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
    seats: dict[int, int] = image_seats(
        spec=spec, subject=subject, key=key, compass=compass, centres=centres)
    keys = key_spans(key_journey=key_journey, body_end=body_end, bar_length=bar_length_)
    vocab = cell_vocabulary(subject=subject, extras=extras, run_cap=spec.solver.max_fast_run,
                            sequences=CANON_SEQUENCE_SHAPES,
                            reshape_rhythm=any(voice.kind == "free" for voice in spec.voices))
    return SolveCtx(
        spec=spec, key=key, metre=metre, compass=compass, seats=seats, vocab=vocab,
        steps=_STEPS, weights=spec.solver,
        lookback=_LOOKBACK_BARS * bar_length_, body_end=body_end,
        node_budget=spec.solver.node_budget, target_pl=0, arch_span=_DUX_ARCH_SPAN,
        spans=keys, link_max=CANON_LINK_MAX_BEATS * Fraction(1, metre[1]),
        link_steps=CANON_LINK_STEPS,
        schedule=span_schedule(
            keys=keys, opening_end=subject.total, body_end=body_end, bar_length=bar_length_,
            families=_families_with_material(spec=spec, vocab=vocab),
            opening_sequences=tuple(cell.total for cell in vocab if cell_family(cell.name) == "seq")
            if any(voice.kind == "free" for voice in spec.voices)
            and not any(voice.map.inversion for voice in spec.voices if voice.kind == "image") else (),
            rng=random.Random(seed + _SPAN_SALT)))


def _families_with_material(*, spec: CanonSpec, vocab: tuple[WeaveLine, ...]) -> tuple[str, ...]:
    """The declared `cell_families` narrowed to those the vocabulary actually HAS cells of.

    A spec declares its family distribution genre-wide, but WHICH families exist is a property of
    the drawn material: a solo pair has no countersubject, so `cs` names nothing, and a span drawn
    `cs` prefers a cell that cannot be found -- the fidelity term then reads the same for every
    candidate there and that span contributes nothing to breaking the walk. Narrowing to the
    material that exists is not a fallback; it is the distribution defined over its own support. An
    EMPTY result refuses: a vocabulary classifying into no declared family is a vocabulary bug."""
    present = {cell_family(c.name) for c in vocab}
    families = tuple(f for f in spec.cell_families if f in present)
    assert families, (
        f"no declared cell family {list(spec.cell_families)} has material in the drawn vocabulary "
        f"(its cells classify as {sorted(present)}), so the span schedule has nothing to draw; fix "
        f"the preset's cell_families or the vocabulary, never widen the draw"
    )
    return families


def _admitted(
    *, brief: ResolvedBrief, subject_source: SubjectSource, spec: CanonSpec,
    compass: dict[int, Band], centres: dict[int, int], tracer: Tracer,
) -> list[tuple[GeneratedSubjectPair, WeaveLine, str]]:
    """Every drawn subject the breathing filter and `canon_admit` accept, in draw order.

    EVERY attempt is traced, with the reason it was rejected and the material it was rejected on.
    The loop used to discard all forty silently, so a genre whose subjects the gate cannot satisfy
    presented as a hang rather than as forty honest refusals, and the effective configuration that
    caused it -- the breathing cap, the vocabulary size -- appeared nowhere in the artefacts
    (2026-09-05). A refusal is a decision and D003 says a decision is traceable."""
    out: list[tuple[GeneratedSubjectPair, WeaveLine, str]] = []
    for attempt in range(_DRAW_ATTEMPTS):
        seeded = dataclasses.replace(
            brief, seed=brief.seed + attempt * _DRAW_SEED_STRIDE,
            voice_count=_SUBJECT_VOICE_COUNT)
        pair = subject_source.generate(brief=seeded)
        subject = subject_line(pair)
        label: str = f"L1 CanonDraw {attempt + 1}/{_DRAW_ATTEMPTS}"
        cap: int = spec.solver.max_fast_run
        run: int = subject_fast_run(subject.durations)
        if cap and (has_sub_fast(subject.durations) or run > cap):
            progress(tracer=tracer, line=(
                f"{label}: rejected by the breathing filter -- {len(subject.degrees)} notes, "
                f"fast run {run} against cap {cap}"
                f"{', and a note faster than the 16th' if has_sub_fast(subject.durations) else ''}"))
            continue                      # breathing canon: no 32nds, no unbroken fast run (11.5)
        refused = refusal(subject=subject, spec=spec, key=brief.home_key, metre=brief.metre,
                          compass=compass, centres=centres)
        if refused is not None:
            progress(tracer=tracer, line=f"{label}: rejected by canon_admit -- {refused}")
            continue
        out.append((pair, subject, label))
    return out


def draw_engine_pair(
    *, brief: ResolvedBrief, subject_source: SubjectSource, spec: CanonSpec,
    key_journey: list[tuple[int, str]], body_end: Fraction, bar_length_: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> GeneratedSubjectPair:
    """The BEST-RANKED drawn subject the solver builds a strict canon from; refuses after the
    budget. The `key_journey` is the pipeline's harmonic-grid journey, reproduced here so the draw
    solves the SAME journey the render will (else the pair that solved at the draw fails at render).

    The admitted candidates are RANKED before any is solved (`canon_select`, against the corpus
    bands in `data/mined/_corpus/canon_register.yaml`) and solved in that order. This is selection,
    not repair: every candidate the old draw would have tried is still tried, no gate is relaxed,
    no note is moved, and the answer is still the first subject that SOLVES -- only the ORDER in
    which they are offered to the solver changes, so the same solve budget now spends itself on the
    subjects that make the better canon first. Ranking is stable, so a preset whose first solving
    candidate already sits in both corpus bands composes byte-identically."""
    compass = notional_compass(brief=brief)
    centres = seat_centres(brief=brief, spec=spec)
    bands = load_bands()
    admitted = _admitted(brief=brief, subject_source=subject_source, spec=spec, compass=compass,
                         centres=centres, tracer=tracer)
    ranked = sorted(
        admitted, reverse=True,
        key=lambda c: rank_key(
            line=c[1], key=brief.home_key, spec=spec, bands=bands,
            seats=image_seats(spec=spec, subject=c[1], key=brief.home_key, compass=compass,
                              centres=centres)))
    progress(tracer=tracer, line=(
        f"L1 CanonSelect: {len(admitted)}/{_DRAW_ATTEMPTS} admitted, ranked by the corpus bands "
        f"(shape {bands.shape_abs}, direct gap error {bands.gap_error}); solving in that order"))
    for pair, subject, label in ranked:
        ctx = build_ctx(spec=spec, subject=subject, extras=countersubject_lines(pair),
                        key=brief.home_key, key_journey=key_journey, metre=brief.metre,
                        bar_length_=bar_length_, body_end=body_end, compass=compass,
                        centres=centres, seed=brief.seed)
        rank = rank_key(line=subject, key=brief.home_key, spec=spec, bands=bands, seats=ctx.seats)
        progress(tracer=tracer, line=(
            f"{label}: solving {len(subject.degrees)} notes, {len(ctx.vocab)} cells, "
            f"{len(ctx.schedule)} spans, rank (shape, gap) = {rank}, budget {ctx.node_budget}"))
        sol = solve(ctx=ctx, subject=subject, tracer=tracer)
        if sol is not None:
            progress(tracer=tracer, line=f"{label}: SOLVED in {sol.nodes} nodes")
            return pair
    assert False, (
        f"no subject builds a strict engine canon in {brief.home_key} after "
        f"{_DRAW_ATTEMPTS} draws; the traced refusals above say which gate burnt them -- the "
        f"breathing filter (loosen `max_fast_run`), the seat (the material is wider than the "
        f"instrument), or the solve. The compass is the INSTRUMENT's and is not a lever (#0354), "
        f"and every other answer changes what the canon sounds like, so re-audition"
    )


def solve_pair(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, spec: CanonSpec,
    key_journey: list[tuple[int, str]], bar_length_: Fraction, body_end: Fraction,
    tracer: Tracer = NULL_TRACER,
) -> CanonSolution:
    """Solve the drawn subject on the formal plan's actual body."""
    subject = subject_line(pair)
    compass = notional_compass(brief=brief)
    ctx = build_ctx(spec=spec, subject=subject, extras=countersubject_lines(pair),
                    key=brief.home_key, key_journey=key_journey, metre=brief.metre,
                    bar_length_=bar_length_, body_end=body_end, compass=compass,
                    centres=seat_centres(brief=brief, spec=spec), seed=brief.seed)
    bars = body_end / bar_length_  # lawcheck: L028 both operands are whole-note durations
    progress(tracer=tracer, line=(
        f"Canon plan: solving {bars} body bars, {len(ctx.schedule)} spans, "
        f"{len(ctx.vocab)} cells, budget {ctx.node_budget}"))
    sol = solve(ctx=ctx, subject=subject, tracer=tracer)
    assert sol is not None, (
        f"the drawn subject does not solve on the formal plan's {bars}-bar body; "
        "see the canon search log for the nodes spent and budget"
    )
    progress(tracer=tracer, line=f"Canon plan: solved in {sol.nodes} nodes")
    return sol
