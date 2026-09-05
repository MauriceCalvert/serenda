"""SEQUENCED cells -- Fortspinnung as vocabulary (spec S4.1).

Bob's *"the idea disappears after bar 7"* traced to a vocabulary in which nothing RESTATES a placed
cell transposed: however the span schedule was drawn, the solver could only choose material at
pitch. A `seq` cell is a head restated a fixed diatonic step down; it is one more candidate, gated
like every other, and a span drawn `seq` merely orders those cheapest.
"""

from fractions import Fraction

import pytest

from canon.canon_cost import candidate_cost
from canon.canon_vocab import cell_family, cell_vocabulary
from canon.canon_vocab_seq import sequenced, sequenced_cells
from common.domain_canon import CELL_FAMILIES, SolverWeights
from weave.weave_line import WeaveLine, sliced

_Q = Fraction(1, 4)
_S = Fraction(1, 16)


def _subject(n: int = 4, dur: Fraction = _Q) -> WeaveLine:
    return WeaveLine(tuple(range(1, n + 1)), (dur,) * n, tuple(range(n)), "S")


# ---- the operator -----------------------------------------------------------------------------

def check_a_sequence_restates_the_head_an_exact_step_down() -> None:
    head = sliced(_subject(3), 0, 3)
    line = sequenced(cell=head, step=1, reps=3)
    assert len(line.degrees) == 9
    assert line.pitch_levels == (0, 1, 2, -1, 0, 1, -2, -1, 0)
    assert line.durations == head.durations * 3
    assert line.name == "S[0:3]~seq(-1x3)"


def check_a_sequence_keeps_the_cell_s_own_breath() -> None:
    """A sequence restates the motif; it does not re-time it, and it does not fill in its rest."""
    head = WeaveLine((1, 2), (_Q, _Q), (0, 1), "S[0:2]", (_Q, Fraction(1, 8)))
    line = sequenced(cell=head, step=2, reps=2)
    assert line.sounding == (_Q, Fraction(1, 8), _Q, Fraction(1, 8))


def check_a_degenerate_sequence_refuses() -> None:
    head = sliced(_subject(3), 0, 3)
    with pytest.raises(AssertionError, match="descends by at least one"):
        sequenced(cell=head, step=0, reps=2)
    with pytest.raises(AssertionError, match="at least two statements"):
        sequenced(cell=head, step=1, reps=1)


# ---- the family --------------------------------------------------------------------------------

def check_a_sequenced_cell_reads_as_its_own_family() -> None:
    """It is built from a head slice, so it carries `[0:` too -- and what it IS is a sequence."""
    assert cell_family("S[0:3]~seq(-1x2)") == "seq"
    assert cell_family("S[0:3]") == "head"
    assert cell_family("S[1:4]") == "tail"
    assert cell_family("CS1[0:3]") == "cs"
    assert "seq" in CELL_FAMILIES


def check_a_linked_sequenced_cell_is_still_a_sequence() -> None:
    assert cell_family("S[0:3]~seq(-1x2)~+1") == "seq"


# ---- the vocabulary -----------------------------------------------------------------------------

def check_a_four_note_subject_gains_one_sequence_per_head() -> None:
    """Heads of two, three and four notes; a five-note head does not exist in a four-note line."""
    cells = sequenced_cells(subject=_subject(4), sequences=((1, 2),), min_notes=2, run_cap=0)
    assert len(cells) == 3
    assert [c.name for c in cells] == ["S[0:2]~seq(-1x2)", "S[0:3]~seq(-1x2)", "S[0:4]~seq(-1x2)"]


def check_the_head_length_is_capped_at_five_notes() -> None:
    cells = sequenced_cells(subject=_subject(8), sequences=((1, 2),), min_notes=2, run_cap=0)
    assert len(cells) == 4                       # heads of 2, 3, 4, 5 -- never longer


def check_a_sequence_over_the_run_cap_is_absent() -> None:
    """Three restatements of a fast head make ONE long fast run across their seams -- exactly the
    unbroken passage the breathing cap exists to refuse (design 11.5)."""
    fast = _subject(3, dur=_S)
    assert sequenced_cells(subject=fast, sequences=((1, 3),), min_notes=2, run_cap=4) == ()
    assert sequenced_cells(subject=fast, sequences=((1, 3),), min_notes=2, run_cap=0)


def check_the_vocabulary_without_sequences_is_unchanged() -> None:
    """`sequences=()` is the default, so every caller that has not adopted them is byte-identical."""
    plain = cell_vocabulary(subject=_subject(4))
    assert all(cell_family(c.name) != "seq" for c in plain)
    spun = cell_vocabulary(subject=_subject(4), sequences=((1, 2),))
    assert [c.name for c in spun[:len(plain)]] == [c.name for c in plain]
    assert len(spun) == len(plain) + 3


# ---- the cost ------------------------------------------------------------------------------------

def check_a_span_drawn_seq_orders_a_seq_cell_cheapest_on_a_tie() -> None:
    """The family preference is the engine's one lever on WHICH material sounds WHERE; when the soft
    counts tie it must be what separates the candidates."""
    weights = SolverWeights(node_budget=10, w_clash=1.0, w_arch=0.25, w_fidelity=0.1,
                                max_fast_run=0)
    in_family = candidate_cost(weights=weights, soft_clashes=1, unisons=0, seat_distance=1,
                               in_family=True)
    out_of_family = candidate_cost(weights=weights, soft_clashes=1, unisons=0, seat_distance=1,
                                   in_family=False)
    assert in_family < out_of_family
