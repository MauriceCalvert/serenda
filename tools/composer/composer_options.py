"""Candidate consorts and saved binding recovery for the Composer brief."""

from collections.abc import Callable

from brief.brief_scoring_compatibility import IncompatibleScoring
from common.domain_brief import ResolvedBrief
from mix.consort_layouts import CONSORTS_DIR, IncompatibleConsortLayout, consort_document

ResolveBrief = Callable[[dict], ResolvedBrief]


def consort_options(brief: dict, voice_count: int, *, resolve: ResolveBrief) -> dict[str, list[str]]:
    options: dict[str, list[str]] = {}
    for path in sorted(CONSORTS_DIR.glob("*.yaml")):
        name = path.stem
        data = consort_document(name)
        layouts = data.get("layouts", {"": data})
        for layout, variant in layouts.items():
            if len(variant["voices"]) != voice_count:
                continue
            candidate = {**brief, "consort": name, "consort_layout": layout or None, "voice_count": voice_count}
            try:  # lawcheck: L001 the production resolver is the authority for genre and formation compatibility
                resolve(candidate)
            except (AssertionError, ValueError):
                continue
            options.setdefault(name, []).append(layout)
    return options


def _compatible_layout(brief: dict, *, resolve: ResolveBrief) -> tuple[dict, ResolvedBrief] | None:
    """Admit another layout when the selected consort's implicit default is incompatible."""
    if "consort_layout" in brief:
        return None
    layouts = consort_document(brief["consort"]).get("layouts", {})
    for layout in layouts:
        candidate = {**brief, "consort_layout": layout}
        try:  # lawcheck: L001 a layout is eligible only when the production brief resolves
            return candidate, resolve(candidate)
        except (AssertionError, ValueError):
            continue
    return None


def resolve_binding(brief: dict, *, resolve: ResolveBrief) -> tuple[dict, ResolvedBrief]:
    """Resolve the same implicit layout for preview and launch. Explicit pins stay strict."""
    try:  # lawcheck: L001 try other layouts only for a scoring refusal on an implicit layout
        return brief, resolve(brief)
    except (IncompatibleScoring, IncompatibleConsortLayout):
        if brief.get("consort") and (match := _compatible_layout(brief, resolve=resolve)):
            return match
        raise


def preview_binding(brief: dict, *, resolve: ResolveBrief) -> tuple[dict, ResolvedBrief, str]:
    """Resolve an explicit or implicit layout during preview."""
    consort = brief.get("consort")
    if consort and consort not in {path.stem for path in CONSORTS_DIR.glob("*.yaml")}:
        default = {key: value for key, value in brief.items() if key not in {"consort", "consort_layout", "voice_count"}}
        return default, resolve(default), f"Consort {consort} is no longer available. Restored the genre's default binding."
    try:  # lawcheck: L001 recover saved selections invalidated by the current scoring requirements
        chosen, resolved = resolve_binding(brief, resolve=resolve)
        warning = "" if chosen is brief else f"Selected a compatible layout: {chosen['consort_layout'].replace('_', ' ')}."
        return chosen, resolved, warning
    except (IncompatibleScoring, IncompatibleConsortLayout) as error:
        assert "consort" in brief, str(error)
        default = {key: value for key, value in brief.items() if key not in {"consort", "consort_layout", "voice_count"}}
        return default, resolve(default), f"{error} Restored the genre's default binding."
