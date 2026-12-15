# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The metric class PRICED in the frozen-subject countersubject fill (M3c.2, operator ruling 2026-10-02).

Falsifiers: the per-pair predicate is the checker's class read for a frozen subject over its countersubject, home or
octave-inverted (must REJECT a static subject, contrary fifths, unequal classes, a third; must ACCEPT a similar fifth,
contrary octaves, a similar fourth -- the inverted arrangement's fifth); the grid is the beat and first-subdivision
grid; and the lexicographic solve is DECLINE-ONLY -- never more members than the plain solve, the plain solve kept
byte for byte where it has none -- and it actually removes members somewhere (else the fixture proves nothing).
"""
import random
from fractions import Fraction

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.frame import MODE_OCTAVE
from counterpoint.geometry import cell_geometry
from counterpoint.law_metric_class import class_count, grid_pairs, is_member
from counterpoint.law_off_chord import pair_off_chord
from counterpoint.solve_complex import solve_frozen_subject
from tests.counterpoint.solve_complex_test import _frame, _frozen_subject


def check_the_predicate_reads_the_class_for_a_frozen_subject() -> None:
    """ACCEPT similar fifths, contrary octaves and similar fourths (the octave-inverted fifths)."""
    assert is_member(a1=67, b1=60, a2=69, b2=62), "similar fifths G/C -> A/D"
    assert is_member(a1=72, b1=60, a2=74, b2=50), "contrary octaves C/C -> D/D"
    assert is_member(a1=65, b1=60, a2=67, b2=62), "similar fourths F/C -> G/D: fifths with the CS above"


def check_the_predicate_rejects_what_the_class_leaves_out() -> None:
    """REJECT a static subject pitch class, contrary fifths, a change of interval class, and imperfect intervals."""
    assert not is_member(a1=67, b1=60, a2=79, b2=72), "the subject keeps its pitch class (an octave leap)"
    assert not is_member(a1=67, b1=60, a2=69, b2=50), "contrary fifths are not in the class"
    assert not is_member(a1=67, b1=60, a2=69, b2=60), "a fifth to a sixth"
    assert not is_member(a1=64, b1=60, a2=65, b2=62), "similar thirds"


def check_the_grid_is_the_beat_and_first_subdivision() -> None:
    """A 4/4 bar on sixteenth cells: three beat pairs and seven eighth pairs, consecutive points only."""
    geom = cell_geometry(_frame(MODE_OCTAVE))
    assert geom.unit == Fraction(1, 16), "fixture: the frame's grid unit is the sixteenth"
    pairs = grid_pairs(geom=geom, metre=(4, 4))
    assert {(0, 4), (4, 8), (8, 12)} <= set(pairs), pairs
    assert {(c, c + 2) for c in range(0, 14, 2)} <= set(pairs), pairs
    assert len(pairs) == 10, pairs
    assert (0, 8) not in pairs, "a pair two beats apart is not a grid pair"


def _count(pair) -> int:
    geom = cell_geometry(pair.frame)
    midi = [[0] * geom.n_cells for _v in pair.voices]
    for v, line in enumerate(pair.voices):
        for onset, dur, m in zip(line.onsets, line.durations, line.midis):
            for c in range(int(onset / geom.unit), int((onset + dur) / geom.unit)):
                midi[v][c] = m
    return class_count(midi=midi, geom=geom, metre=pair.frame.metre)


def _shadows(pair) -> int:
    """The pair's shadows (law_shadow): an attack of either voice on the octave class, at merged onsets."""
    a, b = (dict(zip(line.onsets, line.midis)) for line in pair.voices[:2])
    return sum(1 for at in sorted(set(a) | set(b))
               if (a[max(o for o in a if o <= at)] - b[max(o for o in b if o <= at)]) % 12 == 0)


def check_the_priced_solve_is_decline_only_and_removes_members() -> None:
    """Draw for draw (one rng stream each), the priced fill never carries more members than the plain fill, keeps the
    plain countersubject byte for byte where the plain one carries none, and removes members in at least one draw."""
    _subject, frozen = _frozen_subject()
    # Seed 2: since the solver's 2026-10 changes seed 1's six plain draws carry no member, which proves nothing (the
    # last assert); seed 2's second draw carries one (re-picked 2026-10-11, the test's own instruction).
    runs = {priced: solve_frozen_subject(frame=_frame(MODE_OCTAVE), subject=frozen, rng=random.Random(2), limit=6,
                                         restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_class=priced)
            for priced in (False, True)}
    assert len(runs[False]) == len(runs[True]), "the same draws are feasible priced or not (the plain solve leads)"
    removed: int = 0
    for plain, priced in zip(runs[False], runs[True]):
        before, after = _count(plain), _count(priced)
        assert after <= before, f"the priced solve ADDED members: {before} -> {after}"
        # Shadowing (law_shadow, 2026-10-03) and off-chord strikes (law_off_chord, 2026-12-15) are priced after the class.
        if before == 0 and _shadows(plain) == 0 and pair_off_chord(plain, 1) == 0:
            assert priced.voices[1].midis == plain.voices[1].midis, "a countersubject no family prices moved"
        removed += before - after
    assert removed > 0, "no draw carried a member the price removed: the fixture proves nothing -- pick another seed"
