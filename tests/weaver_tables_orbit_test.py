"""The orbit table loops the complex's second statement at the complex's OWN length (`weaver_tables.orbit`): a
two-bar subject's second statement starting one bar in ran into the first (organ trio, 2-bar trial, 2026-10-04:
"orb2/v0.n0@1 runs into orb/v0.n5@1").

Must-reject (E007): a second statement at any onset but the complex's length."""
from dataclasses import replace
from fractions import Fraction

import pytest

from weave import weaver_tables
from weave.weave_complex import example_a
from weave.weave_note import Placed


def check_the_second_statement_follows_at_the_complex_length(monkeypatch: pytest.MonkeyPatch) -> None:
    onsets: list[Fraction] = []

    def recorded(*, cx, order, level, onset, prov):
        onsets.append(onset)
        return [Placed(pitch=60 if prov == "orb" else 64, onset=onset, duration=Fraction(1, 4), voice=0, degree=1,
                       role="S", prov=prov, local_key=cx.key)]
    monkeypatch.setattr(weaver_tables, "entry_notes", recorded)
    cx = example_a()
    weaver_tables._ORBIT_MEMO.clear()
    weaver_tables.orbit(replace(cx, metre=(2, 4)))   # a bar of 1/2: the old one-bar loop would start at 1/2
    span = cx.lines[0].total
    assert onsets and set(onsets) == {Fraction(0), span}, onsets
