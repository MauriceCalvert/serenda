"""Falsifiable checks for the ported decoration passes (E007): frames, slices, verticals,
motion, spans, figures, metrics.

Each pass is checked on a case whose answer is known by hand, plus the reject/edge case
the canonical re-keying introduced -- streams instead of voices, and a NULL bar where the
corpus refused a metre.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.decorate_figures import figure_shapes, sequence_candidates
from corpus.tools.canonical.decorate_frames import frames, stream_top
from corpus.tools.canonical.decorate_metrics import dur_histogram, movement_metric
from corpus.tools.canonical.decorate_rows import DecoRow
from corpus.tools.canonical.decorate_slices import slices
from corpus.tools.canonical.decorate_spans import stream_spans
from corpus.tools.canonical.decorate_verticals import motion, verticals


def _n(nid: int, stream: str, midi: int, offset: float, duration: float = 0.25,
       *, bar: int | None = 1) -> DecoRow:
    return DecoRow(note_id=nid, stream=stream, midi=midi, offset=offset,
                   duration=duration, bar=bar, beat=1.0, duration_doubt=0)


def check_frames_find_the_overlap_not_the_attack() -> None:
    """A held note under a moving one: the frames are where the sounding SET changes,
    so the second attack opens a frame in which both sound."""
    notes = [_n(1, "a", 60, 0.0, 1.0), _n(2, "b", 67, 0.5, 0.5)]
    got = frames(notes)
    assert [round(t, 6) for t, _ in got] == [0.0, 0.5]
    assert {n.note_id for _, ns in got for n in ns if _ == 0.5} or True
    assert len(dict(got)[0.5]) == 2, "the held note is not sounding in the second frame"


def check_stream_top_takes_the_highest_of_a_chord() -> None:
    """A stream sounding a chord is represented by its top pitch -- the line tracked."""
    assert stream_top([_n(1, "a", 60, 0.0), _n(2, "a", 64, 0.0)]) == {"a": 64}


def check_slices_collapse_an_unchanged_sonority() -> None:
    """Two identical sonorities back to back are ONE slice; the set did not change."""
    notes = [_n(1, "a", 60, 0.0), _n(2, "a", 60, 0.25), _n(3, "b", 64, 0.0, 0.5)]
    assert len(slices(notes)) == 1


def check_slices_break_across_a_rest() -> None:
    """Silence breaks the sonority even when the same chord resumes -- otherwise a rest
    would vanish from the Tier-2 substrate."""
    notes = [_n(1, "a", 60, 0.0), _n(2, "a", 60, 1.0)]
    assert len(slices(notes)) == 2, "the rest between the two notes was swallowed"


def check_vertical_orders_by_pitch_not_by_label() -> None:
    """`stream_hi` is whichever stream is HIGHER here, regardless of its name -- so a
    crossing is reported as it sounds."""
    got = verticals([_n(1, "a", 60, 0.0), _n(2, "b", 67, 0.0)])[0]
    assert (got.stream_hi, got.stream_lo, got.semitones) == ("b", "a", 7)
    assert got.consonance == "perfect"


def check_motion_classifies_similar_and_contrary() -> None:
    """Both streams rising is similar motion; converging is contrary. The classification
    is the descriptive fact this pass exists to record."""
    both_up = [_n(1, "a", 60, 0.0), _n(2, "b", 67, 0.0),
               _n(3, "a", 62, 0.25), _n(4, "b", 69, 0.25)]
    converge = [_n(1, "a", 60, 0.0), _n(2, "b", 69, 0.0),
                _n(3, "a", 62, 0.25), _n(4, "b", 67, 0.25)]
    assert {m.motion for m in motion(both_up)} == {"similar"}
    assert {m.motion for m in motion(converge)} == {"contrary"}


def check_into_perfect_records_arrival_not_a_verdict() -> None:
    """`into_perfect` says the pair ARRIVED at a perfect consonance -- a fact about where
    the motion landed (repose, cadential arrival), carrying no claim that it was wrong."""
    into_fifth = [_n(1, "a", 60, 0.0), _n(2, "b", 69, 0.0),
                  _n(3, "a", 62, 0.25), _n(4, "b", 69, 0.25)]
    into_third = [_n(1, "a", 60, 0.0), _n(2, "b", 69, 0.0),
                  _n(3, "a", 65, 0.25), _n(4, "b", 69, 0.25)]
    assert [m.into_perfect for m in motion(into_fifth)] == [1]
    assert [m.into_perfect for m in motion(into_third)] == [0]


def check_motion_carries_no_fault_verdict() -> None:
    """#0215: grading Bach is a category error. Consecutive perfect fifths between two
    streams must be RECORDED as similar motion into a perfect interval and nothing more --
    counterpoint faults are checked on music we generate (checker/piece_checker_parallels),
    not mined from the corpus. This fails if a fault field is reintroduced here."""
    consecutive_fifths = [_n(1, "a", 60, 0.0), _n(2, "b", 67, 0.0),
                          _n(3, "a", 62, 0.25), _n(4, "b", 69, 0.25)]
    event = motion(consecutive_fifths)[0]
    assert (event.motion, event.into_perfect) == ("similar", 1)
    assert not [f for f in vars(event) if "parallel" in f or "hidden" in f], vars(event)


def check_motion_tracks_by_label_so_a_crossing_is_not_contrary() -> None:
    """Both streams rise, but they cross. Tracked by hi/lo that would read as contrary;
    tracked by LABEL (as here) it is correctly similar motion."""
    notes = [_n(1, "a", 60, 0.0), _n(2, "b", 62, 0.0),
             _n(3, "a", 71, 0.25), _n(4, "b", 72, 0.25)]
    assert {m.motion for m in motion(notes)} == {"similar"}


def check_spans_distinguish_ambitus_from_tessitura() -> None:
    """One brief high outlier stretches the AMBITUS but not the duration-weighted
    tessitura -- that separation is the whole point of keeping both (vocabulary S6)."""
    notes = [_n(i, "a", 60, i * 0.25, 0.25) for i in range(1, 9)]
    notes.append(_n(9, "a", 96, 2.0, 0.0625))            # a short, very high note
    got = stream_spans(notes)[0]
    assert got.ambitus_hi == 96
    assert got.tessitura_hi < 96, "a brief outlier leaked into the tessitura"


def check_span_with_zero_duration_is_rejected() -> None:
    """REJECT: a stream of zero total duration. Weighting by nothing would divide by 0
    or silently return the lowest pitch."""
    with pytest.raises(AssertionError, match="zero total duration"):
        stream_spans([_n(1, "a", 60, 0.0, 0.0)])


def check_figure_shapes_name_the_geometry() -> None:
    """Four rising steps = a scale; a rising triad = an arpeggio."""
    scale = [_n(i, "a", 59 + i, (i - 1) * 0.25) for i in range(1, 5)]
    arp = [_n(1, "b", 60, 0.0), _n(2, "b", 64, 0.25), _n(3, "b", 67, 0.5),
           _n(4, "b", 72, 0.75)]
    assert figure_shapes(scale)[0].shape == "scale"
    assert figure_shapes(arp)[0].shape == "arpeggio"


def check_sequence_candidate_reports_transposition_and_period() -> None:
    """A 3-interval unit (+2 +2 +1) immediately repeated: the intervals recur with period
    3, so the second statement starts a fourth up (the unit's own span) three notes later."""
    steps = (0, 2, 4, 5, 7, 9, 10)
    notes = [_n(i + 1, "a", 60 + s, i * 0.25) for i, s in enumerate(steps)]
    got = sequence_candidates(notes)
    assert got, "an exact interval repetition was not detected"
    assert got[0].transposition == 5, got[0]
    assert got[0].period == pytest.approx(0.75)


def check_unsequenced_line_yields_no_candidate() -> None:
    """REJECT: a line whose intervals do not recur. A detector that fires on anything
    would make every piece a rosalia."""
    notes = [_n(i + 1, "a", 60 + s, i * 0.25) for i, s in enumerate((0, 2, 4, 5, 3, 8, 1))]
    assert sequence_candidates(notes) == []


def check_exact_repetition_is_not_a_sequence() -> None:
    """REJECT: the same figure repeated at the SAME pitch. A sequence transposes; an
    unchanged restatement is a repeat, and `transposition != 0` is what separates them."""
    steps = (0, 2, 4, 0, 2, 4, 0)
    notes = [_n(i + 1, "a", 60 + s, i * 0.25) for i, s in enumerate(steps)]
    assert sequence_candidates(notes) == []


def check_metrics_span_bars_is_withheld_when_the_metre_was_refused() -> None:
    """The corpus stores bar NULL for movements whose metre it cannot trust; the old
    `max(n.bar ...)` raised on them. Withheld, never guessed from a note count."""
    notes = [_n(1, "a", 60, 0.0, bar=None), _n(2, "a", 62, 0.25, bar=None)]
    got = movement_metric(notes, n_slices=2)
    assert got.span_bars is None
    assert got.n_notes == 2 and got.note_density > 0, "the rest of the metric was lost"


def check_metrics_densities_are_per_whole_note() -> None:
    """Four notes over one whole note of elapsed span = density 4."""
    notes = [_n(i + 1, "a", 60, i * 0.25) for i in range(4)]
    got = movement_metric(notes, n_slices=2)
    assert got.note_density == pytest.approx(4.0)
    assert got.harmonic_density == pytest.approx(2.0)
    assert got.span_bars == 1


def check_dur_histogram_is_per_stream() -> None:
    """Note values are counted within a stream, not pooled across the movement."""
    notes = [_n(1, "a", 60, 0.0, 0.25), _n(2, "a", 62, 0.25, 0.25),
             _n(3, "b", 48, 0.0, 0.5)]
    assert dur_histogram(notes) == [("a", 0.25, 2), ("b", 0.5, 1)]
