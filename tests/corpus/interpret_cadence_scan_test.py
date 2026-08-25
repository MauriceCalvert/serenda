"""Falsifiable tests for the Tier-2 arrival scan (T4, E007).

Re-keyed with the port: the scan reads `DecoNote` rows and groups by STREAM, the bass line is
picked by `interpret_read.lowest_stream`, and the interior scan takes the T3 local-degree map as a
side argument rather than as a column on a row type of its own.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_cadence_scan import (final_arrival, interior_arrivals,
                                                           median_duration)
from corpus.tools.canonical.interpret_read import lowest_stream


def _n(actuator: int, midi: int, offset: float, duration: float, bar: int, degree: int,
       beat_strength: float, *, doubt: int = 0) -> DecoNote:
    return DecoNote(note_id=int(offset * 100) + midi, actuator=actuator, midi=midi,
                    offset=offset, duration=duration, duration_doubt=doubt, bar=bar,
                    beat=1.0, mel_interval=None, leap_or_step=None, contour=None,
                    mel_doubt=0, beat_strength=beat_strength, on_beat=1, degree=degree,
                    inflection=0, pitch_class=midi % 12)


def check_the_bass_is_the_lowest_stream() -> None:
    assert lowest_stream([_n(1, 72, 0.0, 1.0, 1, 1, 1.0),
                          _n(2, 48, 0.0, 1.0, 1, 1, 1.0)]) == 2


def check_final_arrival_anchors_the_closing_tonic() -> None:
    # bass G(deg5) -> C(deg1) at the close, soprano on the tonic: the PAC inputs. Anchored on
    # offset order (the closing tonic among the last bass notes), never on the bar.
    notes = [_n(2, 67, 0.0, 0.5, 2, 5, 1.0), _n(2, 60, 0.5, 0.5, 2, 1, 1.0),
             _n(1, 72, 0.5, 0.5, 2, 1, 1.0)]
    arrival = final_arrival(notes, 2)
    assert (arrival.approach_deg, arrival.arrival_deg, arrival.soprano_deg) == (5, 1, 1)


def check_interior_needs_a_strong_beat_and_an_arrest() -> None:
    notes = [_n(2, 55, 0.0, 1.5, 1, 5, 1.0), _n(2, 60, 1.0, 0.25, 1, 1, 1.0),
             _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]                  # final at offset 4.0
    local = {n.note_id: n.degree for n in notes}
    found = interior_arrivals(notes, 2, 0.25, 4.0, local)     # 1.5 >= 5x 0.25: an arrest
    assert len(found) == 1 and found[0].arrival_deg == 5          # the long strong-beat note
    # reject: a short off-beat note is not an arrest, so nothing is emitted.
    weak = [_n(2, 55, 0.0, 0.1, 1, 5, 0.25), _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]
    assert interior_arrivals(weak, 2, 0.25, 4.0,
                             {n.note_id: n.degree for n in weak}) == []


def check_an_elided_authentic_close_fires_without_an_arrest() -> None:
    """#0326 POSITIVE (the BWV 772 midpoint shape): running sixteenths spin through the cadence,
    so no note lengthens, yet the soprano resolves 2 -> 1 over the downbeat while the bass moves
    5 -> 1 across it, the bass tonic landing a sixteenth LATE. The arrest arm sees nothing; the
    elided arm reads the PAC. bass = actuator 2; the final sits at offset 4.0."""
    notes = [
        _n(1, 62, 0.75, 0.25, 1, 2, 0.75),          # soprano D (deg 2), weak, approaching
        _n(1, 60, 1.00, 0.25, 2, 1, 1.00),          # soprano C (deg 1) ON the downbeat
        _n(2, 55, 0.75, 0.25, 1, 5, 0.75),          # bass G (deg 5) before the beat
        _n(2, 48, 1.0625, 0.25, 2, 1, 0.25),        # bass C (deg 1) a sixteenth late
        _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]             # the final arrival
    local = {n.note_id: n.degree for n in notes}
    found = interior_arrivals(notes, 2, 0.25, 4.0, local)
    assert [(a.approach_deg, a.arrival_deg, a.soprano_deg, a.onset) for a in found] == [
        (5, 1, 1, 1.0)]                             # a PAC, anchored on the soprano downbeat


def check_a_running_tonic_the_soprano_merely_sits_on_is_not_an_elided_close() -> None:
    """#0326 NEGATIVE (moto perpetuo): the bass passes 5 -> 1 across a strong beat and the soprano
    is on the tonic, but it did NOT reach it by step (it leaps in from the tonic), so this is a
    tonic prolongation, not a cadence. The elided arm must add nothing."""
    notes = [
        _n(1, 72, 0.75, 0.25, 1, 1, 0.75),          # soprano already on the tonic (a leap in)
        _n(1, 60, 1.00, 0.25, 2, 1, 1.00),          # soprano tonic ON the beat -- but no 2/7 -> 1
        _n(2, 55, 0.75, 0.25, 1, 5, 0.75),          # bass 5 before the beat
        _n(2, 48, 1.00, 0.25, 2, 1, 1.00),          # bass 1 on the beat -- a passing 5 -> 1
        _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]
    local = {n.note_id: n.degree for n in notes}
    assert interior_arrivals(notes, 2, 0.25, 4.0, local) == []


def check_an_arrest_close_is_not_double_counted_by_the_elided_arm() -> None:
    """A non-elided authentic cadence WITH an arrest satisfies both arms at the same onset. The
    union keeps ONE arrival, the arrest's, so the row is not emitted twice."""
    notes = [
        _n(1, 62, 0.75, 0.25, 1, 2, 0.75),          # soprano 2 -> 1 (would satisfy the elided arm)
        _n(1, 60, 1.00, 1.00, 2, 1, 1.00),
        _n(2, 55, 0.75, 0.25, 1, 5, 0.75),          # bass 5
        _n(2, 48, 1.00, 1.50, 2, 1, 1.00),          # bass 1 ON the beat AND an arrest (>= 5x 0.25)
        _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]
    local = {n.note_id: n.degree for n in notes}
    found = interior_arrivals(notes, 2, 0.25, 4.0, local)
    assert len(found) == 1 and found[0].onset == 1.0    # one arrival, not two


def check_a_note_with_no_metre_is_never_an_arrival() -> None:
    """REJECT: a movement whose metre the corpus refused. Every `beat_strength` is NULL, so there
    is no strong beat to arrive on -- and inventing one would put an interior cadence in a
    movement that has no bars at all."""
    notes = [DecoNote(note_id=1, actuator=2, midi=55, offset=0.0, duration=1.5,
                      duration_doubt=0, bar=None, beat=None, mel_interval=None,
                      leap_or_step=None, contour=None, mel_doubt=0, beat_strength=None,
                      on_beat=None, degree=5, inflection=0, pitch_class=7),
             _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]
    assert interior_arrivals(notes, 2, 0.25, 4.0, {1: 5}) == []


def check_a_doubtful_length_is_not_an_arrest() -> None:
    """REJECT: an arrest claimed on a length the corpus flagged. `duration` is then an
    inter-onset truncation, so "five times the median" is not a fact about the note."""
    notes = [_n(2, 55, 0.0, 1.5, 1, 5, 1.0, doubt=1),
             _n(2, 48, 4.0, 1.0, 4, 1, 1.0)]
    assert interior_arrivals(notes, 2, 0.25, 4.0,
                             {n.note_id: n.degree for n in notes}) == []


def check_the_median_ignores_doubtful_lengths() -> None:
    """A median pulled short by inter-onset truncations lets ordinary notes read as reposes."""
    notes = [_n(2, 55, 0.0, 1.0, 1, 5, 1.0), _n(2, 57, 1.0, 1.0, 1, 6, 1.0),
             _n(2, 59, 2.0, 0.01, 1, 7, 1.0, doubt=1)]
    assert median_duration(notes) == 1.0
