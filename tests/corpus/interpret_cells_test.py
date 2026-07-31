"""Falsifiable tests for T5 cell mining + distinctiveness (Tier 2, T5 / SPEC section 3, E007)."""
from __future__ import annotations

from corpus.tools.canonical.interpret_cells import Occurrence, cells, idf, label


def check_ngram_extraction_and_span() -> None:
    ivs = [2, 2, -1, None]
    offs = [0.0, 0.25, 0.5, 0.75]
    # one 3-gram over notes 0..3 (span 0.0->0.75); the trailing None ends the stream.
    assert cells(ivs, offs, [0, 0, 0, 0]) == [Occurrence((2, 2, -1), 0.0, 0.75)]


def check_segmentation_skips_stream_boundary() -> None:
    ivs = [2, 2, -1, None, 3, 4, 5, 6]
    offs = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75]
    out = cells(ivs, offs, [0] * 8)
    # reject fixture: no cell straddles the None (the boundary between two lines).
    assert [o.intervals for o in out] == [(2, 2, -1), (3, 4, 5)]
    assert out[0].off_lo == 0.0 and out[0].off_hi == 0.75


def check_a_doubtful_interval_drops_only_its_windows() -> None:
    """The forcing function, at cell granularity. A doubtful interval is harmonic (a chord
    partner shares the onset) or spans an overlapped gate, so a cell built on it is not a
    melodic cell -- but the LINE does not end there, which is why the doubt drops windows
    rather than segmenting. Reading the strict policy instead would end the line at every
    chord and shred a keyboard stream into fragments."""
    ivs = [2, 2, -1, 3, 4, 5, 6]
    offs = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]
    clean = [o.intervals for o in cells(ivs, offs, [0] * 7)]
    assert clean == [(2, 2, -1), (2, -1, 3), (-1, 3, 4), (3, 4, 5)]
    # note 3's interval is doubtful, so the three windows spanning it go and the one that does
    # not -- the opening (2, 2, -1) -- stays.
    doubted = [o.intervals for o in cells(ivs, offs, [0, 0, 0, 1, 0, 0, 0])]
    assert doubted == [(2, 2, -1)]
    # ...and the LINE is not cut: in a longer stream the cells past the doubt still appear, which
    # is exactly the difference between dropping windows and segmenting.
    longer = [o.intervals for o in cells(ivs + [7, 8], offs + [1.75, 2.0],
                                        [0, 0, 0, 1, 0, 0, 0, 0, 0])]
    assert longer == [(2, 2, -1), (4, 5, 6), (5, 6, 7)], (
        "the doubt cut the line instead of dropping only the windows that span it")


def check_mismatched_input_lengths_are_rejected() -> None:
    """REJECT: three parallel lists that are not parallel. They share one axis by
    construction upstream, so a length mismatch means someone built them separately."""
    import pytest
    with pytest.raises(AssertionError, match="one offset and one doubt flag"):
        cells([2, 2, -1], [0.0, 0.25, 0.5], [0, 0])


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
