"""Falsifiable tests for the compound/unusual-metre dance occasions (#0136).

genre_taxonomy.md Phase 3 placed the unusual-metre dances in the legality matrix
but blocked their presets on cadence-realisation templates for their metres
(data/cadences/templates.yaml covered 3/4 and 4/4 only). #0136 authored the 3/8,
6/8, 6/4 and 3/2 cadence templates (and extended L006's cadential broadening to
the 3/2 full-bar tonic of the wide metres), so the PERIODIC dances now ship:

  - passepied (3/8), loure (6/4), hornpipe (3/2)

Each must compose FAULT-CLEAN in both modes -- the reject condition is any
error-severity fault (a bad template duration sum, a strong-beat clang, a cadence
that will not realise). The gigue (6/8, imitative) and the canon strict-imitation
invariant remain (see the finding); they are NOT asserted here.
"""

from pathlib import Path

import pytest

from driver import compose

_METRE_DANCES: tuple[tuple[str, tuple[int, int]], ...] = (
    ("passepied", (3, 8)),
    ("loure", (6, 4)),
    ("hornpipe", (3, 2)),
)


@pytest.mark.parametrize("occasion,metre", _METRE_DANCES)
@pytest.mark.parametrize("home_key", ["C", "Am"])
def check_compound_metre_dance_composes_fault_clean(
    occasion: str, metre: tuple[int, int], home_key: str, tmp_path: Path,
) -> None:
    result = compose(
        brief_dict={"occasion": occasion, "home_key": home_key, "seed": 42},
        output_dir=tmp_path, total_bars=None, trace=False, humanise_profile=None,
    )
    assert result.note_path is not None and result.note_path.exists(), (
        f"{occasion} {home_key} produced no .note"
    )
    errors = [f for f in result.faults if f.severity == "error"]
    assert not errors, (
        f"{occasion} {home_key} must be fault-clean; got {len(errors)}: "
        f"{errors[0].kind} {errors[0].detail}" if errors else ""
    )
