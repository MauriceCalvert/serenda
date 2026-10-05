"""Commit an imported subject's rows into the IMPORTED library tree (operator ruling 2026-09-19).

The imported tree (`data/counterpoint/imported/`) has the committed library's layout exactly --
one folder per frame, one `subject_prizes.yaml` in it -- and differs only in being PIN-ONLY: no
blind seed draw reads it (`subject_source_dcp` resolves it from the brief's named library), and a
re-sweep of a committed frame cannot delete it.

It ACCUMULATES. A sweep owns its frame folder and clears it; an import must not, or the operator's
second subject would erase his first. So this merges: the existing rows are rebuilt from the
manifest (`subject_dcp_render.result_from_survivor` -- a row is a lossless render source), every
row of THIS import name is dropped so a re-import replaces itself rather than doubling, and the
union is rewritten. Each row keeps the stem it was written with, because `--subject` pins by stem
and a stem must not move when a later import is added beside it.
"""
import logging
import hashlib
import json
import re
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_output import write_top_n
from subject_generator.subject_dcp_provenance import PRODUCT_IMPORTED
from subject_generator.subject_dcp_render import result_from_survivor
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_promote import PROVENANCE_NAME

_logger: logging.Logger = logging.getLogger("dcp_subject_import")

# Every imported row's stem is `import_<name>_<NN>`: the prefix marks the tree, the operator's own
# name makes the row recognisable in a .trace, and the rank orders his countersubject shortlist.
IMPORT_STEM_PREFIX: str = "import"


def import_stem(*, name: str, rank: int) -> str:
    """The stem of the *rank*-th row of the import called *name*."""
    return f"{IMPORT_STEM_PREFIX}_{name}_{rank:02d}"


def _own_stem(name: str) -> re.Pattern[str]:
    """Exactly the stems one import writes. A PREFIX match also took every other import whose name
    extends this one: re-importing `scarborough` deleted `scarborough_p1`'s rows."""
    return re.compile(rf"{IMPORT_STEM_PREFIX}_{re.escape(name)}_\d{{2,}}")


def existing_rows(*, frame_dir: Path, name: str) -> tuple[list[DcpSubjectResult], list[str]]:
    """The frame's already-committed imports, minus every row of *name*, rebuilt as (results,
    their own stems). Empty when the frame folder holds no manifest yet."""
    path: Path = frame_dir / PRIZES_MANIFEST
    if not path.is_file():
        return [], []
    manifest: dict = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    rows: list[dict] = list(manifest.get("subjects") or [])
    own: re.Pattern[str] = _own_stem(name)
    keep: list[dict] = [r for r in rows if not own.fullmatch(str(r.get("stem", "")))]
    _logger.info("%s: %d existing row(s), %d kept beside this import",
                 path, len(rows), len(keep))
    return ([result_from_survivor(row=row, frame=manifest["frame"]) for row in keep],
            [str(row["stem"]) for row in keep])


def _sha256(path: Path) -> str:
    """The source file's content hash. A NAME cannot say which file made a row -- the swept
    frames carry a `provenance.json` and the imported ones carried nothing at all, so an import
    was unreproducible the moment its source moved: the four `scarborough` frames are exactly
    that, a 4/4 import whose source no longer exists anywhere in the tree."""
    assert path.is_file(), (
        f"the import source {path} does not exist, so its provenance cannot be recorded; "
        f"pass --midi a readable file")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _repo_relative(path: Path) -> str:
    """The source path as the repository records it, so the stamp is machine-independent."""
    resolved: Path = path.resolve()
    root: Path = Path(__file__).resolve().parents[2]
    assert resolved.is_relative_to(root), (
        f"the import source {resolved} is outside the repository at {root}; copy it under "
        f"data/counterpoint/imported/_sources/ first so the row it writes stays reproducible")
    return resolved.relative_to(root).as_posix()


def write_import(
    *, frame_dir: Path, name: str, results: list[DcpSubjectResult], frame: dict,
    pairs_collected: int, demos: int, tempo: int, source: str, source_path: Path,
) -> list[str]:
    """Merge this import's *results* into *frame_dir* and return the stems it wrote. The new rows
    lead (they are what the operator just asked for); the kept rows follow with their own stems."""
    kept, kept_stems = existing_rows(frame_dir=frame_dir, name=name)
    stems: list[str] = [import_stem(name=name, rank=i) for i in range(len(results))]
    frame_dir.mkdir(parents=True, exist_ok=True)
    write_top_n(ranked=results, n=demos, out=frame_dir, tempo=tempo, stems=stems,
                prizes_always=False)
    write_dcp_manifest(
        results=results + kept, stems=stems + kept_stems, completed_units=[],
        pairs_collected=pairs_collected, path=frame_dir / PRIZES_MANIFEST,
        subject_source={"product": PRODUCT_IMPORTED, "source": source},
        list_limit=0, frame=frame, include_prizes=False)
    (frame_dir / PROVENANCE_NAME).write_text(
        json.dumps({"source": _repo_relative(source_path),
                    "source_sha256": _sha256(source_path),
                    "frame": frame,
                    "subject_source": {"product": PRODUCT_IMPORTED, "source": source},
                    "rows": len(results) + len(kept)}, indent=2) + chr(10),
        encoding="utf-8")
    return stems
