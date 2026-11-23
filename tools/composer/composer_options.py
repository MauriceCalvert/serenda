"""Candidate consorts and saved binding recovery for the Composer brief."""

from collections.abc import Callable

from brief.brief_scoring_compatibility import IncompatibleScoring
from common.domain_brief import ResolvedBrief
from mix.consort_layouts import CONSORTS_DIR, consort_document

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


def preview_binding(brief: dict, *, resolve: ResolveBrief) -> tuple[dict, ResolvedBrief, str]:
    """Inspect an existing choice and recover an incompatible binding during preview."""
    binding_warning = ""
    try:  # lawcheck: L001 recover saved selections invalidated by the current scoring requirements
        resolved = resolve(brief)
    except IncompatibleScoring as error:
        assert "consort" in brief, str(error)
        binding_warning = f"{error} Restored the genre's default binding."
        brief = {key: value for key, value in brief.items() if key not in {"consort", "consort_layout"}}
        resolved = resolve(brief)
    return brief, resolved, binding_warning
