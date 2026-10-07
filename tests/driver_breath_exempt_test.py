"""The breath pass's exempt spans (`driver._breath_exempt_spans`, plan_fidelity_spec.md S35): every retrieved cadence
gesture and every span the checker holds to the cadence standard. Must-reject first (E007): a span that is no cadence
is never exempt, so the breath still lands in the body."""
from fractions import Fraction
from types import SimpleNamespace

from common.constants import PIECE_CADENCE_SPAN_PREFIX
from driver import _breath_exempt_spans

_BL: Fraction = Fraction(1)


def _plan(*cadences: tuple[int, int, object]) -> SimpleNamespace:
    return SimpleNamespace(cadences=[SimpleNamespace(bar=b, bars=n, retrieved=r) for b, n, r in cadences])


def _span(name: str, start: int, end: int) -> SimpleNamespace:
    return SimpleNamespace(name=name, start=Fraction(start), end=Fraction(end))


def check_a_body_span_is_never_exempt() -> None:
    spans = [_span("episode_3", 10, 14), _span("entry_4", 14, 15)]
    assert _breath_exempt_spans(plan=_plan(), spans=spans, bl=_BL) == ()


def check_a_template_cadence_window_is_exempt() -> None:
    spans = [_span("episode_3", 10, 15), _span(f"{PIECE_CADENCE_SPAN_PREFIX}_16", 15, 16)]
    assert _breath_exempt_spans(plan=_plan((16, 1, None)), spans=spans, bl=_BL) == ((Fraction(15), Fraction(16)),), (
        "trio_sonata C 10 bar 16: a template-stamped cadence, its window held to the cadence standard")


def check_a_retrieved_gesture_is_exempt_with_or_without_its_window() -> None:
    assert _breath_exempt_spans(plan=_plan((35, 2, "BWV 1001")), spans=[], bl=_BL) == ((Fraction(33), Fraction(35)),)
