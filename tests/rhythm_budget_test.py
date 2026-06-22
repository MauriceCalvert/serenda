"""Computed figuration rhythm budget (#0073) — falsifiable unit tests.

The budget replaces the retired FIGURATION_FIGURE_RHYTHMS / bass-rhythm tables:
both voices' rhythms are computed per bar and realised through the subject
generator's partition engine (A002). Each test below would fail for the
behaviour the operator rejected (a frozen count, a table-independent bass, an
out-of-grid value) — the validators are falsifiable, not decorative.
"""

from fractions import Fraction

from figuration.rhythm_budget import (
    bass_note_band,
    choose_bass_rhythm,
    choose_soprano_rhythm,
    harmonic_tension,
    soprano_note_count,
)
from subject_generator.sg_constants import VALID_DURATIONS

_M: tuple[int, int] = (4, 4)
_BL: Fraction = Fraction(1)


def check_soprano_count_rises_with_arc():
    """Soprano density rises monotonically from the arc trough to the crest.
    Falsifiable: the bug that froze the figure returned one count across the
    whole arc."""
    counts = [
        soprano_note_count(arc_pos=Fraction(i, 10), metre=_M, bar_length=_BL)
        for i in range(11)
    ]
    assert counts[0] < counts[-1], counts
    assert counts == sorted(counts), f"not monotonic: {counts}"


def check_bass_band_inverts_soprano_and_follows_tension():
    """A denser soprano shrinks the bass band (complement); higher harmonic
    tension widens it. Falsifiable: a band independent of either input would not
    move with them."""
    sparse_sop = bass_note_band(
        soprano_count=6, drive=False, tension=0, contour_steps=1,
        metre=_M, bar_length=_BL,
    )
    dense_sop = bass_note_band(
        soprano_count=12, drive=False, tension=0, contour_steps=1,
        metre=_M, bar_length=_BL,
    )
    assert dense_sop[0] < sparse_sop[0], (sparse_sop, dense_sop)
    calm = bass_note_band(
        soprano_count=8, drive=False, tension=0, contour_steps=1,
        metre=_M, bar_length=_BL,
    )
    tense = bass_note_band(
        soprano_count=8, drive=False, tension=5, contour_steps=1,
        metre=_M, bar_length=_BL,
    )
    assert tense[0] > calm[0], (calm, tense)


def check_harmonic_tension_distinguishes_function():
    """Circle-of-fifths distance from the tonic: I=0, V & IV=1, ii=2, vii=5.
    Falsifiable: a constant would not tell I from V, so the bass could not turn
    over with the harmony."""
    assert harmonic_tension(root_pc=0, tonic_pc=0) == 0    # I
    assert harmonic_tension(root_pc=7, tonic_pc=0) == 1    # V
    assert harmonic_tension(root_pc=5, tonic_pc=0) == 1    # IV
    assert harmonic_tension(root_pc=2, tonic_pc=0) == 2    # ii
    assert harmonic_tension(root_pc=11, tonic_pc=0) == 5   # vii


def check_chosen_soprano_rhythm_is_a_valid_grid_partition():
    """Every chosen soprano rhythm sums to the bar, draws only VALID_DURATIONS,
    and never runs one value more than three times (the within-bar uniform
    guard). Falsifiable: a hand-authored table could hold an off-grid value or a
    longer run."""
    for count in range(4, 13):
        p = choose_soprano_rhythm(
            bar_length=_BL, metre=_M, zone_onset=Fraction(0), count=count,
        )
        assert sum(p) == _BL, (count, p)
        assert all(d in VALID_DURATIONS for d in p), (count, p)
        run = 1
        for a, b in zip(p, p[1:]):
            run = run + 1 if a == b else 1
            assert run <= 3, (count, p)


def check_soprano_count_varies_the_rhythm():
    """Different counts yield different rhythms — the arc actually reshapes the
    figure. Falsifiable: the widen-to-fallback bug returned the SAME pattern for
    every count."""
    seen = {
        tuple(choose_soprano_rhythm(
            bar_length=_BL, metre=_M, zone_onset=Fraction(0), count=c))
        for c in (6, 8, 10, 12)
    }
    assert len(seen) >= 3, seen


def check_chosen_bass_complements_soprano():
    """Against a soprano attacking every crotchet, the chosen bass places most
    of its onsets BETWEEN the soprano's (the complement, #0073 req. 4).
    Falsifiable: a bass ignoring the soprano would double its onsets instead."""
    sop = [Fraction(1, 4)] * 4
    bass = choose_bass_rhythm(
        bar_length=_BL, metre=_M, zone_onset=Fraction(0),
        band=(6, 6), soprano_durations=sop,
    )
    onsets: list[Fraction] = []
    t = Fraction(0)
    for d in bass:
        onsets.append(t)
        t += d
    sop_onsets = {Fraction(i, 4) for i in range(4)}
    off_beat = sum(1 for o in onsets[1:] if o not in sop_onsets)
    assert off_beat >= len(onsets) // 2, (bass, onsets)
