"""Resolve a complete Composer candidate with the same musical contracts as composition."""
from brief.brief_resolver import resolve
from common.constants import CADENCE_TEMPLATES_PATH, KEY_PC
from common.domain_brief import ResolvedBrief
from composition_model import get_model
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from output.key_notation import key_to_fifths
from planner.cadence_final_draw import appended_close_bars


def notation_keys(mode: str) -> list[str]:
    keys = []
    for root in sorted(KEY_PC):
        try:  # lawcheck: L001 notation owns which spellings have key signatures
            key_to_fifths(root + ("m" if mode == "minor" else ""))
        except AssertionError:
            continue
        keys.append(root)
    return keys


def resolve_compatible(brief: dict) -> ResolvedBrief:
    point = resolve(GENRES_DIR, AFFECTS_DIR, brief)
    key_to_fifths(point.home_key)
    model = get_model(point.composition_model)
    model.check_brief_compatibility(brief=point)
    scoring, *_ = _resolve_scoring(brief=point, humanise_profile=None)
    request = model.final_cadence_request(brief=point, scoring=scoring)
    if request is not None and (request.running_subdivision is None or request.force_template):
        appended_close_bars(request=request, templates_path=CADENCE_TEMPLATES_PATH)
    return point
