"""Cell B's minimum-duration threshold -- relocated to the keep side (Phase 2).

Cell A is the Kopfmotiv; cell B is the tail that begins at the subject's last
interior strong-beat boundary. The threshold ``MIN_CELL_B_DURATION`` -- "is this
tail long enough to be a cell at all?" -- was declared once here (#0198) and read
by two derivations: ``subject_checker_cells._extract_cell_b`` (KEEP) and
``subject_scorer_cells.score_cell_independence`` (OLD). Its permanent home is now
``subject_checker_cells`` (the surviving KEEP reader); this module re-exports it
for the OLD scorer until the OLD bucket is deleted (Phase 5).

NOT the cell CATALOGUE's ``Cell`` (``cells_types``) -- a deduplicated melodic shape
harvested from every voice for episode work, which carries its own, longer minimum
(``cells_extract.CELL_MIN_DURATION``, 3/4).
"""
from subject_generator.subject_checker_cells import MIN_CELL_B_DURATION  # noqa: F401
