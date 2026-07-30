"""The source gate model -- quantise_gate (operator ruling D6, 2026-07-28).

Split from canonical_quantise_test when that module outgrew M008. The subject here is
narrow and load-bearing: whether a source's articulation constant MEANS anything, and
what the corpus column says when it does not. Every check below is a reject in the
sense E007 asks for -- each pins a reading that would mint confidence, or a
fingerprint, the source has not earned.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.quantise_duration import recover_interior
from corpus.tools.canonical.quantise_gate import (IRREGULAR, gate_model, modal_shortfall)
from corpus.tools.canonical.quantise_notated import NOTATED_SET

_PPQ = 480


def check_modal_shortfall_prefers_the_smaller_on_a_tie() -> None:
    assert modal_shortfall((5, 5, 9, 9, 12)) == 5
    assert modal_shortfall(()) == 0


def check_modal_shortfall_tie_is_by_magnitude_not_sign() -> None:
    """REJECT: taking the most negative value would pick the overlapping reading
    over the conservative one, contradicting the tie rule's own rationale."""
    assert modal_shortfall((-9, -9, 4, 4)) == 4


def check_a_negative_modal_shortfall_makes_the_model_irregular() -> None:
    """27 sources have overlapping gates (BWV777: -60 ticks at ppq 240). Subtracting
    a negative constant would shorten every recovered duration there, so the model is
    irregular: delta 0 for arithmetic, and the sentinel in the column (D6)."""
    model = gate_model(shortfalls=(-60,) * 4, ppq=_PPQ)
    assert model.delta == 0 and not model.valid and model.constant == IRREGULAR
    rec = recover_interior(ioi=_PPQ, gate=_PPQ // 2, model=model, ppq=_PPQ)
    assert rec.duration == Fraction(1, 8)          # the gate, not gate-60
    assert rec.duration in NOTATED_SET and rec.doubt == 1


def check_gate_constant_of_an_overlapping_source_is_the_sentinel() -> None:
    """REJECT of the magnitude reading: 0 means 'no shortfall' and a denominator
    means 'this tool subtracts 1/d'. An overlapping source does NEITHER, so reporting
    its magnitude would mint a fingerprint the source does not have (D6)."""
    overlap = -(4 * _PPQ // 192)
    assert gate_model(shortfalls=(overlap,) * 3, ppq=_PPQ).constant == IRREGULAR


def check_a_mode_shared_by_a_minority_is_irregular() -> None:
    """A mode covering under half the pairs is the commonest value in a SPREAD, not a
    constant -- the same mistake as the tempo map's duration-weighted mean."""
    spread = (4 * _PPQ // 192, 7, 9, 11, 13, 17, 19)
    assert gate_model(shortfalls=spread, ppq=_PPQ).constant == IRREGULAR


def check_a_non_unit_fraction_shortfall_is_irregular() -> None:
    """1/192 and 1/480 fingerprint a writing tool; 5/192 fingerprints nothing."""
    assert gate_model(shortfalls=(5 * 4 * _PPQ // 192,) * 3,
                      ppq=_PPQ).constant == IRREGULAR


def check_no_measurable_pair_reports_not_measured() -> None:
    """NULL is 'nothing measured' and must stay distinct from 0 'no shortfall'."""
    assert gate_model(shortfalls=(), ppq=_PPQ).constant is None


def check_gate_constant_is_the_shortfall_denominator() -> None:
    shortfall = 4 * _PPQ // 192                  # 1/192 of a whole note
    model = gate_model(shortfalls=(shortfall,) * 3, ppq=_PPQ)
    assert model.constant == 192 and model.valid and model.delta == shortfall
    assert gate_model(shortfalls=(0, 0), ppq=_PPQ).constant == 0
