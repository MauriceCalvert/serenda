"""Fixtures for per-composer emission and full-provenance examples (spec 1.2/1.4).

Falsifiable points:
  - provenance.examples must list EVERY occurrence (not one), reproducibly
    sorted -- reject an emitter that keeps a single example.
  - entry names must carry the composer prefix -- reject a flat namespace that
    would collide when several pool files are unioned.
  - a target-distinctive figure must rank into the TARGET composer's file and be
    absent from another composer's -- reject a non-per-composer split.
"""
import os
import tempfile
from collections import Counter
from typing import Tuple

import yaml

from pipeline.collect import score_against_others
from pipeline.distinctiveness import ScoredFigure
from pipeline.emit import _entry, write_candidates
from pipeline.mine import MinedFigure, Occurrence


def _figure(signature: str, intervals: Tuple[int, ...], count: int) -> MinedFigure:
    figure = MinedFigure(signature=signature, intervals=intervals)
    for piece_id in range(count):
        figure.occurrences.append(Occurrence(
            piece_id=piece_id, source_file=f"{signature}_BWV{800 + piece_id}.mid",
            first_bar=1, last_bar=2, is_clean=True,
            tonic="D", mode="minor", is_chromatic=(intervals[0] < 0),
        ))
    figure.clean_fine = Counter({(0.125,) * (len(intervals) + 1): count})
    return figure


def _scored(figure: MinedFigure) -> ScoredFigure:
    return ScoredFigure(
        figure=figure, own_count=figure.count, own_pieces=figure.num_pieces,
        baseline_count=0, freq_own=1.0, freq_baseline=0.0,
        distinctiveness=1.0, rank=float(figure.count),
    )


def check_examples_lists_every_occurrence_sorted() -> None:
    figure = MinedFigure(signature="sig", intervals=(-10, -10))
    figure.clean_fine = Counter({(0.125, 0.125, 0.125): 3})
    # deliberately out of order so the sort is exercised
    for piece_id in (3, 1, 2):
        figure.occurrences.append(Occurrence(
            piece_id=piece_id, source_file=f"BWV{piece_id}.mid",
            first_bar=piece_id, last_bar=piece_id + 1, is_clean=True,
            tonic="D", mode="minor", is_chromatic=False,
        ))
    examples = _entry(_scored(figure))["provenance"]["examples"]
    assert len(examples) == 3, f"examples must list all 3 occurrences, got {len(examples)}"
    assert [e["bars"] for e in examples] == ["1-2", "2-3", "3-4"], (
        f"examples must be sorted by (piece_id, first_bar): {[e['bars'] for e in examples]}"
    )
    assert all(set(e) == {"bwv", "source_file", "bars", "clean", "tonic", "mode"} for e in examples)


def check_entry_names_carry_composer_prefix() -> None:
    scored = [_scored(_figure("lamento", (-10, -10), 5))]
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "scarlatti_head_gestures.yaml")
        write_candidates(scored, out, top_n=4, name_prefix="scarlatti")
        with open(out, encoding="utf-8") as handle:
            document = yaml.safe_load(handle)
    assert document, "expected at least one emitted entry"
    assert all(name.startswith("scarlatti_") for name in document), (
        f"every entry must carry the composer prefix: {list(document)}"
    )


def check_distinctive_figure_lands_in_target_composer_only() -> None:
    """The per-composer split: a Bach-distinctive lamento must rank top of Bach's
    list and be absent from Scarlatti's (Scarlatti never plays it)."""
    lamento = ("lamento", (-5, -5, -5))
    scale = ("scale", (10, 10, 10))
    bach = ({lamento[0]: _figure(*lamento, 20), scale[0]: _figure(*scale, 40)}, 1000)
    scarlatti = ({scale[0]: _figure(*scale, 40)}, 1000)

    bach_scored = score_against_others(bach, [scarlatti], min_occurrences=3, min_pieces=3)
    scar_scored = score_against_others(scarlatti, [bach], min_occurrences=3, min_pieces=3)

    bach_sigs = [s.figure.signature for s in bach_scored]
    scar_sigs = [s.figure.signature for s in scar_scored]
    assert bach_sigs[0] == "lamento", f"lamento must top Bach's file, got {bach_sigs}"
    assert "lamento" not in scar_sigs, "lamento must be absent from Scarlatti's file"
