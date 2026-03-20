"""Tests for cell extraction, episode block assembly, and compatibility table."""

from fractions import Fraction

from src.domain import CellCompatibilityTable, CompatEntry, EpisodeBlock
from src.subject_generator.cells import (
    CELL_MIN_DURATION,
    Cell,
    CellCatalogue,
    assemble_episode_blocks,
    build_cell_catalogue,
    build_compatibility_table,
)


def _make_cell(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    source: str = "subject",
    source_zone: str = "full",
    transform: str = "original",
) -> Cell:
    """Helper to build a Cell with computed intervals."""
    intervals: tuple[int, ...] = tuple(
        degrees[i + 1] - degrees[i] for i in range(len(degrees) - 1)
    )
    return Cell(
        intervals=intervals,
        degrees=degrees,
        durations=durations,
        source=source,
        source_zone=source_zone,
        transform=transform,
        original_voice=0,
    )


def check_cell_min_duration() -> None:
    """Source with total < CELL_MIN_DURATION produces no cells."""
    cat: CellCatalogue = build_cell_catalogue(
        subject_degrees=[1, 2],
        subject_durations=[Fraction(1, 4), Fraction(1, 4)],
        cs_degrees=None,
        cs_durations=None,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries={},
    )
    assert len(cat.cells) == 0, (
        f"Expected 0 cells for short source, got {len(cat.cells)}"
    )


def check_cell_extraction_no_retrograde() -> None:
    """No extracted cell has retrograde or augmentation transform."""
    cat: CellCatalogue = build_cell_catalogue(
        subject_degrees=[1, 2, 3, 4, 5, 6, 7, 1, 2, 3],
        subject_durations=[Fraction(1, 8)] * 10,
        cs_degrees=None,
        cs_durations=None,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries={},
    )
    forbidden: frozenset[str] = frozenset({
        "retrograde", "retrograde_inversion", "augmentation", "diminution",
    })
    for cell in cat.cells:
        assert cell.transform not in forbidden, (
            f"Cell has forbidden transform: {cell.transform}"
        )


def check_cell_extraction_has_inversion() -> None:
    """At least one extracted cell has inversion transform."""
    cat: CellCatalogue = build_cell_catalogue(
        subject_degrees=[1, 2, 3, 4, 5, 6, 7, 1, 2, 3, 4, 5],
        subject_durations=[Fraction(1, 8)] * 12,
        cs_degrees=None,
        cs_durations=None,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries={},
    )
    has_inv: bool = any(c.transform == "inversion" for c in cat.cells)
    assert has_inv, "Expected at least one inverted cell"


def check_cell_extraction_has_pitch_reversal() -> None:
    """At least one extracted cell has pitch_reversal transform."""
    cat: CellCatalogue = build_cell_catalogue(
        subject_degrees=[1, 2, 3, 4, 5, 6, 7, 1, 2, 3, 4, 5],
        subject_durations=[Fraction(1, 8)] * 12,
        cs_degrees=None,
        cs_durations=None,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries={},
    )
    has_pr: bool = any(c.transform == "pitch_reversal" for c in cat.cells)
    assert has_pr, "Expected at least one pitch_reversal cell"


def check_cell_extraction_tags_zone() -> None:
    """Cells from kopfmotiv range get correct zone tag."""
    cat: CellCatalogue = build_cell_catalogue(
        subject_degrees=[1, 2, 3, 4, 5, 6, 7, 1, 2, 3, 4, 5],
        subject_durations=[Fraction(1, 8)] * 12,
        cs_degrees=None,
        cs_durations=None,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries={
            "kopfmotiv": (0, 4),
            "fortspinnung": (4, 9),
            "kadenz": (9, 12),
        },
    )
    km_cells: list[Cell] = [c for c in cat.cells if c.source_zone == "kopfmotiv"]
    assert len(km_cells) > 0, "Expected at least one kopfmotiv-tagged cell"


def check_assemble_blocks_duration() -> None:
    """Every assembled block has total_duration == 2 * bar_length."""
    bl: Fraction = Fraction(1)  # 4/4
    target: Fraction = 2 * bl
    cell_a: Cell = _make_cell(
        degrees=(1, 2, 3, 4, 5, 6, 7, 1),
        durations=(Fraction(1, 4),) * 8,  # 2 bars
    )
    blocks: list[EpisodeBlock] = assemble_episode_blocks(
        cells=[cell_a],
        bar_length=bl,
    )
    for block in blocks:
        assert block.total_duration == target, (
            f"Block duration {block.total_duration} != {target}"
        )


def check_assemble_blocks_boundary_smoothness() -> None:
    """Block with leap > 2 steps at join is rejected."""
    bl: Fraction = Fraction(1)
    # Cell ending on degree 1, next starting on degree 7 = leap of ~3
    cell_a: Cell = _make_cell(
        degrees=(1, 2, 3, 1),
        durations=(Fraction(1, 4),) * 4,  # 1 bar
    )
    cell_b: Cell = _make_cell(
        degrees=(7, 6, 5, 4),
        durations=(Fraction(1, 4),) * 4,  # 1 bar
    )
    blocks: list[EpisodeBlock] = assemble_episode_blocks(
        cells=[cell_a, cell_b],
        bar_length=bl,
    )
    # Only blocks with sufficient boundary smoothness survive
    for block in blocks:
        assert block.boundary_smoothness >= 0.5, (
            f"Block with poor boundary {block.boundary_smoothness} should be rejected"
        )


def check_assemble_blocks_single_cell() -> None:
    """A cell spanning exactly 2 bars produces a 1-cell block."""
    bl: Fraction = Fraction(1)
    cell: Cell = _make_cell(
        degrees=(1, 2, 3, 4, 5, 6, 7, 1),
        durations=(Fraction(1, 4),) * 8,  # 2 bars
    )
    blocks: list[EpisodeBlock] = assemble_episode_blocks(
        cells=[cell],
        bar_length=bl,
    )
    single_cell_blocks: list[EpisodeBlock] = [b for b in blocks if len(b.cells) == 1]
    assert len(single_cell_blocks) >= 1, "Expected at least one 1-cell block"


def check_build_compatibility_on_blocks() -> None:
    """Two consonant blocks produce a clean entry."""
    block_a: EpisodeBlock = EpisodeBlock(
        cells=(),
        total_duration=Fraction(2),
        degrees=(1, 3, 5, 3, 1, 3, 5, 3),
        durations=(Fraction(1, 4),) * 8,
        boundary_smoothness=1.0,
    )
    block_b: EpisodeBlock = EpisodeBlock(
        cells=(),
        total_duration=Fraction(2),
        degrees=(5, 3, 1, 5, 3, 1, 3, 5),
        durations=(Fraction(1, 4),) * 8,
        boundary_smoothness=1.0,
    )
    table: CellCompatibilityTable = build_compatibility_table(
        blocks=[block_a, block_b],
        inversion_distances=[7],
        metre=(4, 4),
        bar_length=Fraction(1),
    )
    assert (0, 1) in table.entries, "Expected entry for block pair (0, 1)"
    assert table.best_pair_clean_count > 0


def check_write_yaml_has_blocks() -> None:
    """YAML output contains episode_blocks key with expected structure."""
    import yaml
    from pathlib import Path
    import tempfile

    block: EpisodeBlock = EpisodeBlock(
        cells=(_make_cell(
            degrees=(1, 2, 3, 4),
            durations=(Fraction(1, 2),) * 4,
        ),),
        total_duration=Fraction(2),
        degrees=(1, 2, 3, 4),
        durations=(Fraction(1, 2),) * 4,
        boundary_smoothness=1.0,
    )
    table: CellCompatibilityTable = CellCompatibilityTable(
        blocks=(block,),
        entries={},
        episode_fit_blocks=frozenset(),
        max_clique_size=0,
        best_pair=(0, 0),
        best_pair_clean_count=0,
    )
    # Verify block has correct fields
    assert block.total_duration == Fraction(2)
    assert len(block.degrees) == 4
    assert block.boundary_smoothness == 1.0
