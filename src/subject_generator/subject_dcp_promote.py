"""Promote a certified DCP search manifest into the committed subject library.

The sweep (tools/dcp_subject_search.py) certifies its survivors and writes a
manifest plus the per-subject demonstration files. Promotion copies that manifest
VERBATIM into the committed, versioned store `data/counterpoint/subjects/<frame>/`,
beside a `provenance.json` and the per-subject demos (.mid/.note/.pdf/.yaml),
so the composer (`DcpSubjectSource`) draws from a tracked artifact
present in every checkout -- not the gitignored scratch -- and the rendered demos
travel with it. No curation: the search already ranks and caps its survivors, and
the committed copy is that search's own record. A `_readme.csv` prize index
(subject_dcp_readme) is written beside them so the library is browsable at a glance.
"""
import json
import shutil
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import MANIFEST_NAME, frame_dirname
from subject_generator.subject_dcp_readme import write_frame_readme

PROVENANCE_NAME: str = "provenance.json"
# Per-subject demonstration files the sweep renders beside the manifest; mirrored
# into the committed store so the rendered demos travel with the subjects. `.yaml`
# is a demo's own row-file -- the manifest (also .yaml) is excluded by name.
_DEMO_SUFFIXES: tuple[str, ...] = (".mid", ".note", ".pdf", ".yaml")
_SWEEP_COUNT_KEYS: tuple[str, ...] = (
    "pairs_collected", "invertible_all_three", "with_stretto",
    "prize_count", "listed_in_manifest",
)


def promote_manifest(*, src: Path, dest_root: Path, git_rev: str) -> str:
    """Copy the certified manifest *src* verbatim into the committed library
    under *dest_root*/<frame>/; write a provenance stamp and return the frame
    directory name."""
    text: str = src.read_text(encoding="utf-8")
    manifest: dict = yaml.safe_load(text)
    frame: dict = manifest.get("frame", {})
    assert all(k in frame for k in ("metre", "bars", "harmonic_rhythm")), (
        f"{src} has no usable frame header (metre/bars/harmonic_rhythm) -- "
        f"re-run the sweep with the current writer"
    )
    subjects: list = manifest.get("subjects", [])
    assert subjects, f"{src} lists no subjects to promote"
    # voice_count keys the frame folder: a 3-voice sinfonia manifest (design S8) promotes
    # into its own `_3v` subfolder rather than overwriting the 2-voice invention frame. A
    # 2-voice manifest carries no voice_count header, so it defaults to 2 (path unchanged).
    frame_dir: str = frame_dirname(
        metre=tuple(frame["metre"]), bars=int(frame["bars"]),
        harmonic_rhythm=str(frame["harmonic_rhythm"]),
        voice_count=int(frame.get("voice_count", 2)),
    )
    dest: Path = dest_root / frame_dir
    dest.mkdir(parents=True, exist_ok=True)
    (dest / MANIFEST_NAME).write_text(text, encoding="utf-8")  # verbatim record
    provenance: dict = {
        "source": str(src), "git_rev": git_rev, "frame": frame,
        "subjects": len(subjects),
        "minor": sum(1 for r in subjects if r["home_mode"] == "minor"),
        "sweep_counts": {k: manifest.get(k) for k in _SWEEP_COUNT_KEYS},
    }
    (dest / PROVENANCE_NAME).write_text(
        json.dumps(provenance, indent=2), encoding="utf-8")
    _copy_demos(src_dir=src.parent, dest=dest)
    write_frame_readme(frame_dir=dest)  # the browsable prize index, kept in step
    return frame_dir


def _is_demo(path: Path) -> bool:
    """A per-subject demonstration file beside the manifest -- never the manifest or
    the provenance stamp themselves (both would otherwise match a demo suffix)."""
    if path.name in (MANIFEST_NAME, PROVENANCE_NAME):
        return False
    return any(path.name.endswith(sfx) for sfx in _DEMO_SUFFIXES)


def _copy_demos(*, src_dir: Path, dest: Path) -> int:
    """Mirror the sweep's per-subject demo files from *src_dir* into *dest*, clearing
    any prior promotion's demos first so a smaller re-promote leaves no orphaned
    higher-index files (the misrepresentation clean_output_dir guards against on the
    sweep side). Returns the count copied."""
    for old in dest.iterdir():
        if old.is_file() and _is_demo(old):
            old.unlink()
    copied: int = 0
    for f in sorted(src_dir.iterdir()):
        if f.is_file() and _is_demo(f):
            shutil.copy2(f, dest / f.name)
            copied += 1
    return copied


def discover_manifests(src_root: Path) -> list[Path]:
    """Every promotable manifest under *src_root*: a single manifest at the root
    (`src_root/<manifest>`) or a campaign tree (`src_root/<frame>/<manifest>`)."""
    direct: Path = src_root / MANIFEST_NAME
    if direct.is_file():
        return [direct]
    return sorted(src_root.glob(f"*/{MANIFEST_NAME}"))
