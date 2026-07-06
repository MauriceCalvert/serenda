"""Falsifiable tests for the per-genre variation ground (genre_taxonomy.md Phase 3).

A chaconne uses the default HARMONIC ground (i-iv-V-i); a passacaglia its own
recurring BASS ground (i-iv-VII-V). These pin that the ground is genre-parameterised
(the two differ), that the default is byte-safe (chaconne unchanged), and that a
malformed ground is rejected (no silent coercion).
"""

import tempfile
from pathlib import Path

import pytest

from brief.brief_resolver import resolve
from common.constants import GROUND_DEGREES
from driver import compose
from driver_scoring import AFFECTS_DIR, GENRES_DIR


def _brief(genre: str):
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                   brief={"genre": genre, "home_key": "Am", "seed": 42})


def check_chaconne_uses_the_default_harmonic_ground() -> None:
    assert _brief("chaconne").ground_degrees == GROUND_DEGREES


def check_passacaglia_uses_a_distinct_bass_ground() -> None:
    passacaglia = _brief("passacaglia").ground_degrees
    assert passacaglia != GROUND_DEGREES, "passacaglia must differ from the chaconne ground"
    assert passacaglia == (1, 4, 7, 5)


def check_passacaglia_composes_fault_clean() -> None:
    out = Path(tempfile.mkdtemp())
    r = compose(brief_dict={"genre": "passacaglia", "home_key": "Am", "seed": 42},
                output_dir=out, total_bars=32, trace=False, humanise_profile=None)
    errs = [f for f in r.faults if f.severity == "error"]
    assert not errs, f"passacaglia has hard faults: {[(f.kind, f.detail) for f in errs]}"


def check_ground_from_brief_overrides_and_shapes_the_bass() -> None:
    # The ground is data: a brief-supplied ground reaches the plan (the model tiles
    # the body with it). A distinct ground yields a distinct piece.
    out = Path(tempfile.mkdtemp())
    a = compose(brief_dict={"genre": "chaconne", "home_key": "Am", "seed": 42,
                            "ground": [1, 4, 7, 5]}, output_dir=out, total_bars=32,
                trace=False, humanise_profile=None)
    b = compose(brief_dict={"genre": "chaconne", "home_key": "Am", "seed": 42},
                output_dir=out, total_bars=32, trace=False, humanise_profile=None)
    assert a.brief.ground_degrees == (1, 4, 7, 5)
    assert b.brief.ground_degrees == GROUND_DEGREES
    assert a.notes != b.notes, "a different ground must change the composed notes"


def check_malformed_ground_rejected() -> None:
    with pytest.raises(AssertionError, match="ground"):
        resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                brief={"genre": "chaconne", "home_key": "Am", "seed": 42,
                       "ground": [1, 4, 9, 5]})   # degree 9 is out of 1..7
