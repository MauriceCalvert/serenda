"""Structured progress in an audition subprocess's log stream."""
import re
from typing import Literal

RenderStage = Literal["preparing", "certifying", "rendering", "finalising"]

_PREFIX: str = "[render-progress] "
_EVENT: re.Pattern[str] = re.compile(r"preparing|certifying|rendering(?: (100|[0-9]{1,2}))?|finalising")


def render_progress_line(*, stage: RenderStage, percent: int | None = None) -> str:
    """Format a progress update for the CLI to write to its log stream."""
    suffix = "" if percent is None else f" {percent}"
    return f"{_PREFIX}{stage}{suffix}"


def split_render_progress(log: str) -> tuple[str, dict[str, str | int] | None]:
    """Separate the latest complete progress update from the human-readable log."""
    messages: list[str] = []
    latest: dict[str, str | int] | None = None
    for line in log.splitlines(keepends=True):
        if not line.startswith(_PREFIX):
            messages.append(line)
            continue
        event = line.removeprefix(_PREFIX).rstrip("\r\n")
        match = _EVENT.fullmatch(event) if line.endswith("\n") else None
        if match is None:
            continue
        latest = {"stage": event.split()[0]}
        if match[1] is not None:
            latest["percent"] = int(match[1])
    return "".join(messages), latest
