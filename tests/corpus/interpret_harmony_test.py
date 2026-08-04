"""Falsifiable tests for the beat-windowed chord identifier (Tier 2, T2 / SPEC section 3, E007).

Each check ships a reject fixture. The scorer arithmetic is tested in
`interpret_chords_test`; what lives here is the identifier over the beat grid, with the
section 5.6/5.7 defects as the inline rejects: the salami-sliced bar, the absorbed window
voting on a quality, the withheld tie resolved by order.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_chords import score
from corpus.tools.canonical.interpret_harmony import CHORD_SCORE_FLOOR, read_harmony
from corpus.tools.canonical.interpret_windows import beat_windows
from corpus.tools.canonical.quantise_rebar import build_metre_map

_M44 = build_metre_map(changes=((Fraction(0), 4, 4),))


def _note(offset: float, duration: float, midi: int) -> DecoNote:
    return DecoNote(note_id=0, actuator=1, midi=midi, offset=offset, duration=duration,
                    duration_doubt=0, bar=None, beat=None, mel_interval=None,
                    leap_or_step=None, contour=None, mel_doubt=0, beat_strength=None,
                    on_beat=None, degree=None, inflection=None, pitch_class=midi % 12)


def _triad(offset: float, duration: float, *midis: int) -> list[DecoNote]:
    return [_note(offset, duration, m) for m in midis]


def check_windows_are_notated_beats() -> None:
    """Element 1: the window is one denominator unit of the metre in force, per segment."""
    quarters = beat_windows(_M44, 0.0, 1.0)
    assert quarters == [(Fraction(k, 4), Fraction(k + 1, 4)) for k in range(4)]
    halves = beat_windows(build_metre_map(changes=((Fraction(0), 3, 2),)), 0.0, 1.5)
    assert halves == [(Fraction(k, 2), Fraction(k + 1, 2)) for k in range(3)]
    # a metre change lands on a bar line, so the grid re-steps exactly there.
    changed = beat_windows(build_metre_map(changes=((Fraction(0), 4, 4), (Fraction(1), 3, 8))),
                           0.0, 1.375)
    assert changed[3] == (Fraction(3, 4), Fraction(1)) and changed[4] == (Fraction(1),
                                                                          Fraction(9, 8))
    # reject: leading silence sits OUTSIDE the universe (an anacrusis' empty opening beats),
    # while an interior rest's window is the movement's own time.
    ana = beat_windows(_M44, 0.75, 2.0)
    assert ana[0] == (Fraction(3, 4), Fraction(1)) and len(ana) == 5


def check_a_broken_chord_bar_reads_one_span() -> None:
    """The calibration in miniature: an arpeggiated bar is ONE chord at confidence 1.0.

    Reject: the retired segmenter salami-sliced this exact texture -- BWV 846/1, one chord
    per bar in every edition, read 8.37 spans/bar because no instant of a broken chord
    contains the whole triad (campaign section 5.6)."""
    arp = [_note(i / 16, 1 / 16, (60, 64, 67, 72)[i % 4]) for i in range(16)]
    reading = read_harmony(arp, _M44)
    assert len(reading.spans) == 1
    span = reading.spans[0]
    assert (span.root_pc, span.quality, span.confidence) == (0, "major", 1.0)
    assert span.onset == 0.0 and span.span == 1.0 and span.bar == 1
    # reject: no span may be shorter than the notated beat.
    assert all(s.span >= 0.25 for s in reading.spans)


def check_a_root_run_carries_one_quality() -> None:
    """Elements 4 + 5 through the whole identifier: alternating third-absent and third-present
    beats on one root yield ONE span with ONE quality -- the section 5.7 bar-2 defect."""
    fix: list[DecoNote] = []
    for beat in range(4):
        t = beat / 4
        if beat % 2 == 0:
            fix += [_note(t, 1 / 8, 62), _note(t, 1 / 8, 69), _note(t + 1 / 8, 1 / 8, 72)]
        else:
            fix += [_note(t + k / 16, 1 / 16, m) for k, m in enumerate((62, 65, 69, 72))]
    reading = read_harmony(fix, _M44)
    assert [(s.root_pc, s.quality) for s in reading.spans] == [(2, "minor7")]
    assert reading.spans[0].span == 1.0


def check_an_ambiguous_window_is_absorbed_only_between_one_root() -> None:
    """Element 5: harmony continues through an ambiguous instant; only a changed root is a
    boundary."""
    c_major = _triad(0.0, 1 / 4, 60, 64, 67)
    passing = [_note(0.25, 1 / 4, 62)]               # a lone D names nothing
    absorbed = read_harmony(c_major + passing + _triad(0.5, 1 / 4, 60, 64, 67), _M44)
    assert len(absorbed.spans) == 1 and absorbed.spans[0].span == 0.75
    assert absorbed.absorbed == 1
    # the absorbed window contributes COVERAGE, never evidence: what the identifier declined
    # to name cannot vote, so the named windows' clean triad keeps confidence 1.0.
    # reject: with absorbed mass in the profile, a withheld root-tied dyad could outvote the
    # named windows' unanimous third and flip the quality (the adversarial-pass fixture).
    assert absorbed.spans[0].quality == "major" and absorbed.spans[0].confidence == 1.0
    # reject: between two DIFFERENT roots the ambiguous window stays uncovered on both sides.
    split = read_harmony(c_major + passing + _triad(0.5, 1 / 4, 67, 71, 74), _M44)
    assert [(s.onset, s.span, s.root_pc) for s in split.spans] == [(0.0, 0.25, 0),
                                                                   (0.5, 0.25, 7)]
    assert split.windows == 3 and split.named == 2 and split.absorbed == 0


def check_an_absorbed_tie_cannot_flip_the_quality() -> None:
    """The 2026-08-04 adversarial-pass fixture: a held {Eb,G} dyad (an exact C-minor/Eb-major
    root tie, withheld then absorbed) between two named C-major arpeggio beats.

    Reject: with absorbed mass voting, the Eb outweighs the named windows' E and the bar is
    stored as C MINOR -- a chord no named window ever supported."""
    m34 = build_metre_map(changes=((Fraction(0), 3, 4),))
    adv = ([_note(i / 16, 1 / 16, (60, 64, 67, 72)[i % 4]) for i in range(4)]
           + [_note(0.25, 1 / 4, 63), _note(0.25, 1 / 4, 67)]
           + [_note(0.5 + i / 16, 1 / 16, (60, 64, 67, 72)[i % 4]) for i in range(4)])
    reading = read_harmony(adv, m34)
    assert [(s.root_pc, s.quality, s.confidence) for s in reading.spans] == [(0, "major", 1.0)]
    assert reading.absorbed == 1


def check_an_underdetermined_window_is_withheld() -> None:
    """Element 6: below the floor or inside the root margin the honest answer is absence."""
    # reject fixtures, one per withholding clause:
    lone = read_harmony([_note(0.0, 1 / 4, 60)], _M44)               # 1/3 < floor
    assert not lone.spans and lone.windows == 1 and lone.named == 0
    third = read_harmony([_note(0.0, 1 / 4, 60), _note(0.0, 1 / 4, 64)], _M44)
    assert not third.spans                                           # exact root tie
    pair = read_harmony([_note(0.0, 1 / 4, 60), _note(0.0, 1 / 4, 62)], _M44)
    assert not pair.spans                                            # two-pc seventh: 1/2
    assert score({0: 1.0, 2: 1.0}, 2, "minor7") == 0.5 < CHORD_SCORE_FLOOR
    # accept: a bare fifth clears both clauses and is judged on its rivals.
    fifth = read_harmony([_note(0.0, 1 / 4, 60), _note(0.0, 1 / 4, 67)], _M44)
    assert len(fifth.spans) == 1 and fifth.spans[0].root_pc == 0
    assert fifth.quality_ties == 1                   # ...and its bare-fifth tie is counted
