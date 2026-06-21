"""Falsifiable fixtures for the mined-figure tonal habitat (steering spec 1.3/1.4).

The habitat (mode/key spread, chromatic fraction) routes the downstream
affect/mode congruence steer, so a mislabelled habitat would steer wrongly.
These checks reject a figure whose mode_distribution disagrees with its
occurrences, whose chromatic_fraction miscounts, or whose key_distribution
loses a tonic.
"""
from typing import List

from pipeline.emit import _habitat
from pipeline.mine import MinedFigure, Occurrence


def _occ(piece_id: int, tonic: str, mode: str, chromatic: bool) -> Occurrence:
    return Occurrence(
        piece_id=piece_id, source_file=f"BWV{900 + piece_id}.mid",
        first_bar=1, last_bar=2, is_clean=True,
        tonic=tonic, mode=mode, is_chromatic=chromatic,
    )


def _figure(occurrences: List[Occurrence]) -> MinedFigure:
    figure = MinedFigure(signature="sig", intervals=(-10, -10))
    figure.occurrences.extend(occurrences)
    return figure


def check_minor_only_sources_emit_minor_weighted_mode() -> None:
    figure = _figure([_occ(i, "D", "minor", True) for i in range(3)])
    distribution = figure.mode_distribution
    assert distribution["minor"] == 3 and distribution["major"] == 0, (
        f"all-minor sources must weight minor, got {dict(distribution)}"
    )


def check_major_only_sources_emit_major_weighted_mode() -> None:
    figure = _figure([_occ(i, "G", "major", False) for i in range(4)])
    distribution = figure.mode_distribution
    assert distribution["major"] == 4 and distribution["minor"] == 0, (
        f"all-major sources must weight major, got {dict(distribution)}"
    )


def check_mode_label_is_not_inverted() -> None:
    """Reject a habitat that swaps minor/major -- the falsifying fixture."""
    minor_figure = _figure([_occ(0, "A", "minor", False)])
    assert minor_figure.mode_distribution["minor"] == 1, "minor source mislabelled major"
    assert _habitat(minor_figure)["mode_distribution"] == {"minor": 1, "major": 0}


def check_chromatic_fraction_counts_chromatic_occurrences() -> None:
    figure = _figure([
        _occ(0, "D", "minor", True),
        _occ(1, "D", "minor", True),
        _occ(2, "D", "minor", False),
        _occ(3, "D", "minor", False),
    ])
    assert figure.chromatic_fraction == 0.5, (
        f"two of four chromatic must give 0.5, got {figure.chromatic_fraction}"
    )


def check_fully_diatonic_figure_has_zero_chromatic_fraction() -> None:
    figure = _figure([_occ(i, "C", "major", False) for i in range(3)])
    assert figure.chromatic_fraction == 0.0, "no chromatic occurrence must give 0.0"


def check_key_distribution_counts_each_tonic_with_mode_suffix() -> None:
    figure = _figure([
        _occ(0, "D", "minor", False),
        _occ(1, "D", "minor", False),
        _occ(2, "G", "minor", False),
        _occ(3, "C", "major", False),
    ])
    keys = figure.key_distribution
    assert keys == {"Dm": 2, "Gm": 1, "C": 1}, f"key_distribution wrong: {dict(keys)}"


def check_habitat_key_distribution_is_sorted_most_common_first() -> None:
    figure = _figure([
        _occ(0, "G", "minor", False),
        _occ(1, "D", "minor", False),
        _occ(2, "D", "minor", False),
    ])
    ordered = list(_habitat(figure)["key_distribution"].items())
    assert ordered[0] == ("Dm", 2), f"most common key must lead, got {ordered}"
