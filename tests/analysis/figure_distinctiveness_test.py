"""The vocabulary safety label (#0268, analysis_harness.md S6): a mined figure carries a
per-class distinctiveness so a grammar cannot quote one witness unremarked.

Falsifiable both ways, per the finding: a figure in every movement is `genre-general`, one in a
single movement is `distinctive-to-one-witness`, a one-movement slice labels HONESTLY rather than
the miner refusing, and the band boundary is pinned on both sides so it cannot move silently.
"""
from __future__ import annotations

from analysis.device import figure_recipes as fr


def check_a_figure_in_every_movement_is_genre_general() -> None:
    assert fr.distinctiveness(df=15, total=15) == fr.GENRE_GENERAL


def check_a_figure_in_one_movement_is_distinctive() -> None:
    assert fr.distinctiveness(df=1, total=15) == fr.DISTINCTIVE


def check_a_one_movement_slice_labels_honestly_not_refuses() -> None:
    """The must-not-reject case: with a single witness every figure is trivially in one movement,
    and the label must SAY SO (distinctive-to-one-witness) rather than the miner erroring."""
    assert fr.distinctiveness(df=1, total=1) == fr.DISTINCTIVE


def check_the_band_boundary_is_pinned_on_both_sides() -> None:
    """0.75 exactly is genre-general (>= inclusive); one witness below it is the dialect band."""
    assert fr.distinctiveness(df=75, total=100) == fr.GENRE_GENERAL     # 0.75
    assert fr.distinctiveness(df=74, total=100) == fr.DIALECT           # 0.74
    assert fr.GENRE_GENERAL_MIN_FRACTION == 0.75, "the measured boundary changed -- re-justify it"


def check_a_middle_figure_is_dialect() -> None:
    assert fr.distinctiveness(df=8, total=15) == fr.DIALECT             # 0.53, the occasional group


def check_an_unwitnessed_figure_is_unlabelled() -> None:
    assert fr.distinctiveness(df=0, total=15) is None
    assert fr.distinctiveness(df=0, total=0) is None                    # a slice that mined nothing


def check_build_emits_the_label_on_the_recipe() -> None:
    """The label reaches the emitted recipe dict, not just the pure function."""
    n_info = {"cells": 40, "pieces": 15, "runs": 40, "notes": 120, "maj": 8, "min": 7}
    rec = fr.build("F.arpeggio", [], n_info, min_cells=8, total=15)
    assert rec["distinctiveness"] == fr.GENRE_GENERAL, rec
    lone = fr.build("F.suspension", [], {**n_info, "pieces": 1}, min_cells=8, total=15)
    assert lone["distinctiveness"] == fr.DISTINCTIVE, lone
