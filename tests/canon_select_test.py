"""Draw-time selection (canon.canon_select): the corpus bands a drawn canon subject is ranked by.

Every band here is MINED (data/mined/_corpus/canon_register.yaml, tools/research/mine_canon_register.py),
so these fixtures pin the BEHAVIOUR of the criterion, never the numbers: each one builds its own
`RegisterBands` rather than reading the file, and the two that do read it assert only that it
parses and that a malformed one is refused. Falsifiable: every predicate ships the input it must
reject. Pure -- no solve, no compose.
"""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from canon.canon_image import image_midis
from canon.canon_select import (
    _IDENTITY, BANDS_PATH, RegisterBands, in_gap_band, in_pace_band, in_shape_band, load_bands,
    rank_key, shape_offset)
from common.domain_canon import (
    CanonPhrasing, CanonSpec, GeneratorSpec, SolverWeights, TimeStructure, TransportMap, VoiceSpec)
from weave.weave_line import WeaveLine

_KEY = "C"
# A band with the shape of the mined one, authored here so a re-mine cannot silently change what
# these fixtures assert. The mined values are asserted to PARSE, below, and nowhere else.
_BANDS = RegisterBands(shape_abs=(1, 7), gap_error=(-2, 2),
                       pace=(Fraction(1, 16), Fraction(1, 8)))


def _line(*levels: int) -> WeaveLine:
    """A subject whose only content is its contour: `pitch_levels` against its opening degree.

    `WeaveLine` requires the degree to agree with the pitch level mod 7 (they are the same diatonic
    fact stated twice), so the degrees are derived from the levels rather than authored beside
    them -- a fixture that states them independently is a fixture that can disagree with itself."""
    return WeaveLine(tuple((lv % 7) + 1 for lv in levels),
                     tuple(Fraction(1, 4) for _ in levels), tuple(levels), "S", None)


def _map(*, level: int, inversion: bool = False) -> TransportMap:
    return TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=False, level=level,
                        inversion=inversion, axis=1, mode="tonal")


def _spec(*maps: TransportMap) -> CanonSpec:
    return CanonSpec(
        generators=(GeneratorSpec(id="dux", material="subject", cantus=None, span="body"),),
        voices=tuple(VoiceSpec(voice=v, kind="image", source="dux", map=m)
                     for v, m in enumerate(maps)),
        time_structure=TimeStructure(mode="open", cycle_bars=0, step_semitones=0, cycles=1,
                                     body_cycles=4, sections=1, exchange=()),
        key_plan="single", harmonic_grid="inferred", close="appended", coda_bars=0,
        presentation="plain",
        solver=SolverWeights(node_budget=2000, w_clash=1.0, w_arch=0.25, w_fidelity=0.1,
                             max_fast_run=4))


# --- the shape statistic -------------------------------------------------------------------

def check_shape_offset_is_seat_invariant():
    # `_PROBE_OCTAVE` is a scaffold, not a register decision, and this is why: a seat octave adds
    # seven diatonic positions to every note, hence twelve semitones to every pitch, which cancels
    # in `median - opening`. If it ever stopped cancelling, the module would be reading the line at
    # an arbitrary register and calling the result a property of the subject.
    line = _line(0, 2, 3, 2, 4)
    offsets = []
    for octave in (3, 5, 7):
        midis = image_midis(line=line, key=_KEY, seat_octave=octave, m=_IDENTITY)
        offsets.append(sorted(midis)[len(midis) // 2] - midis[0])
    assert len(set(offsets)) == 1, (
        f"median - opening must not depend on the seat octave, got {offsets} at octaves 3/5/7")
    assert shape_offset(line=line, key=_KEY) == offsets[0], (
        f"shape_offset reads that same statistic, got {shape_offset(line=line, key=_KEY)}")


def check_shape_band_rejects_a_subject_that_never_leaves_its_opening():
    # THE fixture this criterion exists for. A subject whose median IS its opening hovers on its
    # first note; Bach writes one in fifteen and the composed draw writes nearly half.
    line = _line(0, 1, 0, -1, 0)
    assert shape_offset(line=line, key=_KEY) == 0, "fixture must have median == opening"
    assert not in_shape_band(line=line, key=_KEY, bands=_BANDS), (
        "a zero median offset is the degenerate cluster and must not rank in band")


def check_shape_band_rejects_a_subject_that_wanders_past_the_corpus():
    # The far side of the same band: no canon subject Bach wrote puts its median an octave from
    # its opening, so a criterion that only rejected zero would be a floor, not a band.
    line = _line(0, 6, 7, 8, 9)
    assert shape_offset(line=line, key=_KEY) > _BANDS.shape_abs[1], "fixture must exceed the band"
    assert not in_shape_band(line=line, key=_KEY, bands=_BANDS)


def check_shape_band_admits_a_subject_that_goes_somewhere():
    line = _line(0, 1, 2, 2, 3)
    assert in_shape_band(line=line, key=_KEY, bands=_BANDS), (
        f"a median {shape_offset(line=line, key=_KEY)} semitones off the opening is in band")


# --- the direct-pair gap guard -------------------------------------------------------------

def check_gap_band_admits_a_direct_pair_seated_at_its_own_interval():
    spec = _spec(_map(level=0), _map(level=-7))
    assert in_gap_band(line=_line(0, 2, 4, 2, 0), key=_KEY, spec=spec, bands=_BANDS,
                       seats={0: 5, 1: 5}), "one seat octave apart in level IS the octave gap"


def check_gap_band_rejects_a_direct_pair_seated_a_register_off():
    # The gross failure this guards: the two seats split, so a canon sounds at an interval its own
    # maps do not name -- the probe's "canon at the third" whose follower sat a minor sixth BELOW
    # its leader. Selection cannot repair it, so it must be ranked last.
    spec = _spec(_map(level=0), _map(level=-7))
    assert not in_gap_band(line=_line(0, 2, 4, 2, 0), key=_KEY, spec=spec, bands=_BANDS,
                           seats={0: 4, 1: 5}), (
        "a split seat puts the realised gap a whole octave off the interval and must be refused")


def check_gap_band_does_not_judge_an_inverted_image():
    # The corpus recorded `target: none` for inverted canons -- gap = axis - 2*median(leader), so a
    # PITCH sets the register and Bach's eight scatter across 27 semitones. Judging one here would
    # invent exactly the number this module exists to stop selecting toward.
    spec = _spec(_map(level=4, inversion=True), _map(level=0))
    for seats in ({0: 5, 1: 5}, {0: 4, 1: 6}, {0: 7, 1: 3}):
        assert in_gap_band(line=_line(0, 2, 4, 2, 0), key=_KEY, spec=spec, bands=_BANDS,
                           seats=seats), (
            f"an inverted preset has under two direct images, so the gap term must not fire, "
            f"but it refused seats {seats}")


# --- the rank key --------------------------------------------------------------------------

def check_rank_orders_shape_above_gap_and_keeps_draw_order_on_a_tie():
    spec = _spec(_map(level=0), _map(level=-7))
    seats = {0: 5, 1: 5}
    goes = _line(0, 1, 2, 2, 3)          # in the shape band
    hovers = _line(0, 1, 0, -1, 0)       # the degenerate cluster
    keys = [rank_key(line=ln, key=_KEY, spec=spec, bands=_BANDS, seats=seats)
            for ln in (hovers, goes)]
    assert keys[1] > keys[0], f"a subject that leaves its opening outranks one that does not: {keys}"
    drawn = [("a", hovers), ("b", hovers), ("c", hovers)]
    ordered = sorted(drawn, reverse=True,
                     key=lambda c: rank_key(line=c[1], key=_KEY, spec=spec, bands=_BANDS,
                                            seats=seats))
    assert [name for name, _ in ordered] == ["a", "b", "c"], (
        "equal ranks must keep the draw's own attempt order, or the draw stops being deterministic")


# --- the mined file ------------------------------------------------------------------------

def check_mined_bands_parse():
    bands = load_bands()
    assert bands.shape_abs[0] >= 1, (
        f"the shape band's floor must exclude zero -- that IS the criterion -- got {bands.shape_abs}")
    assert bands.gap_error[0] <= 0 <= bands.gap_error[1], (
        f"Bach's own gap residue must contain zero, got {bands.gap_error}")
    assert 0 < bands.pace[0] <= bands.pace[1], f"the pace band must run low-to-high: {bands.pace}"


# --- the pace term (canon_engine.md section 11.14) -------------------------------------------

def _paced(*durations: Fraction) -> WeaveLine:
    levels = tuple(range(len(durations)))
    return WeaveLine(tuple((lv % 7) + 1 for lv in levels), durations, levels, "S", None)


def check_pace_band_admits_bachs_pace_and_refuses_a_quarter_note_subject():
    q, e, s = Fraction(1, 4), Fraction(1, 8), Fraction(1, 16)
    assert in_pace_band(line=_paced(e, e, s, s, q, e), bands=_BANDS)
    # canon_017's subject: eight notes, median a quarter -- the pace this term exists to outrank.
    assert not in_pace_band(line=_paced(q, q, q, q, e, e, q, Fraction(3, 8)), bands=_BANDS), (
        "a subject moving in quarters is slower than every quartile of Bach's canon leaders")


def check_pace_ranks_only_a_phrased_canon():
    spec = _spec(_map(level=4, inversion=True), _map(level=0))
    phrased = replace(spec, phrasing=CanonPhrasing(
        phrase_bars=6, stable_degrees=(1, 3, 5), cadence_hold=Fraction(1, 2), entry_reach=2,
        register_home=0, register_away=2, register_climax=4))
    seats = {0: 5, 1: 5}
    quick = _paced(*(Fraction(1, 8),) * 6)
    slow = _paced(*(Fraction(1, 4),) * 6)
    keys = [rank_key(line=ln, key=_KEY, spec=phrased, bands=_BANDS, seats=seats)
            for ln in (slow, quick)]
    assert keys[1] > keys[0], f"a phrased canon must rank Bach's pace first: {keys}"
    flat = [rank_key(line=ln, key=_KEY, spec=spec, bands=_BANDS, seats=seats)[2]
            for ln in (slow, quick)]
    assert flat == [0, 0], f"an unphrased preset must not be reordered by pace: {flat}"


def check_load_bands_refuses_a_malformed_file(tmp_path: Path):
    bad = tmp_path / "canon_register.yaml"
    bad.write_text("subject_median_offset: {abs_band: [7, 1]}\ndirect: {gap_error: {min: 0}}\n",
                   encoding="utf-8")
    with pytest.raises(AssertionError):
        load_bands(bad)


def check_load_bands_refuses_a_missing_file(tmp_path: Path):
    with pytest.raises(AssertionError):
        load_bands(tmp_path / "absent.yaml")
    assert BANDS_PATH.is_file(), f"the real mined bands must exist at {BANDS_PATH}"
