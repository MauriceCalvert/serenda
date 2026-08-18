"""Promote a certified DCP search manifest into the committed subject library.

The sweep (tools/dcp_subject_search.py) certifies its survivors and writes a
manifest. Promotion copies that manifest VERBATIM into the committed, versioned
store `data/counterpoint/subjects/<frame>/`, beside a `provenance.json`, so the
composer (`DcpSubjectSource`) draws from a tracked artifact present in every
checkout -- not the gitignored scratch. No curation: the search already ranks
and caps its survivors, and the committed copy is that search's own record.
"""
import json
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import frame_dirname

MANIFEST_NAME: str = "dcp_search_results.yaml"
PROVENANCE_NAME: str = "provenance.json"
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
    frame_dir: str = frame_dirname(
        metre=tuple(frame["metre"]), bars=int(frame["bars"]),
        harmonic_rhythm=str(frame["harmonic_rhythm"]),
    )
    dest: Path = dest_root / frame_dir
    dest.mkdir(parents=True, exist_ok=True)
    (dest / MANIFEST_NAME).write_text(text, encoding="utf-8")  # verbatim record
    provenance: dict = {
        "source": str(src), "git_rev": git_rev, "frame": frame,
        "subjects": len(subjects),
        "minor": sum(1 for r in subjects if str(r["home_key"]).endswith("m")),
        "sweep_counts": {k: manifest.get(k) for k in _SWEEP_COUNT_KEYS},
    }
    (dest / PROVENANCE_NAME).write_text(
        json.dumps(provenance, indent=2), encoding="utf-8")
    return frame_dir


def discover_manifests(src_root: Path) -> list[Path]:
    """Every promotable manifest under *src_root*: a single manifest at the root
    (`src_root/<manifest>`) or a campaign tree (`src_root/<frame>/<manifest>`)."""
    direct: Path = src_root / MANIFEST_NAME
    if direct.is_file():
        return [direct]
    return sorted(src_root.glob(f"*/{MANIFEST_NAME}"))
