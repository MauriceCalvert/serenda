"""Cell B -- the subject's SECONDARY cell -- and the threshold its two derivations share.

Cell A is the Kopfmotiv; cell B is the tail that begins at the subject's last interior
strong-beat boundary. It is derived twice in this package, over DIFFERENT windows:

* ``subject_checker_cells._extract_cell_b`` runs the boundary to the end of the subject
  and maps cell B's safe (transposition, delay) stretto pairs;
* ``subject_scorer_cells.score_cell_independence`` stops at the Kadenz and scores cell B's
  independence from cell A.

The windows differ; the MINIMUM below does not. Both ask the same question -- "is this
tail long enough to be a cell at all?" -- and both answer "no cell B" when it is not. It
was written down twice under two names (``MIN_CELL_B_DURATION`` / ``MIN_CELL_B_LENGTH``),
so a reader could not tell whether the checker and the scorer were meant to agree and
neither could be changed alone (#0198). It is one decision, so it is declared once here,
with a reach of exactly this package.

NOT the cell CATALOGUE's ``Cell`` (``cells_types``) -- a deduplicated melodic shape
harvested from every voice for episode work, which carries its own, longer minimum
(``cells_extract.CELL_MIN_DURATION``, 3/4).
"""

from fractions import Fraction

# One beat in 4/4. A strong-beat tail shorter than a crotchet is an upbeat figure, not a
# second idea: too short to state a shape the ear can weigh against the Kopfmotiv, and too
# short to be worth a stretto map.
MIN_CELL_B_DURATION: Fraction = Fraction(1, 4)
