"""Point-set pattern discovery for the chord-placement study (W4-01; `analysis.pattern`): onsets and points, exact
seeds by SIA / SIATEC, fuzzy occurrences by partial matching, and the chord agreement across occurrences -- on
hand-built note lists and point sets. Must-reject first: a translation never moves a pattern to the other staff, an
occurrence matching under theta of its shape is not one, a movement whose labels start late is refused."""
from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest

from analysis.pattern.pattern_agree import aligned, agreement, predictions
from analysis.pattern.pattern_partial import occurrences
from analysis.pattern.pattern_points import LOWER, UPPER, level, onsets, points
from analysis.pattern.pattern_sia import cover, seeds, sia

_C_MAJOR = [(0, 0, False)]
_E: int = 720                                   # an 8th, in ticks (ppq 1440)


def _note(staff: int, tick: int, midi: int, release: int | None = None) -> tuple:
    return (staff, tick, tick + _E if release is None else release, midi, tick // (3 * _E) + 1,
            Fraction(tick % (3 * _E), _E) + 1)


# --- onsets and points --------------------------------------------------------------------------------------------

def check_a_chromatic_pitch_takes_the_step_below_and_is_flagged() -> None:
    assert level(midi=60, key_pc=0, minor=False) == (28, False)            # C4: 4 octaves of 7 steps
    assert level(midi=61, key_pc=0, minor=False) == (28, True)             # C#4 reads as C, flagged
    assert level(midi=68, key_pc=9, minor=True) == (27, True)              # G#4 in A minor reads as G, flagged
    assert level(midi=67, key_pc=9, minor=True) == (27, False)


def check_an_onset_holds_every_distinct_pitch_and_its_staff_s_line() -> None:
    """The upper staff's line is its top, the lower's its bottom; a same-pitch duplicate collapses (its longest
    release kept), a zero-gate row is dropped; a chord is >= 2 distinct pitches, lockstep when they release together."""
    notes = [_note(UPPER, 0, 72), _note(UPPER, 0, 76), _note(UPPER, 0, 76, release=2 * _E), _note(UPPER, 0, 79, 0),
             _note(LOWER, 0, 48), _note(LOWER, 0, 55)]
    up, low = onsets(notes=notes, keys=_C_MAJOR)
    assert (up.pitches, up.line, up.chord, up.lockstep) == ((72, 76), 76, True, False)
    assert (low.pitches, low.line, low.lockstep) == ((48, 55), 48, True)
    assert points((up, low)).tolist() == [[0, UPPER, 37], [0, LOWER, 21]]


def check_the_key_in_force_is_the_experts_last_label() -> None:
    """G4 is step 4 of C major and step 0 of G major: the level follows the local key from its label's tick."""
    found = onsets(notes=[_note(UPPER, 0, 67), _note(UPPER, 3 * _E, 67)], keys=[(0, 0, False), (3 * _E, 7, False)])
    assert [o.level for o in found] == [32, 28]


def check_a_movement_whose_labels_start_late_is_refused() -> None:
    """MUST-REJECT: an onset before the first label has no key."""
    with pytest.raises(AssertionError, match="labels must open"):
        onsets(notes=[_note(UPPER, 0, 60)], keys=[(_E, 0, False)])


# --- seeds and fuzzy occurrences ----------------------------------------------------------------------------------

def _motif(start: int, base: int, staff: int = UPPER, steps=(0, 1, 2, 0)) -> list[tuple[int, int, int]]:
    return [(start + i * _E, staff, base + s) for i, s in enumerate(steps)]


def _pts(*groups) -> np.ndarray:
    return np.array(sorted(p for g in groups for p in g), dtype=np.int64)


def check_sia_finds_a_motif_and_its_transposition() -> None:
    pts = _pts(_motif(0, 30), _motif(8 * _E, 33), [(5 * _E, UPPER, 20)])
    found = cover(seeds(pts, sia(pts, min_size=4, gap=4 * _E)), n=len(pts), cover_min=0.01)
    assert found and found[0].shape == ((0, 0, 0), (_E, 0, 1), (2 * _E, 0, 2), (3 * _E, 0, 0))
    assert len(found[0].starts) == 2


def check_a_pattern_never_translates_to_the_other_staff() -> None:
    """MUST-REJECT: the same motif on the other staff is another hand, not an occurrence."""
    pts = _pts(_motif(0, 30), _motif(8 * _E, 30, staff=LOWER))
    assert not seeds(pts, sia(pts, min_size=4, gap=4 * _E))
    occ = occurrences(shape=np.array([(0, 0, 0), (_E, 0, 1), (2 * _E, 0, 2), (3 * _E, 0, 0)]), pts=pts, theta=1.0,
                      seed=0)
    assert [(o.tick, o.shift) for o in occ] == [(0, 30)]


def check_a_restatement_with_a_changed_note_is_a_fuzzy_occurrence() -> None:
    """The second statement changes its third note: 3 of 4 points match (similarity 0.75) -- found at theta 0.7,
    MUST-REJECT at theta 0.8."""
    shape = np.array([(0, 0, 0), (_E, 0, 1), (2 * _E, 0, 2), (3 * _E, 0, 0)])
    pts = _pts(_motif(0, 30), _motif(8 * _E, 33, steps=(0, 1, 4, 0)))
    occ = occurrences(shape=shape, pts=pts, theta=0.7, seed=0)
    assert [(o.tick, o.shift, o.similarity) for o in occ] == [(0, 30, 1.0), (8 * _E, 33, 0.75)]
    assert len(occ[1].pairs) == 3 and all(j != 2 for j, _i in occ[1].pairs)
    assert [o.tick for o in occurrences(shape=shape, pts=pts, theta=0.8, seed=0)] == [0]


# --- agreement and prediction -------------------------------------------------------------------------------------

def check_aligned_onsets_carry_chord_status_and_the_earlier_partner_predicts() -> None:
    """Two statements of a 3-note motif, the first chorded on its second note, the second likewise: the aligned pair
    (onset 1, onset 4) agrees chord-chord; each later onset's prediction is its aligned earlier onset."""
    notes = [_note(UPPER, 0, 72), _note(UPPER, _E, 74), _note(UPPER, _E, 71), _note(UPPER, 2 * _E, 76),
             _note(UPPER, 6 * _E, 72), _note(UPPER, 7 * _E, 74), _note(UPPER, 7 * _E, 71), _note(UPPER, 8 * _E, 76)]
    found = onsets(notes=notes, keys=_C_MAJOR)
    pts = points(found)
    occ = occurrences(shape=pts[:3] - pts[0] * np.array([1, 0, 1]), pts=pts, theta=1.0, seed=0)
    pairs = aligned(occ)
    assert [(p.a, p.b) for p in pairs] == [(0, 3), (1, 4), (2, 5)]
    hits, _mean, _var, n = agreement(pairs, found)
    assert (hits, n) == (3, 3) and found[1].chord and found[4].chord
    assert predictions(pairs, found) == {3: 0, 4: 1, 5: 2}
