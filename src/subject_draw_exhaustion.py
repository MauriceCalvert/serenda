"""A finite eligible subject pool can end before the planner's draw budget."""

from typing import NoReturn

from common.domain_brief import ResolvedBrief


class SubjectPoolExhausted(AssertionError):
    """No new eligible subject remains in the current library frame."""


def exhausted(*, brief: ResolvedBrief, frame_dir: str) -> NoReturn:
    raise SubjectPoolExhausted(
        f"committed frame {frame_dir!r} has no additional eligible {brief.mode} subjects for consort "
        f"{brief.consort!r} in {brief.home_key}. Choose another brief or import a subject.")
