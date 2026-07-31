"""The four duration branches -- fill, rest, F1, F2 (POP section 4b).

Split from canonical_quantise_test at M008. Each check drives one branch directly with
a chosen GateModel, so a branch's doubt rule is pinned in isolation from the DB. The
governing fact throughout: `release_tick - onset_tick` is a GATE TIME, never notation.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from corpus.tools.canonical.quantise_duration import recover_final, recover_interior
from corpus.tools.canonical.quantise_gate import IRREGULAR, GateModel
from corpus.tools.canonical.quantise_notated import NOTATED_SET, nearest_notated

_PPQ = 480
_IRREGULAR_MODEL = GateModel(delta=0, valid=False, constant=IRREGULAR)


def _valid(delta: int, *, constant: int = 0) -> GateModel:
    """A source whose articulation constant means something (quantise_gate)."""
    return GateModel(delta=delta, valid=True, constant=constant)


def check_rest_branch_uses_a_notated_value_under_the_ioi() -> None:
    # gate says a 1/8, the IOI is a 1/4: an 1/8 rest follows.
    rec = recover_interior(ioi=_PPQ, gate=_PPQ // 2, model=_valid(0), ppq=_PPQ)
    assert rec.duration == Fraction(1, 8)
    assert rec.duration in NOTATED_SET and rec.doubt == 0


def check_fill_branch_is_never_doubtful() -> None:
    rec = recover_interior(ioi=_PPQ, gate=_PPQ - 3, model=_valid(3), ppq=_PPQ)
    assert rec.duration == Fraction(1, 4) and rec.doubt == 0


def check_final_note_at_the_source_end_uses_the_raw_gate() -> None:
    """F1 (M17): the gate is EVIDENCE, and here it checks out -- it lands exactly on
    a notated 1/2, so the value is confident."""
    rec = recover_final(gate=_PPQ * 2, model=_valid(17, constant=192), ppq=_PPQ,
                        is_source_final=True, cap_ticks=_PPQ * 2)
    assert rec.duration == Fraction(1, 2) and rec.doubt == 0


def check_f1_is_doubtful_when_the_gate_does_not_check_out() -> None:
    """REJECT of the retired premise (M17): "the gate fills to the end" is refuted --
    only 51.3% of finals gate exactly, 19.2% fall below half. A final whose gate sits
    nowhere near a notated value must be recorded as a guess, not asserted."""
    rec = recover_final(gate=_PPQ * 2 - _PPQ // 3, model=_valid(1, constant=192),
                        ppq=_PPQ, is_source_final=True, cap_ticks=_PPQ * 2)
    assert rec.doubt == 1


def check_f1_of_an_irregular_source_is_always_doubtful() -> None:
    """D6: a source with no articulation constant has nothing to check the gate
    against, so its finals may never mint confidence -- even on an exact gate."""
    rec = recover_final(gate=_PPQ * 2, model=_IRREGULAR_MODEL, ppq=_PPQ,
                        is_source_final=True, cap_ticks=_PPQ * 2)
    assert rec.duration == Fraction(1, 2) and rec.doubt == 1


def check_rest_branch_of_an_irregular_source_is_always_doubtful() -> None:
    """The rest estimate leans on gate + delta; with an irregular model that delta is
    meaningless, so the value is a guess however well the leftover notates."""
    rec = recover_interior(ioi=_PPQ, gate=_PPQ // 2, model=_IRREGULAR_MODEL, ppq=_PPQ)
    assert rec.duration == Fraction(1, 8) and rec.doubt == 1


def check_fill_branch_of_an_irregular_source_stays_confident() -> None:
    """The fill value is the IOI, which the gate never touched -- the one branch an
    irregular model does not taint."""
    rec = recover_interior(ioi=_PPQ, gate=_PPQ, model=_IRREGULAR_MODEL, ppq=_PPQ)
    assert rec.duration == Fraction(1, 4) and rec.doubt == 0


def check_a_stream_that_drops_out_early_is_capped() -> None:
    """F2: the rest rule, capped at what is left of the source."""
    rec = recover_final(gate=_PPQ // 2, model=_valid(0), ppq=_PPQ,
                        is_source_final=False, cap_ticks=_PPQ)
    assert rec.duration <= Fraction(1, 4)


def check_an_f2_cap_shorter_than_the_gate_is_refused() -> None:
    """REJECT: end_of_sound is the max over onset+gate, so the cap can never be
    shorter than this note's own gate. Silently taking the larger would hide a
    caller bug behind a plausible number."""
    with pytest.raises(AssertionError, match="shorter than the note's own gate"):
        recover_final(gate=_PPQ * 8, model=_valid(0), ppq=_PPQ,
                      is_source_final=False, cap_ticks=_PPQ)


def check_a_held_note_truncated_to_the_ioi_is_marked_doubtful() -> None:
    """A sustained note shares its (track, channel) stream with the line moving above
    it, so its IOI is not its value. The duration is a truncation and durationDoubt is
    what says so (measured: 3.35% of interior notes). This is the PERMANENT reading --
    the corpus separates no lines (SPEC section 4) -- so `durationDoubt = 0` is how a reader
    recovers agogic length, not a stopgap until a separator lands."""
    held = recover_interior(ioi=_PPQ // 4, gate=_PPQ * 2, model=_valid(0), ppq=_PPQ)
    assert held.duration == Fraction(1, 16) and held.doubt == 1
    clean = recover_interior(ioi=_PPQ, gate=_PPQ, model=_valid(0), ppq=_PPQ)
    assert clean.duration == Fraction(1, 4) and clean.doubt == 0


def check_a_hair_of_gate_overshoot_is_not_called_held() -> None:
    barely = recover_interior(ioi=_PPQ, gate=_PPQ + _PPQ // 16, model=_valid(0),
                              ppq=_PPQ)
    assert barely.duration == Fraction(1, 4) and barely.doubt == 0


def check_nearest_notated_admits_no_double_dots() -> None:
    double_dotted = Fraction(7, 16)              # a double-dotted 1/4
    assert double_dotted not in NOTATED_SET
    assert nearest_notated(double_dotted) in NOTATED_SET
