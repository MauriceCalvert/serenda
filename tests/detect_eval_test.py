"""Fixtures for LAYER 2: the prescription boundary and the scorer (T5a stage 2).

The load-bearing ones are the refusals: the harmony pre-gate must produce NO scores rather
than low ones, and a schema mismatch must refuse rather than mis-score. A number that is
really "I could not see" is the failure S3.1 exists to forbid.
"""
from __future__ import annotations

import pytest

from analysis.device.detect_eval import (
    ARPEGGIO_RECALL_FLOOR,
    Agreement,
    COLLAPSED_AS,
    canonical,
    evaluate,
)
from analysis.device.prescribe import PRESCRIPTION_SCHEMA, UNSCORABLE, from_dict

_GOOD = Agreement(root=1.0, chordtone=1.0)


def _sidecar(spans: list[dict], runner: int = 0, holder: int = 1) -> dict:
    return {"schema": PRESCRIPTION_SCHEMA, "runner_voice": runner,
            "holder_voice": holder, "spans": spans}


class CheckPrescriptionBoundary:
    def check_the_sidecar_flattens_to_per_bar_labels(self) -> None:
        got = from_dict(_sidecar([
            {"start_bar": 5, "figure_bars": ["broken_chord", "broken_chord"],
             "base_subdivision": 16}]))
        assert got.figure_by_bar == {5: "broken_chord", 6: "broken_chord"}
        assert (got.runner_voice, got.holder_voice) == (0, 1)

    def check_an_unknown_schema_REFUSES_rather_than_mis_scoring(self) -> None:
        """A silently mis-read prescription would produce P/R figures for the wrong labels."""
        bad = _sidecar([])
        bad["schema"] = PRESCRIPTION_SCHEMA + 1
        with pytest.raises(AssertionError, match="Refusing to score"):
            from_dict(bad)

    def check_F_subject_is_EXCLUDED_not_counted_as_a_miss(self) -> None:
        """S10.2: the detector has no class for it, so scoring it as a miss would report a
        vocabulary gap as a realizer defect and drag micro-recall to zero."""
        assert "F.subject" in UNSCORABLE
        got = from_dict(_sidecar([
            {"start_bar": 1, "figure_bars": ["F.subject", "broken_chord"],
             "base_subdivision": 16}]))
        assert got.scorable == {2: "broken_chord"}
        assert got.excluded == {1: "F.subject"}

    def check_the_producer_and_consumer_agree_on_the_schema_NUMBER(self) -> None:
        """The two sides of an A009 data boundary agree on a number, never on a type: the
        consumer may not import the engine, so nothing else can keep them in step."""
        from realizer.realize_prescribe import PRESCRIPTION_SCHEMA as engine_schema
        assert engine_schema == PRESCRIPTION_SCHEMA

    def check_the_producer_emits_what_the_consumer_reads(self) -> None:
        """Round-trip the shape itself, so a field rename on one side fails here rather than
        at a gate that then reports a bad surface."""
        from realizer.realize_prescribe import prescription
        emitted = prescription(plan=None, runner_voice=0, holder_voice=1)
        got = from_dict(emitted)
        assert got.figure_by_bar == {} and got.runner_voice == 0


class CheckHarmonyPreGate:
    def check_below_the_floor_it_REFUSES_and_reports_NO_scores(self) -> None:
        """THE S3.1 fixture for LAYER 2. `decorate` re-infers harmony under a global
        guess_key; where it disagrees, a CORRECT arpeggio re-labels and P/R collapses. That
        is an unusable measurement, not a bad surface, and it must not produce a number."""
        got = evaluate(prescribed={1: "F.arpeggio"}, detected={1: "F.scale"},
                       agreement=Agreement(root=0.5, chordtone=0.4))
        assert not got.checked, "below the floor the gate must refuse"
        assert got.scores == (), "a refusal must carry NO scores to be misread as low ones"
        assert not got.holds

    def check_the_refusal_says_which_floor_and_by_how_much(self) -> None:
        why = Agreement(root=0.5, chordtone=0.4).why
        assert "50%" in why and "90%" in why, why

    def check_at_the_floor_exactly_it_proceeds(self) -> None:
        got = evaluate(prescribed={1: "F.arpeggio"}, detected={1: "F.arpeggio"},
                       agreement=Agreement(root=0.90, chordtone=0.85))
        assert got.checked and got.holds


class CheckScoring:
    def check_a_structural_miss_fails_because_recall_is_1_00(self) -> None:
        """A realizer told to emit D.close that does not is a defect, not a tolerance."""
        got = evaluate(prescribed={1: "D.close"}, detected={}, agreement=_GOOD)
        assert got.checked and not got.holds and "D.close" in got.broken

    def check_false_positive_bars_are_REPORTED(self) -> None:
        """Recall-only would let an over-triggering surface pass -- a drone gather
        re-DETECTing D.pedal in unprescribed bars. The FP bars are named (E007)."""
        got = evaluate(prescribed={1: "D.pedal"}, detected={1: "D.pedal", 2: "D.pedal",
                                                            3: "D.pedal"}, agreement=_GOOD)
        assert got.false_positive_bars["D.pedal"] == (2, 3)
        assert not got.holds, "precision 0.33 is below the 0.85 structural floor"

    def check_narrow_oscillations_collapse_and_are_NOT_gated(self) -> None:
        """Confusable at the model's granularity, so collapsed via BIND and reported."""
        assert canonical("V.turn") == canonical("F.trill") == COLLAPSED_AS
        got = evaluate(prescribed={1: "V.turn"}, detected={1: "F.trill"}, agreement=_GOOD)
        assert got.holds, "a turn detected as a trill must not fail the gate"

    def check_D_trade_is_reported_not_gated(self) -> None:
        got = evaluate(prescribed={1: "D.trade"}, detected={}, agreement=_GOOD)
        assert got.holds, "D.trade is ill-posed on coarse DETECT: reported, never gated"

    def check_arpeggio_uses_its_own_floor_not_the_structural_one(self) -> None:
        """0.85/0.80, above the 0.58 corpus ceiling but below a structural device's 1.00."""
        prescribed = {b: "F.arpeggio" for b in range(1, 11)}
        detected = {b: "F.arpeggio" for b in range(1, 10)}      # 9/10 recall
        got = evaluate(prescribed=prescribed, detected=detected, agreement=_GOOD)
        assert got.holds, f"0.9 clears the {ARPEGGIO_RECALL_FLOOR} floor"

    def check_a_perfect_loop_scores_1_00_ON_EVERYTHING(self) -> None:
        """The fixture that stops this being read as a quality score. Sixteen identical bars
        recover every label perfectly. Boredom is piece_boredom's instrument, never this."""
        bars = {b: "F.arpeggio" for b in range(1, 17)}
        got = evaluate(prescribed=bars, detected=bars, agreement=_GOOD)
        assert got.holds and all(s.recall == 1.0 and s.precision == 1.0 for s in got.scores)
