"""The draw machinery that stayed live (planner_authority_specs.md S6.3, S6.4, S6.7 and S9's
pure half; fixtures S14.3).

The per-slice planner-axis artefact, its parser, the drawn rates, the metre-conditioned blend
and the curve walk were refused 2026-09-15 with the rhythm plan (planner_authority_rejected.md
S9), and their fixtures went with them. What remains is read by the quality draw and the
register frame: the bounded simplex, the quote-gated hull blend, the RNG streams, and the
distribution check's arithmetic.

One file, as S14.3 names it. A test module is a flat list of independent fixtures, so its
layout follows what it tests and never a statement count (M008 exempts test code,
operator ruling 2026-08-06). Nothing here reads the corpus: every value is chosen to make one
property falsifiable, never to resemble real Bach.
"""
import random

import pytest

from axis_draw.axis_artefact import AxisDecl, CorpusStampFields, MovementRow, PlannerAxes
from axis_draw.axis_distribution import ks_two_sample_exceeds, spread_is_acceptable
from axis_draw.axis_hull import _uniform_simplex, blend_vectors, simplex_weights
from axis_draw.axis_streams import axis_rng
from common.constants import AXIS_SALTS
from common.constants import REG_FRAME_SALT_BASES, REG_VOICE_SALT_STRIDE
from common.constants_planner_axes import PER_PART_SALT_BASES
from common import constants_cadence, constants_form

# Every existing public non-axis salt. The distinctness fixture asserts against the tree, never
# against a doc's enumeration -- a fixture that reads a list inherits that list's staleness.
# The non-axis salts, IMPORTED rather than re-typed: a hand list drifts (it already omitted 421,
# 431, 433 and 443 before fingerprints W1 added 457/461/463/479 to the same module). `type(v) is
# int`, never isinstance: a SEED_FORM_VARIES_* knob is a bool, isinstance(False, int) is True,
# and a False knob would read as a salt of 0 (two of them as a collision).
_EXISTING_SALTS: tuple[int, ...] = tuple(
    value for name, value in sorted(vars(constants_form).items()) + sorted(vars(constants_cadence).items())
    if name.startswith("SEED_") and type(value) is int)
_MIN_AXIS_SALT: int = 601

_AXES: tuple[AxisDecl, ...] = (
    AxisDecl(name="upper", kind="probability", draw="blend", condition="", lo=0.0, hi=1.0),
    AxisDecl(name="lower", kind="probability", draw="blend", condition="", lo=0.0, hi=1.0),
    AxisDecl(name="ratio", kind="scalar", draw="fixed", condition="", lo=2.27, hi=2.27),
)


def _row(*, movement_id: int, work: str, upper: float = 0.60) -> MovementRow:
    """One movement's vector: two blendable shares and one fixed column."""
    return MovementRow(movement_id=movement_id, work=work, metre=(4, 4),
                       vector=(upper, 1.0 - upper, 2.27))


def _axes(*, rows: tuple[MovementRow, ...]) -> PlannerAxes:
    return PlannerAxes(
        slice_name="testslice", population=len(rows),
        corpus=CorpusStampFields(schema="canonical", db_label="canonical.db",
                                 derivations=("load@2.0.0@2026-08-03T17:58:17",)),
        axes=_AXES, movements=rows)


# ---- the simplex ------------------------------------------------------------

def check_simplex_weights_sum_to_one_and_respect_the_bound() -> None:
    rng = random.Random(1000)
    for _ in range(1000):
        w = simplex_weights(rng=rng, k=3, max_weight=0.5)
        assert len(w) == 3 and abs(sum(w) - 1.0) < 1e-9 and max(w) <= 0.5, w


def check_simplex_weights_reject_an_unsatisfiable_bound() -> None:
    """1/3 > 0.30, so no weight vector exists."""
    with pytest.raises(AssertionError):
        simplex_weights(rng=random.Random(1), k=3, max_weight=0.30)


def check_the_bound_moves_the_expected_maximum_off_the_vertex() -> None:
    """R4e's "away from the vertices", made measurable rather than asserted."""
    rng = random.Random(1000)
    unbounded = [max(_uniform_simplex(rng=rng, k=3)) for _ in range(2000)]
    assert abs(sum(unbounded) / 2000 - 11 / 18) < 0.03, sum(unbounded) / 2000
    bounded = [max(simplex_weights(rng=rng, k=3, max_weight=0.5)) for _ in range(2000)]
    assert abs(sum(bounded) / 2000 - 4 / 9) < 0.02, sum(bounded) / 2000


# ---- the blend --------------------------------------------------------------

def check_a_blend_never_draws_three_movements_of_one_work() -> None:
    """14 of 16 rows share one work; every returned triple must still span two (S6.7)."""
    skewed = tuple([_row(movement_id=i, work="BWV846") for i in range(14)]
                   + [_row(movement_id=14, work="BWV847"), _row(movement_id=15, work="BWV848")])
    axes = _axes(rows=skewed)
    for seed in range(1000, 2000):
        _vector, drawn, _weights = blend_vectors(rng=axis_rng(seed=seed, salt=631), axes=axes)
        assert len({r.work for r in drawn}) >= 2, (seed, [r.work for r in drawn])


# ---- the streams ------------------------------------------------------------

def check_every_axis_salt_is_distinct() -> None:
    """Nothing in the tree guaranteed salt distinctness before this: no registry, no
    enum, no fixture."""
    assert len(set(AXIS_SALTS)) == len(AXIS_SALTS), AXIS_SALTS
    assert not set(AXIS_SALTS) & set(_EXISTING_SALTS), (
        sorted(set(AXIS_SALTS) & set(_EXISTING_SALTS)))
    assert min(AXIS_SALTS) >= _MIN_AXIS_SALT, (
        f"an axis salt below {_MIN_AXIS_SALT} risks coinciding with the brief resolver's "
        f"unsalted Random(seed) / Random(seed + 1) base streams")


def _salts_of(namespace: dict[str, object]) -> tuple[int, ...]:
    """The SEED_* integer salts of one namespace, bools excluded (see _EXISTING_SALTS)."""
    return tuple(v for n, v in sorted(namespace.items())
                 if n.startswith("SEED_") and type(v) is int)


def _collisions(salts: tuple[int, ...]) -> list[int]:
    """Every salt value held by more than one name."""
    return sorted({s for s in salts if salts.count(s) > 1})


def check_every_non_axis_salt_is_distinct() -> None:
    """Two SEED_* salts equal within one piece read the identical stream, so their two axes
    move together (constants_form's salt note). Read off the tree, never a doc list."""
    salts = _salts_of(vars(constants_form)) + _salts_of(vars(constants_cadence))
    assert salts == _EXISTING_SALTS
    assert not _collisions(salts), f"non-axis SEED_* salts collide: {_collisions(salts)}"


def check_the_distinct_salt_check_rejects_a_collision() -> None:
    """The must-reject half: a duplicated salt is caught, and two bool knobs are NOT read as
    two salts of 0 (isinstance would have admitted them and reported a false collision)."""
    fake: dict[str, object] = {"SEED_A_SALT": 457, "SEED_B_SALT": 457,
                               "SEED_FORM_VARIES_X": False, "SEED_FORM_VARIES_Y": False}
    assert _collisions(_salts_of(fake)) == [457]
    assert not _collisions(_salts_of({"SEED_FORM_VARIES_X": False, "SEED_FORM_VARIES_Y": False}))


def check_register_frame_salts_are_distinct_under_voice_offset() -> None:
    """The per-part salts (the register frame's and the part home draw's) base+REG_VOICE_SALT_STRIDE*voice over
    voices 0..3 must stay distinct AND disjoint from every existing stream -- axis_rng is Random(seed+salt), so an
    equal derived salt is an IDENTICAL stream (register_authority_specs.md S4.2's DEFECT: the
    first bases 659/661/... collided under +2*voice). Derived FROM the constants module, never a
    doc list (this fixture's own rule)."""
    assert set(REG_FRAME_SALT_BASES) < set(PER_PART_SALT_BASES), PER_PART_SALT_BASES
    derived = [base + REG_VOICE_SALT_STRIDE * voice
               for base in PER_PART_SALT_BASES for voice in range(4)]
    assert len(set(derived)) == len(derived), (
        f"per-part salts collide under +{REG_VOICE_SALT_STRIDE}*voice: {sorted(derived)}")
    assert not set(derived) & set(AXIS_SALTS) - set(PER_PART_SALT_BASES), (
        "a derived register salt aliases another axis stream")
    assert not set(derived) & set(_EXISTING_SALTS), "a derived register salt hits a base stream"
    assert min(derived) >= _MIN_AXIS_SALT, derived


def check_axis_rng_is_the_canonical_construction() -> None:
    assert axis_rng(seed=1000, salt=601).random() == random.Random(1601).random()


# ---- S9's pure half ---------------------------------------------------------

def check_distribution_check_rejects_a_scalar_model() -> None:
    """S9's E007 reject fixture. A scalar model emits N identical values at the corpus
    mean: the sd ratio is 0.0, far below the floor, and KS sees the whole corpus CDF."""
    corpus = tuple(i / 100.0 for i in range(20, 96))
    mean = sum(corpus) / len(corpus)
    scalar = tuple([mean] * 60)
    assert ks_two_sample_exceeds(a=scalar, b=corpus)
    assert not spread_is_acceptable(drawn=scalar, corpus=corpus)


def check_distribution_check_accepts_a_sample_from_the_same_law() -> None:
    """The other half of E007: a checker that rejects everything proves nothing either."""
    rng = random.Random(1000)
    corpus = tuple(rng.gauss(0.6, 0.24) for _ in range(239))
    drawn = tuple(rng.gauss(0.6, 0.24) for _ in range(60))
    assert not ks_two_sample_exceeds(a=drawn, b=corpus)
    assert spread_is_acceptable(drawn=drawn, corpus=corpus)
