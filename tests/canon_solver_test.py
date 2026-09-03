"""Stage 2 canon solver and its leaf modules (design section 4, spec sections 5-11): the
cell vocabulary, placement order, cost, the growing generator, draw-time admissibility, and
the solver -- a hand subject solves to a strict, gate-clean octave canon.
"""

from fractions import Fraction

from canon.canon_admit import admits
from canon.canon_candidate import SolveCtx, cell_images, image_notes
from canon.canon_cost import candidate_cost
from canon.canon_generator import Generator
from canon.canon_invariant import derivation_breaches
from canon.canon_order import placement_order
from canon.canon_schedule import key_spans
from canon.canon_solver import solve
from canon.canon_spec import spec_from_block
from canon.canon_vocab import cell_vocabulary
from common.domain_canon import SolverWeights, TransportMap, VoiceSpec
from weave.weave_gate import gate_faults
from weave.weave_line import WeaveLine
from weave.weave_note import to_notes
from weave.weave_place import seat_octave_for

_SUBJECT = WeaveLine(degrees=(1, 2, 3, 1, 5, 4, 3, 2), durations=(Fraction(1, 4),) * 8,
                     pitch_levels=(0, 1, 2, 0, 4, 3, 2, 1), name="S")
_KEY = "C"
_METRE = (4, 4)
_COMPASS = {0: (48, 84), 1: (36, 72)}


def _octave_spec():
    return spec_from_block(block={"distance_bars": 4, "interval_semitones": -12},
                           presets_dir=None, voice_count=2, bar_length=Fraction(1),
                           voice_bodies={0: "kb", 1: "kb"}, ground=(1, 4, 5, 1))


def _tonal_spec(*, level, inversion):
    """A 2-voice TONAL spec: voice 0 a non-octave (Stage 3) image, voice 1 the level-0 leader. Tonal,
    because the cell-image fast path folds the anchor into `level` -- exact for the tonal
    (image_position) path, and the mirror flips the contour anchor's sign (the fix under test). A
    `real` map takes the _real_semitones path instead and gates approximately (the shipped octave)."""
    base = _octave_spec()
    v0 = VoiceSpec(voice=0, kind="image", source="dux", rhythm=None,
                   map=TransportMap(delay=Fraction(2), scale=Fraction(1), reverse=False,
                                    level=level, inversion=inversion, axis=1, mode="tonal"))
    v1 = VoiceSpec(voice=1, kind="image", source="dux", rhythm=None,
                   map=TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=False,
                                    level=0, inversion=False, axis=1, mode="tonal"))
    return type(base)(
        generators=base.generators, voices=(v0, v1), time_structure=base.time_structure,
        key_plan="single", harmonic_grid="inferred", close="appended", coda_bars=0,
        presentation="plain", solver=base.solver)


def _ctx(spec, *, body_end=Fraction(12)):
    seats = {v.voice: seat_octave_for(line=_SUBJECT, key=_KEY, level=v.map.level,
                                      band=_COMPASS[v.voice],
                                      centre=(_COMPASS[v.voice][0] + _COMPASS[v.voice][1]) // 2)
             for v in spec.voices}
    return SolveCtx(
        spec=spec, key=_KEY, metre=_METRE, compass=_COMPASS, seats=seats,
        vocab=cell_vocabulary(subject=_SUBJECT), steps=(-2, -1, 1, 2),
        weights=SolverWeights(node_budget=50000, w_clash=1.0, w_arch=0.25, w_fidelity=0.1),
        lookback=Fraction(2), body_end=body_end, node_budget=50000, target_pl=0, arch_span=99,
        spans=key_spans(key_journey=[(1, _KEY)], body_end=body_end, bar_length=Fraction(1)))


# --- leaf modules -----------------------------------------------------------------

def check_cell_vocabulary_count():
    four = WeaveLine((1, 2, 3, 4), (Fraction(1, 4),) * 4, (0, 1, 2, 3), "S")
    assert len(cell_vocabulary(subject=four, min_notes=2)) == 6


def check_placement_order_index_when_no_reverse():
    assert placement_order(spec=_octave_spec(), span_count=4) == (0, 1, 2, 3)


def check_placement_order_outside_in_with_reverse():
    spec = _octave_spec()
    rev = TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=True, level=0,
                       inversion=False, axis=1, mode="tonal")
    spec = type(spec)(
        generators=spec.generators,
        voices=(spec.voices[0], VoiceSpec(voice=1, kind="image", source="dux", rhythm=None,
                                          map=rev)),
        time_structure=spec.time_structure, key_plan="single", harmonic_grid="inferred",
        close="appended", coda_bars=0, presentation="plain", solver=spec.solver)
    assert placement_order(spec=spec, span_count=5) == (0, 4, 1, 3, 2)


def check_candidate_cost_prefers_head_and_low_excursion():
    w = SolverWeights(node_budget=1, w_clash=1.0, w_arch=1.0, w_fidelity=1.0)
    head_near = candidate_cost(weights=w, soft_clashes=0, unisons=0, seat_distance=0, is_head=True)
    tail_far = candidate_cost(weights=w, soft_clashes=0, unisons=0, seat_distance=3, is_head=False)
    assert head_near < tail_far


def _tuples(placed):
    return sorted((p.onset, p.pitch, p.duration, p.voice) for p in placed)


def check_cell_images_matches_full_mint_direct_and_inversion():
    """The fast path (cell_images: mint one appended cell) must equal the whole-generator mint
    (image_notes of the grown line) -- for a DIRECT map and, since the contour anchor's sign flips
    under the mirror, for an INVERSION map. The buggy fast path (a fixed + sign) fails the second."""
    cell = cell_vocabulary(subject=_SUBJECT)[0]
    step = 1
    for spec in (_tonal_spec(level=2, inversion=False), _tonal_spec(level=0, inversion=True),
                 _tonal_spec(level=4, inversion=True)):   # a combined level + inversion map
        ctx = _ctx(spec)
        gen = Generator.opening(_SUBJECT)
        fast = _tuples(cell_images(ctx=ctx, gen=gen, cell=cell, step=step))
        before = set(_tuples(image_notes(ctx=ctx, gen_line=gen.line(), body_end=None)))
        gen.append_cell(cell=cell, step=step)
        appended = sorted(t for t in _tuples(image_notes(ctx=ctx, gen_line=gen.line(),
                                                         body_end=None)) if t not in before)
        inverted = spec.voices[0].map.inversion
        assert appended == fast, f"cell_images != full mint ({'inversion' if inverted else 'direct'})"


def check_generator_append_and_pop_round_trip():
    gen = Generator.opening(_SUBJECT)
    before = gen.line().degrees
    added = gen.append_cell(cell=cell_vocabulary(subject=_SUBJECT)[0], step=1)
    assert len(gen.degrees) > len(before)
    gen.pop(added)
    assert gen.line().degrees == before


def check_admits_octave_subject():
    assert admits(subject=_SUBJECT, spec=_octave_spec(), key=_KEY, metre=_METRE, compass=_COMPASS)


# --- the solver -------------------------------------------------------------------

def check_solver_builds_strict_clean_octave_canon():
    spec = _octave_spec()
    sol = solve(ctx=_ctx(spec), subject=_SUBJECT)
    assert sol is not None
    notes = to_notes(list(sol.placed), _KEY)
    assert gate_faults(notes=notes, metre=_METRE, compass=_COMPASS) == []
    assert derivation_breaches(notes=notes, solution=sol, spec=spec, key=_KEY,
                               bar_length=Fraction(1), body_end=Fraction(12)) == []


def check_solver_deterministic():
    spec = _octave_spec()
    a = solve(ctx=_ctx(spec), subject=_SUBJECT)
    b = solve(ctx=_ctx(spec), subject=_SUBJECT)
    assert [p.pitch for p in a.placed] == [p.pitch for p in b.placed]


def check_solver_refuses_over_constrained_within_budget():
    spec = _octave_spec()
    ctx = _ctx(spec, body_end=Fraction(8))
    tight = type(ctx)(
        spec=ctx.spec, key=ctx.key, metre=ctx.metre, compass={0: (60, 61), 1: (48, 49)},
        seats=ctx.seats, vocab=ctx.vocab, steps=(1,), weights=ctx.weights,
        lookback=ctx.lookback, body_end=ctx.body_end, node_budget=200, target_pl=0, arch_span=99,
        spans=ctx.spans)
    assert solve(ctx=tight, subject=_SUBJECT) is None


def check_arch_span_bounds_the_dux_register():
    """The register arch keeps the composed dux within +-arch_span of its opening -- a solve under a
    tight arch never wanders past it (the too-high-follower root fix, design section 6)."""
    spec = _octave_spec()
    ctx = _ctx(spec, body_end=Fraction(8))
    tight = type(ctx)(
        spec=ctx.spec, key=ctx.key, metre=ctx.metre, compass=ctx.compass, seats=ctx.seats,
        vocab=ctx.vocab, steps=ctx.steps, weights=ctx.weights, lookback=ctx.lookback,
        body_end=ctx.body_end, node_budget=ctx.node_budget, target_pl=0, arch_span=4,
        spans=ctx.spans)
    sol = solve(ctx=tight, subject=_SUBJECT)
    assert sol is not None
    pls = sol.generators["dux"].pitch_levels
    assert max(pls) <= 4 and min(pls) >= -4, f"dux left its +-4 arch: {(min(pls), max(pls))}"
