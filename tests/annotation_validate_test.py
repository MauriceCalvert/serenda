"""The annotation validator's REJECT fixtures (annotation.md S9).

Per project law a validator ships with fixtures it must reject. A faithful
annotation passes; a mislabelled one -- a `Mod` with no supporting harmony, a
`PAC` on a bar the plan closes with a half cadence, a span on a voice the piece
does not have -- is refused. A checker that has never failed proves nothing.
"""

import dataclasses

import pytest

from annotation.model import Annotation, Mark, Span, LAYER_TONAL
# Alias: pytest would otherwise collect the imported `check_annotation`
# (matches python_functions = check_*) as a bogus test.
from annotation.validate import assert_annotation_valid
from annotation.validate import check_annotation as _check
from tests.annotation_build_test import (
    _APPROACH_BAR_TWO,
    _annotation,
    _brief,
    _graded_plan,
    _plan,
)


def _replace_mark(ann: Annotation, predicate, **changes) -> Annotation:
    marks = tuple(
        dataclasses.replace(m, **changes) if predicate(m) else m for m in ann.marks
    )
    return dataclasses.replace(ann, marks=marks)


class CheckValidatorAccepts:
    def check_faithful_annotation_has_no_violations(self) -> None:
        ann = _annotation()
        assert _check(annotation=ann, plan=_plan(), brief=_brief()) == []
        assert_annotation_valid(annotation=ann, plan=_plan(), brief=_brief())

    def check_a_graded_seam_pivot_is_accepted(self) -> None:
        """The control for the seam-label rejects below: the builder's own graded mark on the
        approach grid passes, so a reject there is the label's fault, not the fixture's."""
        plan = _graded_plan(bar_two=_APPROACH_BAR_TWO)
        ann = _annotation(plan=plan)
        assert "Mod G (approach V/II->V/V)" in [m.text for m in ann.marks]
        assert _check(annotation=ann, plan=plan, brief=_brief()) == []


class CheckValidatorRejects:
    def check_rejects_modulation_with_no_supporting_harmony(self) -> None:
        # Bend the bar-3 modulation to a key the grid never sounds there.
        ann = _replace_mark(
            _annotation(),
            lambda m: m.layer == LAYER_TONAL and m.text == "Mod G",
            text="Mod F#m",
        )
        violations = _check(annotation=ann, plan=_plan(), brief=_brief())
        assert any("F#m" in v for v in violations), (
            "a Mod with no cadence and no grid support must be rejected"
        )

    def check_rejects_interior_cadence_numeral_with_no_seam_pivot(self) -> None:
        # Label the modulation with an interior cadence the grid never realises: the fixture grid
        # has no seam pivot there, so the `(V/V)` must be refused (interior_cadence_confirmation.md).
        ann = _replace_mark(
            _annotation(),
            lambda m: m.layer == LAYER_TONAL and m.text == "Mod G",
            text="Mod G (V/V)",
        )
        violations = _check(annotation=ann, plan=_plan(), brief=_brief())
        assert any("interior cadence" in v and "V/V" in v for v in violations), (
            "a Mod carrying an interior-cadence numeral no seam pivot realises must be rejected"
        )

    @pytest.mark.parametrize("label", [
        "light V/V",            # the grade is wrong: the grid realises an approach
        "approach V/V",         # the numerals are wrong: the approach's V/II is dropped
        "V/II->V/V",            # the grade word is missing
    ])
    def check_rejects_a_seam_label_the_graded_pivot_does_not_realise(self, label: str) -> None:
        """The grid stamps an APPROACH into G (fingerprints W3); a `Mod G` pivot that names another
        grade, another chain or no grade at all must be refused -- grade word and numerals are
        both checked against `tonal.seam_pivots`."""
        plan = _graded_plan(bar_two=_APPROACH_BAR_TWO)
        ann = _replace_mark(
            _annotation(plan=plan),
            lambda m: m.layer == LAYER_TONAL and m.text.startswith("Mod G"),
            text=f"Mod G ({label})",
        )
        violations = _check(annotation=ann, plan=plan, brief=_brief())
        assert any("interior cadence" in v and label in v for v in violations), violations

    def check_rejects_pac_where_the_plan_has_a_half_cadence(self) -> None:
        # The plan closes bar 7 with a PAC; relabel the mark HC -> the plan
        # disagrees, so the checker must catch it. (Mislabel PAC -> a bar with
        # no such cadence.)
        ann = _replace_mark(
            _annotation(),
            lambda m: m.text == "PAC (final)",
            text="HC (final)",
        )
        violations = _check(annotation=ann, plan=_plan(), brief=_brief())
        assert any("HC" in v and "7" in v for v in violations), (
            "a cadence label the plan does not realise must be rejected"
        )

    def check_rejects_a_mark_past_the_piece_end(self) -> None:
        ann = _annotation()   # plan total_bars == 8
        bad = dataclasses.replace(
            ann, marks=ann.marks + (Mark(bar=99, layer="rhetorical", text="B"),))
        violations = _check(annotation=bad, plan=_plan(), brief=_brief())
        assert any("past total_bars" in v for v in violations)

    def check_rejects_span_on_a_nonexistent_voice(self) -> None:
        ann = _annotation()
        bad = dataclasses.replace(
            ann, spans=ann.spans + (Span(voice=5, start_bar=1, end_bar=2,
                                         layer="thematic", text="subject"),))
        violations = _check(annotation=bad, plan=_plan(), brief=_brief())
        assert any("voice 5" in v for v in violations)

    def check_rejects_key_area_named_by_no_span(self) -> None:
        ann = _annotation()
        bad_header = dataclasses.replace(
            ann.header, key_areas=ann.header.key_areas + ((4, "Bbm"),))
        bad = dataclasses.replace(ann, header=bad_header)
        violations = _check(annotation=bad, plan=_plan(), brief=_brief())
        assert any("Bbm@4" in v for v in violations)

    def check_assert_raises_on_a_bad_annotation(self) -> None:
        ann = _replace_mark(
            _annotation(),
            lambda m: m.text == "Mod G",
            text="Mod F#m",
        )
        with pytest.raises(AssertionError, match="does not match the music"):
            assert_annotation_valid(annotation=ann, plan=_plan(), brief=_brief())
