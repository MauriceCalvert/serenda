"""Regression for #0091: dense intermediate cadences must not double-book a
development-entry bar.

For genre fugue_2 / Am / seed 42 the intermediate cadences land at bars 27,
32, 35 (each 2 bars) with entry_bars=3, forming a cadence wall over bars
31-35. The old development scheduler shifted cadence-32's entry earlier to
clear the wall but ignored already-placed entries, walking it onto
cadence-27's entry at bar 28; the hard assert post-condition then aborted the
whole compose. The scheduler now avoids placed bars at source and the
post-condition logs-and-drops instead of aborting. This test composes the
exact repro brief; before the fix it raised
``AssertionError: entries at bars 28 and 28 overlap``.
"""

from __future__ import annotations

from pathlib import Path

from driver import compose


def check_dense_cadence_fugue_composes_without_overlap(tmp_path: Path) -> None:
    result = compose(
        brief_dict={
            "genre": "fugue_2",
            "affect": "Klage",
            "home_key": "Am",
            "tension_curve": "arch",
            "seed": 42,
        },
        output_dir=tmp_path,
        total_bars=None,
        trace=False,
        humanise_profile=None,
    )
    assert result.note_path is not None and result.note_path.exists(), (
        "compose produced no .note for the #0091 dense-cadence fugue_2 brief; "
        "the development entry scheduler must not double-book a bar"
    )
