# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-mix rhythm draws + the drawn production fill (design S11.11): durations come
from the measured note-value mix, the budget fills exactly, drawn pairs are legal, and
the fill's rhythms actually VARY (the audition's 16th-monoculture as the fixture)."""

import random
from fractions import Fraction

from counterpoint.duration_window import (
    CORPUS_NOTE_VALUE_SHARE, CS_NOTE_VALUE_SHARE, DurationWindow, default_window,
)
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


def check_bass_mix_draws_a_slower_line_than_the_soprano_mix() -> None:
    """The countersubject's bass mix must yield fewer, longer notes than the soprano mix over
    the same budget -- if the two mixes drew the same speed the fast-bass fix would be a no-op."""
    window = default_window()
    budget = Fraction(8)   # many notes, so the counts are stable across the same rng stream
    sop = draw_durations(rng=random.Random(7), budget=budget, window=window)
    bass = draw_durations(rng=random.Random(7), budget=budget, window=window,
                          note_value_share=CS_NOTE_VALUE_SHARE)
    assert all(d in CS_NOTE_VALUE_SHARE for d in bass), "a bass draw left the measured bass mix"
    assert len(bass) < len(sop), (
        f"the bass mix did not slow the line: {len(bass)} notes vs the soprano's {len(sop)}"
    )
    sixteenth = Fraction(1, 16)
    assert (sum(1 for d in bass if d == sixteenth) / len(bass)
            < sum(1 for d in sop if d == sixteenth) / len(sop)), (
        "the bass mix draws no fewer 16ths than the soprano -- it is not the slower voice"
    )


def check_bass_window_can_draw_the_minim_and_semibreve() -> None:
    """The CS draw window (built from the bass mix's longest value) must admit the minim and
    semibreve the subject window excludes -- else the bass can never hold a long note."""
    unit = default_window().unit                 # 1/16 grid
    longest = max(CS_NOTE_VALUE_SHARE)           # the semibreve
    cs_window = DurationWindow(longest=longest, ratiospan=unit / longest)
    durs = draw_durations(rng=random.Random(1), budget=Fraction(8), window=cs_window,
                          note_value_share=CS_NOTE_VALUE_SHARE)
    assert max(durs) >= Fraction(1, 2), (
        f"the bass window drew nothing longer than a crotchet: {max(durs)}"
    )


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
