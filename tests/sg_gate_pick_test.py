"""Gate-and-pick selection + the head rhythm gate (subject_gate_and_pick.md).

Two falsifiable contracts:
  * the rhythm gate REJECTS a plodding (quarter/minim-dominated) head and ADMITS a
    running one -- with a must-reject fixture (CLAUDE.md: a validator ships one);
  * the seed genuinely VARIES the chosen subject -- the anti-clustering contract the
    whole redesign exists for (the former argmax returned one favourite per brief; a
    selector that never varies the head proves nothing).
"""

from fractions import Fraction

from common.domain import IntervalVocabulary, ResolvedBrief
from subject_generator.generate import generate
from subject_generator.kopfmotiv_evaluate import _long_note_fraction
from theory.sg_constants import SUBJECT_LONG_NOTE_FRACTION_MAX


def check_rhythm_gate_rejects_plodding_admits_running() -> None:
    """The long-note fraction exceeds the bound for a quarter/minim-dominated head
    (rejected) and stays under it for a sustained-opening-then-run or a pure run."""
    # Must-reject fixture: an all-quarter head is quarter-dominated -> over the bound.
    assert _long_note_fraction([Fraction(1, 4)] * 4) > SUBJECT_LONG_NOTE_FRACTION_MAX
    # A minim-dominated head is likewise over the bound.
    assert _long_note_fraction(
        [Fraction(1, 2), Fraction(1, 2), Fraction(1, 8)]
    ) > SUBJECT_LONG_NOTE_FRACTION_MAX
    # Admitted: one sustained opening note before a run (the gather-then-run type).
    assert _long_note_fraction(
        [Fraction(1, 2)] + [Fraction(1, 8)] * 4
    ) <= SUBJECT_LONG_NOTE_FRACTION_MAX
    # Admitted: a pure running head has no long notes at all.
    assert _long_note_fraction([Fraction(1, 16)] * 4) == 0.0


def _brief(seed: int) -> ResolvedBrief:
    """A minimal unpinned imitative brief (the canonical invention geometry)."""
    return ResolvedBrief(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        archetype_pinned=False,
        metre=(4, 4),
        voice_count=2,
        subject_length_bars=3,
        inversion_distances=[7],
        stretto="optional",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=8,
        exordium="standard_exposition",
        seed=seed,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )


def check_pick_varies_by_seed() -> None:
    """Distinct seeds over ONE brief must yield DIFFERENT subjects.

    The anti-clustering falsifier: the retired argmax returned the single
    score-favourite for every seed (the head clustered on one shape). Gate-and-pick
    draws uniformly among the feasible, so different seeds land on different heads.
    Four seeds must give at least three distinct subject-degree sequences."""
    seeds = (2001, 2002, 2003, 2004)
    subjects = set()
    for s in seeds:
        pair = generate(brief=_brief(s))
        assert pair is not None, f"seed {s} produced no subject"
        subjects.add(tuple(pair.subject_degrees))
    assert len(subjects) >= 3, (
        f"gate-and-pick did not vary the subject across seeds (clustering): "
        f"{len(subjects)} distinct of {len(seeds)} seeds"
    )
