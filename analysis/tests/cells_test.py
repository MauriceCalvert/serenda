"""Falsifiable tests for T5 cell mining + distinctiveness (spec T5 / S3, E007)."""
from __future__ import annotations

from analysis.interpret.cells import Occurrence, cells, idf, label


def check_ngram_extraction_and_span() -> None:
    ivs = [2, 2, -1, None]
    offs = [0.0, 0.25, 0.5, 0.75]
    # one 3-gram over notes 0..3 (span 0.0->0.75); the trailing None ends the voice line.
    assert cells(ivs, offs) == [Occurrence((2, 2, -1), 0.0, 0.75)]


def check_segmentation_skips_voice_boundary() -> None:
    ivs = [2, 2, -1, None, 3, 4, 5, 6]
    offs = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75]
    out = cells(ivs, offs)
    # reject fixture: no cell straddles the None (the boundary between two voice lines).
    assert [o.intervals for o in out] == [(2, 2, -1), (3, 4, 5)]
    assert out[0].off_lo == 0.0 and out[0].off_hi == 0.75


def check_single_witness_is_distinctive() -> None:
    assert label(1, 100) == "distinctive"
    assert abs(idf(1, 100) - 4.60517) < 1e-4
    assert label(1, 100) != "genre-general"          # reject: a df=1 cell is not a cliche


def check_ubiquitous_is_genre_general() -> None:
    assert label(100, 100) == "genre-general" and idf(100, 100) == 0.0
    assert label(5, 100) == "genre-general"          # exactly the 5% cut
    assert label(4, 100) == "distinctive"            # reject: just under the cut flips


def check_label_is_df_only_ignores_tf() -> None:
    # the load-bearing guard: label() takes only (df, N) -- no term-frequency parameter,
    # so a single-witness cell repeated many times cannot be demoted from distinctive.
    assert label(1, 500) == "distinctive"
