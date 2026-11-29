"""Promote a certified DCP search manifest into the committed subject library.

The sweep (tools/dcp/dcp_subject_search.py) certifies its survivors and writes a
manifest plus the per-subject demonstration files. Promotion copies that manifest
VERBATIM into the committed, versioned store `data/counterpoint/subjects/<frame>/`,
beside a `provenance.json` and the per-subject demos (.mid/.note/.pdf/.yaml),
so the composer (`DcpSubjectSource`) draws from a tracked artifact
present in every checkout -- not the gitignored scratch -- and the rendered demos
travel with it. No curation: the search already ranks and caps its survivors, and
the committed copy is that search's own record. The provenance names the composer that
built the rows (the manifest's `subject_source` stamp, `product: unrecorded` on a manifest
that predates it). A `_readme.csv` index of every library row (subject_dcp_readme) is written beside them
so the library is browsable at a glance.
"""
import json
import shutil
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import (
    PINNED_MANIFEST,
    PRIZES_MANIFEST,
    frame_dirname,
    frame_invertible,
)
from subject_generator.subject_dcp_provenance import read_subject_source
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_sweep_records import LIBRARY_EXPORT

PROVENANCE_NAME: str = "provenance.json"
# Per-subject demonstration files the sweep renders beside the manifests; mirrored
# into the committed store so the rendered demos travel with the subjects. `.yaml`
# is a demo's own row-file -- BOTH manifests (also .yaml) are excluded by name.
DEMO_SUFFIXES: tuple[str, ...] = (".mid", ".note", ".pdf", ".yaml")
_SWEEP_COUNT_KEYS: tuple[str, ...] = (
    "pairs_collected", "invertible_all_three", "with_stretto",
    "prize_count", "listed_in_manifest",
)


def frame_dir_of(frame: dict) -> str:
    """The committed folder a manifest with header *frame* promotes into. voice_count keys it
    (frame_dirname always suffixes `_Nv`): a 3-voice sinfonia manifest (design S8) promotes into
    `_3v`, a 2-voice invention into `_2v`, so they never overwrite each other; a header without
    voice_count defaults to 2. A line frame promotes into its own `_line` folder
    (sg_engaging_subjects_solution.md 4.6)."""
    return frame_dirname(
        metre=tuple(frame["metre"]), bars=int(frame["bars"]),
        harmonic_rhythm=str(frame["harmonic_rhythm"]),
        voice_count=int(frame.get("voice_count", 2)), invertible=frame_invertible(frame))


def promote_manifest(*, src: Path, dest_root: Path, git_rev: str) -> str:
    """Copy the certified manifest *src* verbatim into the committed library
    under *dest_root*/<frame>/; write a provenance stamp and return the frame
    directory name."""
    text: str = src.read_text(encoding="utf-8")
    manifest: dict = yaml.load(text, Loader=yaml.CSafeLoader)
    frame: dict = manifest.get("frame", {})
    assert all(k in frame for k in ("metre", "bars", "harmonic_rhythm")), (
        f"{src} has no usable frame header (metre/bars/harmonic_rhythm) -- "
        f"re-run the sweep with the current writer"
    )
    subjects: list = manifest.get("subjects", [])
    assert subjects, f"{src} lists no subjects to promote"
    _refuse_unfinalized(src=src, manifest=manifest)
    # The stamp is validated BEFORE anything is written: a refused manifest (a malformed stamp, or a sweep of the
    # retired joint product) must leave the committed frame exactly as it was.
    subject_source: dict[str, str | int] = read_subject_source(manifest)
    frame_dir: str = frame_dir_of(frame)
    dest: Path = dest_root / frame_dir
    _refuse_a_pinned_stem(manifest=manifest, dest=dest, src=src)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / PRIZES_MANIFEST).write_text(text, encoding="utf-8")  # verbatim curated record
    provenance: dict = {
        "source": str(src), "git_rev": git_rev, "frame": frame,
        "subject_source": subject_source,
        "subjects": len(subjects),
        "minor": sum(1 for r in subjects if r["home_mode"] == "minor"),
        "sweep_counts": {k: manifest.get(k) for k in _SWEEP_COUNT_KEYS},
    }
    (dest / PROVENANCE_NAME).write_text(
        json.dumps(provenance, indent=2), encoding="utf-8")
    _copy_demos(src_dir=src.parent, dest=dest)
    write_frame_readme(frame_dir=dest)  # the browsable library index, kept in step
    return frame_dir


def _refuse_unfinalized(*, src: Path, manifest: dict) -> None:
    """Refuse a manifest whose prize span is not finalized: a prize row with an empty stem
    is an un- or partly-finalized sweep, and a prize stem whose `.mid` is absent beside the
    manifest is a manifest divorced from its demos (the empty-stem, demo-less
    3-4_2bar_bar_3v state). Promotion mirrors the demos VERBATIM and must not fabricate
    them, so both are hard refusals that name the finalizer as the fix. An unnamed subjects row
    is refused the same way: every committed row is named (operator ruling 2026-09-15)."""
    prizes: list = manifest.get("prizes") or []
    unstamped: list = [p for p in prizes if not p.get("stem")]
    assert not unstamped, (
        f"{src} has {len(unstamped)} of {len(prizes)} prize row(s) with an empty stem -- an "
        f"un-finalized or partly-finalized sweep. Render the prize demos and stamp their "
        f"stems first (tools/dcp/dcp_finalize_manifest.py <sweep-dir>), then promote."
    )
    missing: list = [
        p["stem"] for p in prizes if not (src.parent / f"{p['stem']}.mid").is_file()
    ]
    assert not missing, (
        f"{src} names {len(missing)} prize demo(s) with no `.mid` beside it (e.g. "
        f"{missing[0]}.mid) -- the manifest is divorced from its demos. Re-render them "
        f"(tools/dcp/dcp_finalize_manifest.py <sweep-dir>) before promoting; promotion mirrors "
        f"the demos verbatim and will not fabricate them."
    )
    unnamed: list = [r for r in (manifest.get("subjects") or []) if not r.get("stem")]
    assert not unnamed, (
        f"{src} has {len(unnamed)} subjects row(s) with no stem -- every library row is named "
        f"(operator ruling 2026-09-15) so a piece can say which subject it played and --subject "
        f"can pin it. Name them (tools/dcp/dcp_finalize_manifest.py <sweep-dir>), then promote."
    )


def _refuse_a_pinned_stem(*, manifest: dict, dest: Path, src: Path) -> None:
    """Refuse, before anything is written, a manifest that names a row with a stem the frame's PIN-ONLY store
    already keeps (`PINNED_MANIFEST`, subject_source_dcp_pinned): a published or approved piece pins that stem,
    and a second row of the same name would make its pin ambiguous. The store is read raw here (the sweep side
    does not import the compose-side loader); its entries' `row: stem` are all a collision needs."""
    kept: set[str] = _kept_stems(dest)
    reused: list[str] = sorted(stem for stem in _stems(manifest) if stem in kept)
    assert not reused, (
        f"{src} names {reused}, which {dest / PINNED_MANIFEST} keeps for a piece that pins it: a pin must name "
        f"one row. Give the swept row(s) another stem in {src} (a stem is a name, not a key) and promote again.")


def _stems(manifest: dict) -> set[str]:
    """Every row stem a manifest names, case-folded (a pin names its row ignoring case)."""
    rows: list[dict] = (manifest.get("subjects") or []) + (manifest.get("prizes") or [])
    return {str(row["stem"]).casefold() for row in rows if row.get("stem")}


def _kept_stems(dest: Path) -> set[str]:
    """The stems the committed frame at *dest* keeps in its pin-only store, case-folded; none without one."""
    store_path: Path = dest / PINNED_MANIFEST
    if not store_path.is_file():
        return set()
    store: dict = yaml.load(store_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or {}
    return {str(entry["row"]["stem"]).casefold() for entry in store.get("pinned") or []}


def dropped_pins(*, manifest: dict, dest: Path, pins: set[str]) -> list[str]:
    """The pinned stems (*pins*, case-folded) the committed frame at *dest* lists today that would no longer
    resolve once *manifest* replaces it -- in neither the new manifest nor the frame's pin-only store. The
    promote CLI refuses a re-sweep that would drop one (a published piece's pin must keep resolving)."""
    current: Path = dest / PRIZES_MANIFEST
    if not current.is_file():
        return []
    today: set[str] = _stems(yaml.load(current.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader) or {})
    return sorted((today & pins) - _stems(manifest) - _kept_stems(dest))


def _is_demo(path: Path) -> bool:
    """A per-subject demonstration file beside the manifest -- never the manifest, the
    provenance stamp or the pin-only store themselves (each would otherwise match a demo
    suffix, and the store must outlive every re-sweep)."""
    if path.name in (PRIZES_MANIFEST, LIBRARY_EXPORT, PROVENANCE_NAME, PINNED_MANIFEST):
        return False
    return any(path.name.endswith(sfx) for sfx in DEMO_SUFFIXES)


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
    for name in (LIBRARY_EXPORT, PRIZES_MANIFEST):
        direct = src_root / name
        if direct.is_file():
            return [direct]
    manifests = {p.parent: p for p in src_root.glob(f"*/{PRIZES_MANIFEST}")}
    manifests.update({p.parent: p for p in src_root.glob(f"*/{LIBRARY_EXPORT}")})
    return [manifests[frame] for frame in sorted(manifests)]
