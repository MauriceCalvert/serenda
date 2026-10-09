"""The activity log's VIEW (workflow/tools/completed.py) prints on any console: the log carries non-ASCII (an engraved
flat, set symbols), and a cp1252 stdout -- a Windows tool shell -- refused it (workflow/todo.md). REJECT half: the same
text through the cp1252 stream unreconfigured still fails, so the test proves the reconfigure, not a lucky log."""
from __future__ import annotations

import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType

import pytest

_TOOL: Path = Path(__file__).resolve().parent.parent / "workflow" / "tools" / "completed.py"
_FLAT: str = "\u266d"


def _tool() -> ModuleType:
    spec = importlib.util.spec_from_file_location("completed_view", _TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_the_view_prints_non_ascii_on_a_cp1252_console(monkeypatch: pytest.MonkeyPatch) -> None:
    tool = _tool()
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="cp1252"))
    monkeypatch.setattr(tool, "render", lambda: f"# Completed\n\nB{_FLAT} major\n")
    tool.main()
    sys.stdout.flush()
    assert f"B{_FLAT} major" in raw.getvalue().decode("utf-8")


def check_a_cp1252_stream_refuses_the_flat_unreconfigured() -> None:
    with pytest.raises(UnicodeEncodeError):
        io.TextIOWrapper(io.BytesIO(), encoding="cp1252").write(_FLAT)
