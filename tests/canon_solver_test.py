"""Stage 2 canon solver and its leaf modules (design section 4, spec sections 5-11): the
cell vocabulary, placement order, cost, the growing generator, draw-time admissibility, and
the solver -- a hand subject solves to a strict, gate-clean octave canon.
"""

import dataclasses
import random
from fractions import Fraction

from canon.canon_admit import refusal
from canon.canon_candidate import SolveCtx, anchor_of, cell_images, image_notes
from canon.canon_cost import candidate_cost
from canon.canon_gate import soft_counts, vertical_window
from canon.canon_generator import Generator
from canon.canon_invariant import derivation_breaches
from canon.canon_order import placement_order
from canon.canon_schedule import SpanSlot, key_spans
from canon.canon_solver import solve
from canon.canon_span_domain import linked
from canon.canon_span_plan import span_schedule
from canon.canon_spec import spec_from_block
from canon.canon_vocab import cell_family, cell_vocabulary
from common.constants import CANON_CELL_FAMILIES
from common.domain import Note
from common.domain_canon import SolverWeights, TransportMap, VoiceSpec
from weave.weave_gate import gate_faults
from weave.weave_line import WeaveLine
from weave.weave_note import to_notes
from weave.weave_place import seat_octave_for

# A one-bar subject with the RHYTHMIC GRAIN a drawn subject has -- 16ths and 8ths, not eight bare
# quarters. The grain is load-bearing since the span schedule landed: a span's domain is the cells
# that fit its budget, so an all-quarter subject can only ever fill a half-bar span with a two-note
# cell, and the search thrashes on a fixture no engine ever sees (design section 11.7).
_SUBJECT = WeaveLine(
    degrees=(1, 2, 3, 4, 5, 4, 3, 2),
    durations=(Fraction(1, 8), Fraction(1, 8), Fraction(1, 16), Fraction(1, 16), Fraction(1, 8),
               Fraction(1, 8), Fraction(1, 8), Fraction(1, 4)),
    pitch_levels=(0, 1, 2, 3, 4, 3, 2, 1), name="S")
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
    `real` map takes the real_semitones path instead and gates approximately (the shipped octave)."""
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
    keys = key_spans(key_journey=[(1, _KEY)], body_end=body_end, bar_length=Fraction(1))
    return SolveCtx(
        spec=spec, key=_KEY, metre=_METRE, compass=_COMPASS, seats=seats,
        vocab=cell_vocabulary(subject=_SUBJECT), steps=(-2, -1, 1, 2),
        weights=SolverWeights(node_budget=50000, w_clash=1.0, w_arch=0.25, w_fidelity=0.1,
                              max_fast_run=0),
        lookback=Fraction(2), body_end=body_end, node_budget=50000, target_pl=0, arch_span=99,
        spans=keys, link_max=Fraction(1, 4), link_steps=(-1, 1),
        schedule=span_schedule(
            keys=keys, opening_end=_SUBJECT.total, body_end=body_end, bar_length=Fraction(1),
            families=CANON_CELL_FAMILIES, rng=random.Random(0)))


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


def check_candidate_cost_prefers_in_family_and_low_excursion():
    w = SolverWeights(node_budget=1, w_clash=1.0, w_arch=1.0, w_fidelity=1.0, max_fast_run=0)
    near = candidate_cost(weights=w, soft_clashes=0, unisons=0, seat_distance=0, in_family=True)
    far = candidate_cost(weights=w, soft_clashes=0, unisons=0, seat_distance=3, in_family=False)
    assert near < far


def check_candidate_cost_weighs_soft_clashes():
    """The Stage-2 engine passed `soft_clashes=0` at its only call site, so w_clash -- the LARGEST
    weight -- multiplied zero and ordered nothing (design section 11.7). A clash must cost."""
    w = SolverWeights(node_budget=1, w_clash=1.0, w_arch=0.25, w_fidelity=0.1, max_fast_run=0)
    clean = candidate_cost(weights=w, soft_clashes=0, unisons=0, seat_distance=0, in_family=True)
    rubbed = candidate_cost(weights=w, soft_clashes=2, unisons=1, seat_distance=0, in_family=True)
    assert rubbed > clean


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
        fast = _tuples(cell_images(ctx=ctx, anchor=anchor_of(gen), cell=cell, step=step))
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


_CENTRES = {v: (_COMPASS[v][0] + _COMPASS[v][1]) // 2 for v in _COMPASS}


def check_admits_octave_subject():
    assert refusal(subject=_SUBJECT, spec=_octave_spec(), key=_KEY, metre=_METRE,
                   compass=_COMPASS, centres=_CENTRES) is None


def check_refuses_a_subject_wider_than_the_compass_and_says_so():
    """The fixture the seat gate must REJECT: a four-octave line seats in no octave of a
    36-semitone band, and the refusal must name the SEAT -- not the clash it never reached."""
    wide = WeaveLine(degrees=(1, 1, 1, 1, 1), durations=(Fraction(1, 4),) * 5,
                     pitch_levels=(0, 7, 14, 21, 28), name="S")
    reason = refusal(subject=wide, spec=_octave_spec(), key=_KEY, metre=_METRE,
                     compass=_COMPASS, centres=_CENTRES)
    assert reason is not None and reason.startswith("no seat"), reason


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
    tight = dataclasses.replace(
        ctx, compass={0: (60, 61), 1: (48, 49)}, steps=(1,), node_budget=200, arch_span=99)
    assert solve(ctx=tight, subject=_SUBJECT) is None


def check_arch_span_bounds_the_dux_register():
    """The register arch keeps the composed dux within +-arch_span of its opening -- a solve under a
    tight arch never wanders past it (the too-high-follower root fix, design section 6)."""
    spec = _octave_spec()
    ctx = _ctx(spec, body_end=Fraction(8))
    tight = dataclasses.replace(ctx, target_pl=0, arch_span=4)
    sol = solve(ctx=tight, subject=_SUBJECT)
    assert sol is not None
    pls = sol.generators["dux"].pitch_levels
    assert max(pls) <= 4 and min(pls) >= -4, f"dux left its +-4 arch: {(min(pls), max(pls))}"


# --- the span schedule and its cells (design section 11.7: the deferral that made the rut) -------

def check_span_schedule_tiles_the_body_after_the_opening():
    keys = key_spans(key_journey=[(1, _KEY)], body_end=Fraction(12), bar_length=Fraction(1))
    spans = span_schedule(keys=keys, opening_end=Fraction(2), body_end=Fraction(12),
                          bar_length=Fraction(1), families=CANON_CELL_FAMILIES,
                          rng=random.Random(0))
    assert spans[0].start == Fraction(2) and spans[-1].end == Fraction(12)
    for a, b in zip(spans, spans[1:]):
        assert a.end == b.start, f"the schedule leaves a gap at {a.end}..{b.start}"
    assert all(s.end > s.start for s in spans)


def check_span_schedule_is_deterministic_per_seed():
    """The draw and the render each build the schedule from the brief's seed; a schedule that
    differed between them would make the pair that solved at the draw fail at render."""
    keys = key_spans(key_journey=[(1, _KEY)], body_end=Fraction(12), bar_length=Fraction(1))
    args = dict(keys=keys, opening_end=Fraction(2), body_end=Fraction(12),
                bar_length=Fraction(1), families=CANON_CELL_FAMILIES)
    assert (span_schedule(**args, rng=random.Random(7))
            == span_schedule(**args, rng=random.Random(7)))


def check_span_schedule_refuses_an_opening_that_fills_the_body():
    """A subject as long as the body leaves no continuation to schedule -- refuse, never tile
    nothing (L021: the message names the fix)."""
    keys = key_spans(key_journey=[(1, _KEY)], body_end=Fraction(4), bar_length=Fraction(1))
    try:  # lawcheck: L001 an assert is the refusal under test; catching it IS the fixture
        span_schedule(keys=keys, opening_end=Fraction(4), body_end=Fraction(4),
                      bar_length=Fraction(1), families=CANON_CELL_FAMILIES, rng=random.Random(0))
    except AssertionError:
        return
    assert False, "a body with no room after the opening must refuse"


def check_span_schedule_refuses_an_empty_family_distribution():
    keys = key_spans(key_journey=[(1, _KEY)], body_end=Fraction(12), bar_length=Fraction(1))
    try:  # lawcheck: L001 an assert is the refusal under test; catching it IS the fixture
        span_schedule(keys=keys, opening_end=Fraction(2), body_end=Fraction(12),
                      bar_length=Fraction(1), families=(), rng=random.Random(0))
    except AssertionError:
        return
    assert False, "an empty family distribution must refuse"


def check_cell_family_reads_the_slice_name():
    assert cell_family("S[0:4]") == "head"
    assert cell_family("S[3:8]") == "tail"
    assert cell_family("CS1[0:4]") == "cs"      # a CS slice is cs even when it opens its line
    assert cell_family("CS2[2:5]") == "cs"


def check_cell_vocabulary_takes_countersubject_extras():
    """Design section 8's cells are slices of the subject AND its countersubjects; the Stage-2
    engine never passed `extras`, so every cell shared one contour and one rhythm (11.7)."""
    four = WeaveLine((1, 2, 3, 4), (Fraction(1, 4),) * 4, (0, 1, 2, 3), "S")
    cs = WeaveLine((5, 4, 3), (Fraction(1, 2),) * 3, (0, -1, -2), "CS1")   # a line opens on 0
    vocab = cell_vocabulary(subject=four, extras=(cs,), min_notes=2)
    assert len(vocab) == 6 + 3                       # 4-note line: 6 slices; 3-note line: 3
    assert {cell_family(c.name) for c in vocab} == {"head", "tail", "cs"}


def check_linked_pads_the_cell_by_one_step_note():
    cell = cell_vocabulary(subject=_SUBJECT)[0]
    out = linked(cell=cell, step=1, pad=Fraction(1, 4))
    assert out.total == cell.total + Fraction(1, 4)
    assert len(out.degrees) == len(cell.degrees) + 1
    assert out.pitch_levels[-1] == cell.pitch_levels[-1] + 1   # a STEP, never a leap
    down = linked(cell=cell, step=-1, pad=Fraction(1, 4))
    assert down.pitch_levels[-1] == cell.pitch_levels[-1] - 1


def check_soft_counts_sees_a_rub_and_a_unison_and_spares_a_consonance():
    """The soft counts the cost weighs (spec section 9): a second is a rub, a same-pitch vertical
    in another voice is a unison, a third is neither."""
    def note(pitch, voice):
        return Note(pitch=pitch, onset=Fraction(0), duration=Fraction(1, 4), voice=voice,
                    degree=1, local_key=_KEY)
    def counts(fixed):
        return soft_counts(candidate=[note(60, 0)], window=vertical_window(fixed), metre=_METRE)
    assert counts([note(62, 1)]) == (1, 0)
    assert counts([note(60, 1)]) == (0, 1)
    assert counts([note(64, 1)]) == (0, 0)


def check_the_indexed_window_finds_a_long_note_that_opened_long_before():
    """The bisect's lower bracket (canon_breathing P3b). Ordering by onset makes the UPPER bound
    exact, but a note may open far earlier and still be sounding -- so the scan starts at
    `start - longest`, never at `start`. A held note that opened four bars ago and a note that
    ended before the query are the two sides this must get right, or the solve's soft counts change
    and the canon changes with them."""
    from canon.canon_gate import sounding_in_window, sounding_within
    held = Note(pitch=60, onset=Fraction(0), duration=Fraction(4), voice=1, degree=1,
                local_key=_KEY)
    gone = Note(pitch=62, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=2,
                local_key=_KEY)
    later = Note(pitch=64, onset=Fraction(9), duration=Fraction(1, 4), voice=1, degree=3,
                 local_key=_KEY)
    fixed = [held, gone, later]
    start, end = Fraction(3), Fraction(4)
    got = sounding_in_window(window=vertical_window(fixed), start=start, end=end)
    assert got == [held], f"the held note must survive the bracket and the others must not: {got}"
    # The indexed answer is the plain scan's answer, over every window the solve can ask for.
    for lo in range(0, 10):
        for span in (Fraction(1, 4), Fraction(1), Fraction(3)):
            a = sounding_within(notes=fixed, start=Fraction(lo), end=Fraction(lo) + span)
            b = sounding_in_window(window=vertical_window(fixed), start=Fraction(lo),
                                   end=Fraction(lo) + span)
            assert sorted(a, key=lambda n: n.pitch) == sorted(b, key=lambda n: n.pitch), (
                f"indexed and scanned disagree at [{lo}, {lo + span}): {a} vs {b}")


def check_span_family_changes_which_cell_is_cheapest():
    """The mechanism that breaks the limit cycle (design section 11.7): the SAME generator state at
    two spans of different family must order its candidates differently. Without the schedule the
    cost read one integer, so identical state gave an identical choice -- forever."""
    from canon.canon_span_domain import span_candidates
    ctx = _ctx(_octave_spec())
    gen = Generator.opening(_SUBJECT)
    fixed = image_notes(ctx=ctx, gen_line=gen.line(), body_end=None)
    span = ctx.schedule[0]
    best = {}
    for family in ("head", "tail"):
        cheapest = next(span_candidates(ctx=ctx, gen=gen,
                                        span=dataclasses.replace(span, family=family),
                                        fixed=fixed), None)
        assert cheapest is not None, f"no candidate fills the first span for family {family}"
        best[family] = cell_family(cheapest[1].name)
    assert best["head"] != best["tail"], f"the drawn family did not change the choice: {best}"
