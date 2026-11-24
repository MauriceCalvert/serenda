"""Register-plan regressions for woven stretto octave seats."""
from dataclasses import replace

from weave.weave_complex import example_a
from weave.weave_place import realized_midis
from weave.weave_stretto_seats import subject_seats


def check_equal_centres_still_admit_separated_subject_lines() -> None:
    base = example_a()
    cx = replace(base, bands=dict.fromkeys(base.parts.order, (41, 84)),
                 centres=dict.fromkeys(base.parts.order, 62), apex={0: 78, 1: 78, 2: 64})
    lead, follower = cx.parts.foundation, cx.parts.first
    subject = cx.lines[0]
    seats = subject_seats(cx=cx, answer=subject, lead=lead, follower=follower, level=0)
    assert any(lo < fo for lo, fo in seats)
    for lo, fo in seats:
        pitches = realized_midis(subject, cx.key, lo, 0)
        assert max(pitches) <= cx.apex[lead]
        assert pitches[0] <= realized_midis(subject, cx.key, fo, 0)[0]
    blocked = replace(cx, apex={**cx.apex, lead: cx.bands[lead][0]})
    assert not subject_seats(cx=blocked, answer=subject, lead=lead, follower=follower, level=0)
