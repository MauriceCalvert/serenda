"""Format committed frame subjects for Composer's Subject tab."""
from common.constants import WEAVE_LINE_COUNT
from common.domain_brief import ResolvedBrief
from composer_subject_library import flat_entries

_LIBRARY_FORMS: frozenset[str] = frozenset({"manual_pedal", "imitative"})


def lists_by_voice_count(point: ResolvedBrief) -> bool:
    """Whether the Subject tab's list depends on this brief: a form that takes a library subject lists the frames of
    its own voice count, because a subject is certified for the lines it was swept with and pinning another is refused."""
    return point.composition_model in _LIBRARY_FORMS


def catalogue_rows(point: ResolvedBrief | None) -> list[dict]:
    rows = flat_entries()
    if point is None or not lists_by_voice_count(point):
        return rows
    lines = f"{min(point.thematic_voices, WEAVE_LINE_COUNT)}v"
    return [row for row in rows if row["frame"].split("_")[-1] == lines]
