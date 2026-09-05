"""The canon's own MEASUREMENTS (canon.canon_metrics, canon_engine.md 11.9).

Every statistic here is one the canon has been JUDGED by, so each fixture is a hand-built stream
whose answer is known by construction, plus the case the statistic must NOT report. Numbers with no
falsifier behind them are what these replace: none of section 11.7/11.8's figures had committed code
under them, and one of them -- "shapes at more than one pitch level, still 0" -- turned out to be a
property of the window it was measured at, not of the music (`check_a_sequence_is_invisible_at_the
_figure_width`)."""

from fractions import Fraction

from canon import canon_metrics as cm
from checker.note_stream_reader import NoteRow

_Q = Fraction(1, 4)


def _rows(pitches: list[int], duration: Fraction = _Q) -> tuple[NoteRow, ...]:
    """A stream of `pitches` in equal values from offset 0, bars at four to the bar."""
    return tuple(
        NoteRow(onset=i * duration, midi=p, duration=duration, bar=int(i * duration / 1) + 1)
        for i, p in enumerate(pitches)
    )


# --- repetition -------------------------------------------------------------


def check_figure_coverage_finds_a_figure_repeated_anywhere():
    """The measure `checker.repetition` cannot express: a figure recurring NON-consecutively. Here
    the same eight notes open and close a twenty-note line with unrelated material between."""
    figure = [60, 62, 64, 65, 67, 65, 64, 62]
    rows = _rows(figure + [71, 72, 71, 69] + figure)
    assert cm.figure_coverage(rows) == 16 / 20


def check_figure_coverage_is_zero_when_nothing_recurs():
    assert cm.figure_coverage(_rows(list(range(60, 80)))) == 0.0


def check_a_transposed_figure_is_not_a_repeat():
    """The falsifier the coverage measure needs: a SEQUENCE is not a rut, and reporting one as the
    other is what would send the next session chasing a fault that is not there."""
    figure = [60, 62, 64, 65, 67, 65, 64, 62]
    rows = _rows(figure + [f + 2 for f in figure])
    assert cm.figure_coverage(rows) == 0.0


def check_longest_self_repeat_measures_the_verbatim_quotation():
    figure = [60, 62, 64, 65, 67, 65, 64, 62, 60, 59]
    assert cm.longest_self_repeat(_rows(figure + [72, 71] + figure)) == 10


def check_figure_recurrence_counts_the_figures_and_the_worst_one():
    figure = [60, 62, 64, 65, 67, 65, 64, 62]
    figures, most = cm.figure_recurrence(_rows(figure * 3))
    assert most == 3 and figures >= 1


# --- sequence (Fortspinnung) ------------------------------------------------


def check_a_sequence_is_seen_at_cell_width():
    """A four-note shape re-stated a tone higher: one recurring shape at two pitch levels."""
    cell = [60, 62, 64, 62]
    assert cm.sequenced_shapes(_rows(cell + [c + 2 for c in cell]), 4) == 1


def check_a_literal_repeat_is_not_a_sequence():
    cell = [60, 62, 64, 62]
    assert cm.sequenced_shapes(_rows(cell + cell), 4) == 0


def check_a_sequence_is_invisible_at_the_figure_width():
    """The correction canon_engine.md 11.9 records. The same stream that reads ONE sequenced shape
    at cell width reads ZERO at the eight-note figure width, because an eight-note window straddles
    the cell seam and can never match a sequenced cell. Sections 11.7/11.8 concluded "the engine
    never sequences" from exactly this artefact."""
    cell = [60, 62, 64, 62]
    rows = _rows(cell + [c + 2 for c in cell])
    assert cm.sequenced_shapes(rows, 4) == 1
    assert cm.sequenced_shapes(rows, cm.FIGURE_NOTES) == 0


# --- harmonic content -------------------------------------------------------


def check_best_triad_explains_the_notes_it_can():
    assert cm.best_triad([0, 4, 7, 0], "C") == frozenset({0, 4, 7})
    assert cm.best_triad([9, 0, 4, 9], "C") == frozenset({9, 0, 4})       # vi in C: A minor
    assert cm.best_triad([0, 4, 7, 2], "C") == frozenset({0, 4, 7})       # the D is the odd one out


def check_windows_bucket_by_onset():
    rows = _rows([60, 62, 64, 65, 67, 69, 71, 72])
    buckets = cm.windows(rows, unit=Fraction(1), end=Fraction(2))
    assert [len(b) for b in buckets] == [4, 4]


def check_nct_split_separates_on_beat_from_off_beat():
    """The split the corpus turns on: Bach's canonic pair puts 82-94% of its ON-beat notes inside
    one triad and lets the off-beat surface range. A measure that could not tell them apart would
    report the bar statistic that section 11.9 shows is a proxy for note density."""
    # On the beat: C E G C (all chord tones). Off it: D F A B (none of them).
    rows = tuple(
        NoteRow(onset=Fraction(i, 8), midi=m, duration=Fraction(1, 8), bar=1)
        for i, m in enumerate([60, 62, 64, 65, 67, 69, 72, 71])
    )
    buckets = cm.windows(rows, unit=Fraction(1), end=Fraction(1))
    _all_, on_beat, off_beat = cm.nct_split(
        buckets=buckets, unit=Fraction(1), beat=_Q, key="C")
    assert on_beat == 0.0
    assert off_beat == 1.0


def check_saturation_reports_the_seven_degree_bars():
    scale = _rows([60, 62, 64, 65, 67, 69, 71, 72])
    third = _rows([60, 64, 67, 60, 64, 67, 60, 64])
    mean, at_seven = cm.saturation(cm.windows(scale, unit=Fraction(2), end=Fraction(2)))
    assert mean == 7.0 and at_seven == 1.0
    mean, at_seven = cm.saturation(cm.windows(third, unit=Fraction(2), end=Fraction(2)))
    assert mean == 3.0 and at_seven == 0.0


def check_chromatic_per_window_counts_only_what_leaves_the_key():
    rows = _rows([60, 62, 66, 67])                # F# in C major
    assert cm.chromatic_per_window(cm.windows(rows, unit=Fraction(1), end=Fraction(1)), "C") == 1.0
    diatonic = _rows([60, 62, 64, 65])
    assert cm.chromatic_per_window(
        cm.windows(diatonic, unit=Fraction(1), end=Fraction(1)), "C") == 0.0


def check_struck_compound_seconds_wants_a_ninth_struck_together():
    """A compound second sounded on the same attack -- the struck ninth that
    `piece_checker_dissonance` never sees, because that rule is cadence-scoped."""
    a = _rows([60])
    together = _rows([74])                        # a ninth above, same onset
    assert cm.struck_compound_seconds(a, together) == 1
    simple = _rows([62])                          # a SIMPLE second is not a compound one
    assert cm.struck_compound_seconds(a, simple) == 0
    apart = (NoteRow(onset=_Q, midi=74, duration=_Q, bar=1),)   # a ninth, but a beat LATER
    assert cm.struck_compound_seconds(a, apart) == 0
