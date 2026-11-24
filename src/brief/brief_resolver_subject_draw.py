"""Resolve a brief's subject library and automatic prize scope."""

from common.constants import INTRICACY_GRAIL, SUBJECT_LIBRARIES, SUBJECT_LIBRARY_DEFAULT
from typing import TypedDict


class SubjectDraw(TypedDict):
    subject_library: str
    subject_prizes_only: bool


def resolve_subject_draw(brief: dict, *, intricacy: str, imitative: bool) -> SubjectDraw:
    library: str = str(brief.get("subject_library") or SUBJECT_LIBRARY_DEFAULT)
    assert library in SUBJECT_LIBRARIES, (
        f"subject_library {library!r} is not one of {list(SUBJECT_LIBRARIES)}")
    automatic = not brief.get("subject_stem") and library == SUBJECT_LIBRARY_DEFAULT
    prizes_only: object = brief.get("subject_prizes_only", imitative and automatic and intricacy == INTRICACY_GRAIL)
    assert type(prizes_only) is bool, "subject_prizes_only must be a boolean (true/false)."
    assert not prizes_only or (not brief.get("subject_stem") and library == SUBJECT_LIBRARY_DEFAULT), (
        "subject_prizes_only requires an automatic draw from the committed library.")
    return {"subject_library": library, "subject_prizes_only": prizes_only}
