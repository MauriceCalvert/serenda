# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""DCP subject source -- draw a certified pair from the committed DCP library.

`DcpSubjectSource` selects a subject/countersubject pair from the committed
counterpoint-solver library
(`data/counterpoint/subjects/<frame>/dcp_search_results.yaml`) by the brief's
frame config (metre, subject length, harmonic rhythm) and mode, picks one by
seed, and realises it to the brief's key. DCP subjects are key/mode-free -- the
contour lives in the committed pitch levels, not the key -- so "realise to key"
is a `home_key` relabel, nothing transposed.

`pair_from_survivor` (the row->pair reconstruction) is lazy-imported inside
`.generate()`: it pulls the DCP bridge (and, until the severing phase, the old
generator), so a module-level edge would reintroduce the composition_model <->
subject_generator import cycle the subject-source seam exists to break. The
frame-directory naming is a LEAF import (no engine), safe at module scope.
"""
import dataclasses
from pathlib import Path

import yaml

from common.constants import _ROOT
from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_dcp_frame import frame_dirname

LIBRARY_ROOT: Path = _ROOT / "data" / "counterpoint" / "subjects"
_MANIFEST_NAME: str = "dcp_search_results.yaml"


class DcpSubjectSource:
    """The production `SubjectSource`: the committed DCP subject library. One
    pair per (frame, mode, seed) -- deterministic, no retry loop (a committed row
    is already certified), so `max_attempts` is inert."""

    def __init__(self, *, library_root: Path = LIBRARY_ROOT) -> None:
        self._root: Path = library_root

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        frame_dir: str = frame_dirname(
            metre=tuple(brief.metre), bars=brief.subject_length_bars,
            harmonic_rhythm=brief.harmonic_rhythm,
        )
        manifest_path: Path = self._root / frame_dir / _MANIFEST_NAME
        assert manifest_path.is_file(), (
            f"no committed DCP subjects for frame {frame_dir!r} (brief "
            f"metre={brief.metre} bars={brief.subject_length_bars} "
            f"harmonic_rhythm={brief.harmonic_rhythm}): expected {manifest_path}. "
            f"Sweep the frame (tools/dcp_subject_search.py) then promote it "
            f"(tools/dcp_promote_subjects.py) -- DCP is the sole subject source."
        )
        manifest: dict = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        want_minor: bool = brief.mode == "minor"
        pool: list[dict] = [
            row for row in manifest.get("subjects", [])
            if str(row["home_key"]).endswith("m") == want_minor
        ]
        assert pool, (
            f"committed frame {frame_dir!r} has no {brief.mode} subject: re-sweep "
            f"the frame with a mode covering {brief.mode} and re-promote it."
        )
        index: int = brief.seed % len(pool)  # lawcheck: L028 deterministic pool index (one row per frame/mode/seed), not a musical quantity
        row: dict = pool[index]
        from subject_generator.subject_dcp_render import pair_from_survivor
        pair, _ = pair_from_survivor(row, manifest["frame"])
        assert tuple(pair.metre) == tuple(brief.metre), (
            f"library row metre {pair.metre} != brief metre {brief.metre} "
            f"for frame {frame_dir!r}"
        )
        return dataclasses.replace(pair, home_key=brief.home_key)
