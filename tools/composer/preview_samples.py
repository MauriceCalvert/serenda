"""Serve Composer assets and the verified instrument samples used by its piano roll."""

import json
from pathlib import Path

from composer_guide import guide_asset
from preview_packs import pack_sample, progress_for

STATIC = Path(__file__).parent


def local_asset(path: str) -> tuple[bytes, str] | None:
    if path in {"/", "/help.html", "/roll.js", "/app.js", "/composer_diagnostics.js", "/composer_trace.js", "/sample_bank.js", "/subject_tab.js"}:
        name = "index.html" if path == "/" else path[1:]
        mime = "text/html" if name.endswith(".html") else "text/javascript"
        return (STATIC / name).read_bytes(), mime + "; charset=utf-8"
    if path.startswith("/preview-progress/"):
        return json.dumps(progress_for(path.removeprefix("/preview-progress/"))).encode(), "application/json"
    if (guide := guide_asset(path)) is not None:
        return guide
    sample = pack_sample(path)
    return (sample, "audio/wav") if sample is not None else None
