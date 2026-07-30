"""Falsifiable checks for the line decorator (E007), ported with the stack.

The ported behaviour (interval, contour, step/leap, degree, beat strength) is checked
alongside the two things the canonical re-keying changed: lines are grouped by STREAM,
and `mel_doubt` rides beside the melodic fields rather than replacing them.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.decorate_line import decorate_line
from corpus.tools.canonical.decorate_rows import DecoRow
from corpus.tools.canonical.quantise_rebar import MetreMap, build_metre_map


def _map(num: int, den: int) -> MetreMap:
    return build_metre_map(changes=((Fraction(0), num, den),))


_4_4 = _map(4, 4)


def _row(nid: int, stream: str, midi: int, offset: float, *, doubt: int = 0,
         bar: int | None = 1, beat: float | None = None) -> DecoRow:
    """`beat` defaults to the 4/4 denominator-unit position of `offset`, which is what the
    quantise pass would have stored for a bar starting at 0."""
    return DecoRow(note_id=nid, stream=stream, midi=midi, offset=offset, duration=0.25,
                   bar=bar, beat=(1.0 + offset * 4) if beat is None else beat,
                   duration_doubt=doubt)


def check_interval_contour_and_step_leap() -> None:
    """C4 -> E4 is +4, up, a leap; E4 -> F4 is +1, up, a step."""
    notes = [_row(1, "s", 60, 0.0), _row(2, "s", 64, 0.25), _row(3, "s", 65, 0.5)]
    got = {d.note_id: d for d in decorate_line(notes, (0, "major"), _4_4)}
    assert (got[1].mel_interval, got[1].contour, got[1].leap_or_step) == (4, "up", "leap")
    assert (got[2].mel_interval, got[2].contour, got[2].leap_or_step) == (1, "up", "step")


def check_last_note_of_a_stream_has_no_interval() -> None:
    """No successor means no claim -- None, and no doubt either."""
    notes = [_row(1, "s", 60, 0.0), _row(2, "s", 64, 0.25)]
    last = [d for d in decorate_line(notes, (0, "major"), _4_4) if d.note_id == 2][0]
    assert last.mel_interval is None and last.contour is None and last.mel_doubt == 0


def check_intervals_do_not_cross_streams() -> None:
    """REJECT the fused-line reading: two streams interleaved in time must each measure
    their OWN succession. Grouping by track alone (or not at all) gives note 1 an interval
    of +7 to the other stream's note instead of +4 to its own successor."""
    notes = [_row(1, "a", 60, 0.0), _row(2, "b", 67, 0.125), _row(3, "a", 64, 0.25)]
    got = {d.note_id: d for d in decorate_line(notes, (0, "major"), _4_4)}
    assert got[1].mel_interval == 4, "interval leaked across streams"
    assert got[1].stream == "a" and got[2].stream == "b"


def check_doubt_rides_beside_the_melodic_fields() -> None:
    """The ruling is 'decorate everything, flag the doubt' -- the interval must still be
    PRESENT on a doubtful note here. Withholding is the read edge's job, not this pass's."""
    notes = [_row(1, "s", 60, 0.0, doubt=1), _row(2, "s", 64, 0.25)]
    first = [d for d in decorate_line(notes, (0, "major"), _4_4) if d.note_id == 1][0]
    assert first.mel_doubt == 1
    assert first.mel_interval == 4, "the pass withheld a value it was told to emit"


def check_chord_partner_is_doubtful() -> None:
    """Two notes of one stream at the same onset: the interval is vertical, not melodic."""
    notes = [_row(1, "s", 60, 0.0), _row(2, "s", 64, 0.0)]
    first = [d for d in decorate_line(notes, (0, "major"), _4_4) if d.note_id == 1][0]
    assert first.mel_doubt == 1


def check_degree_is_relative_to_the_home_key() -> None:
    """In D major, F#4 is degree 3 unaltered; in D minor it is degree 3 raised."""
    notes = [_row(1, "s", 66, 0.0), _row(2, "s", 62, 0.25)]
    major = [d for d in decorate_line(notes, (2, "major"), _4_4) if d.note_id == 1][0]
    minor = [d for d in decorate_line(notes, (2, "minor"), _4_4) if d.note_id == 1][0]
    assert (major.degree, major.inflection) == (3, 0)
    assert (minor.degree, minor.inflection) == (3, 1)


def check_beat_strength_follows_the_metre_in_effect() -> None:
    """The metre in force decides which positions are strong: beat 3 is the strong
    half-bar of 4/4 (0.75) but an ordinary beat in 3/4 (0.5)."""
    notes = [_row(1, "s", 60, 0.0, beat=1.0), _row(2, "s", 62, 0.5, beat=3.0)]
    in_four = [d for d in decorate_line(notes, (0, "major"), _map(4, 4)) if d.note_id == 2][0]
    in_three = [d for d in decorate_line(notes, (0, "major"), _map(3, 4)) if d.note_id == 2][0]
    assert in_four.beat_strength == 0.75
    assert in_three.beat_strength == 0.5


def check_bar_resting_on_its_downbeat_is_measured_from_the_bar_line() -> None:
    """REGRESSION for #0214. The bar is silent until beat 3, so the old code -- which took
    a bar's origin to be its earliest sounding note -- read that note as a DOWNBEAT (1.0).
    Reading the stored beat instead gives the truth: the strong half-bar, 0.75.

    This is the case that matters in practice: any imitative texture has voices entering
    mid-bar, and a stream is silent whenever its line is. Getting it wrong inverts strong
    and weak, which is the distinction metricConsonance and the suspension detectors rest
    on.
    """
    late = [_row(1, "s", 60, 0.5, beat=3.0), _row(2, "s", 62, 0.75, beat=4.0)]
    got = [d for d in decorate_line(late, (0, "major"), _map(4, 4)) if d.note_id == 1][0]
    assert got.beat_strength == 0.75, "bar origin regressed to note-inference (#0214)"
    assert got.on_beat == 1


def check_offbeat_is_weak() -> None:
    """A subdivision between beats: 0.25, and not on-beat."""
    notes = [_row(1, "s", 60, 0.125, beat=1.5), _row(2, "s", 62, 0.25, beat=2.0)]
    got = [d for d in decorate_line(notes, (0, "major"), _map(4, 4)) if d.note_id == 1][0]
    assert got.beat_strength == 0.25 and got.on_beat == 0


def check_unusable_metre_withholds_metric_decoration() -> None:
    """The corpus stores bar/beat NULL for 24 movements whose metre it cannot trust
    (4.95% of notes). Decoration must WITHHOLD there, never default to 4/4 -- that
    default is the S0 sin this corpus exists to retire. Melody and degree still land."""
    notes = [DecoRow(1, "s", 60, 0.0, 0.25, None, None, 0),
             DecoRow(2, "s", 64, 0.25, 0.25, None, None, 0)]
    got = [d for d in decorate_line(notes, (0, "major"), _map(4, 4)) if d.note_id == 1][0]
    assert got.beat_strength is None and got.on_beat is None
    assert got.mel_interval == 4 and got.degree == 1, "melodic decoration was lost too"


def check_unusable_metre_map_also_withholds() -> None:
    """The other half of the same refusal: the notes carry a beat but the source's metre
    map is unusable, so the segment that beat belongs to is unknown."""
    unusable = build_metre_map(changes=())
    assert not unusable.usable, "fixture no longer exercises the unusable path"
    got = decorate_line([_row(1, "s", 60, 0.0), _row(2, "s", 64, 0.25)], (0, "major"),
                        unusable)[0]
    assert got.beat_strength is None and got.on_beat is None


