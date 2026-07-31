"""Compose one piece inside a shadow tree; emit result.json.

Invoked by lab_core.run_compose as a subprocess:
    python tools/lab/shadow_runner.py <args.json>
with cwd at the shadow root. Imports resolve against the SHADOW src/,
so the patched shadow data/ is what the pipeline reads (every loader
derives its data path from its own file location).
"""

from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path

# LOAD-BEARING, and the one sanctioned exception to "a tools/ script carries no sys.path
# bootstrap" (#0216). Every other bootstrap merely re-added a path the editable install
# already provides; this one puts a DIFFERENT tree in front of it.
#
# lab_core.run_compose invokes this file as `python <shadow>/tools/lab/shadow_runner.py`
# with cwd at the shadow root, so sys.path[0] is the shadow's tools/lab -- nothing puts
# <shadow>/src on the path, and the install's .pth names the REAL checkout. Without this
# line `from driver import compose` imports the REAL engine; every loader then derives its
# data path from that file's location, so the shadow's PATCHED data/ is never read and the
# lab composes identically whatever the knobs say, silently.
#
# Deleted as a "dead bootstrap" by the packaging refactor (8de42a03) and restored
# 2026-07-31. `tests/shadow_engine_test.py` is what keeps it restored.
_SHADOW_ROOT: Path = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_SHADOW_ROOT / "src"))

from driver import compose  # noqa: E402


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s",
    )
    assert len(sys.argv) == 2, "usage: shadow_runner.py <args.json>"
    # WHICH engine ran, recorded in the run's own log (D003: the trace must debug without
    # the source). When the bootstrap above went missing this line is what would have shown
    # a real-checkout path under a shadow run, instead of every knob quietly composing the
    # same piece.
    import driver
    logging.getLogger("shadow_runner").info("engine: %s", driver.__file__)
    args: dict = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    t0: float = time.perf_counter()
    result = compose(
        brief_dict=args["brief"],
        output_dir=Path(args["out_dir"]),
        tempo_bpm=int(args["tempo_bpm"]),
        total_bars=args["total_bars"],
        trace=True,
        # The lab's intensity slider re-humanises this run from the persisted
        # sidecar (lab_core.rehumanise_wav), so keep it -- unlike the default
        # compose/publish output, which omits it (operator 2026-07-09).
        write_sidecar=True,
    )
    payload: dict = {
        "compose_s": round(time.perf_counter() - t0, 2),
        "total_bars": result.plan.total_bars,
        "note_count": len(result.notes),
        "scores": result.scores.as_dict(),
        "faults": [
            {
                "kind": f.kind,
                "onset": float(f.onset),
                "voices": list(f.voices),
                "detail": f.detail,
            }
            for f in result.faults
        ],
        "note_path": str(result.note_path),
        # The lab auditions the PERFORMANCE render (X.human.mid); the score
        # render (X.mid) is the mechanical playback of the page.
        "mid_path": str(result.human_mid_path or result.mid_path),
        "score_mid_path": str(result.mid_path),
        "trace_path": str(result.trace_path),
    }
    Path(args["result_path"]).write_text(json.dumps(payload), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
