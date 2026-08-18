# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws + the drawn production fill (design S11.11): durations come
from the measured note-value mix, the budget fills exactly, drawn pairs are legal, and
the fill's rhythms actually VARY (the audition's 16th-monoculture as the fixture)."""

import random
from fractions import Fraction

from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from counterpoint.rhythm_draw import draw_durations
from counterpoint.solve import solve_drawn
from tests.counterpoint.support import detector_hard_faults, make_frame


def check_draw_fills_the_budget_from_the_mix() -> None:
    window = default_window()
    rng = random.Random(3)
    for budget in (Fraction(1, 2), Fraction(1), Fraction(2)):
        durs = draw_durations(rng=rng, budget=budget, window=window)
        assert sum(durs, Fraction(0)) == budget
        assert all(d in CORPUS_NOTE_VALUE_SHARE for d in durs), (
            f"a drawn duration is outside the measured corpus mix: {durs}"
        )


def check_draw_is_deterministic_in_rng() -> None:
    window = default_window()
    a = draw_durations(rng=random.Random(11), budget=Fraction(2), window=window)
    b = draw_durations(rng=random.Random(11), budget=Fraction(2), window=window)
    assert a == b


def check_drawn_pairs_are_legal_and_rhythms_vary() -> None:
    frame = make_frame(n_bars=1)
    pairs = solve_drawn(frame=frame, limit=6, rng=random.Random(5))
    assert len(pairs) >= 3, "a free tonic frame must accept most draws"
    for p in pairs:
        assert detector_hard_faults(p.to_notes(), frame) == [], (
            "a drawn pair broke a subject-hard law"
        )
    subject_rhythms = {tuple(p.voices[0].durations) for p in pairs}
    assert len(subject_rhythms) > 1, (
        "every draw carried the same subject rhythm -- the 16th monoculture is back"
    )
