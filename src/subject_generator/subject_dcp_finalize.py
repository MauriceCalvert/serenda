"""Finalize a killed-run DCP sweep manifest in place, without re-solving.

A sweep that was killed before its final stage leaves a manifest whose survivors
carry `stem: null` and NO per-subject demo files (the demos, the stems and the
`_readme.csv` are written once at the end -- subject_dcp_run). This module completes
that manifest FROM THE MANIFEST ALONE: it rehydrates each prize row to its
DcpSubjectResult (lossless -- the row carries the realisable lines and the harmonic
skeleton), renders the prize demo family with the canonical `prize_<key>_<seed>_<NN>`
stems via the sweep's own write_top_n, stamps those stems into the manifest's prize
rows, and regenerates the `_readme.csv` index so its `name` column matches the rendered
files.

Only the null prize stems are filled; the criteria header, the capability tallies and
every row body are preserved VERBATIM. The manifest lists only an excerpt (the prizes
plus the top-N ranked subjects) of the full survivor set, so the sweep's write_dcp_manifest
-- which recomputes the tallies over the whole set -- cannot re-emit this file; a textual
stamp of the prize stems is the faithful completion.
"""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_output import write_top_n
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_render import result_from_survivor

# The line emit_survivor writes for an unrendered survivor (subject_dcp_report_survivor):
# a two-space list item whose only field is a null stem. The prize span is the sole list
# BEFORE the `subjects:` key, so these lines within it are exactly the prize rows.
_NULL_STEM_LINE: str = "  - stem: null"
# The top-level key that ends the prize span; a leading newline anchors it to column 0.
_SUBJECTS_MARKER: str = "\nsubjects:"


def _stamp_prize_stems(*, text: str, stems: list[str]) -> str:
    """Return *text* with the prize span's `stem: null` lines replaced, in order, by
    *stems*. The prize span is everything before the top-level `subjects:` key; the
    subjects span (and the header) are left byte-for-byte. FALSIFIABLE: a count mismatch
    between the null stem rows and the rendered stems refuses to stamp."""
    idx: int = text.index(_SUBJECTS_MARKER)
    head, tail = text[:idx], text[idx:]
    lines: list[str] = head.split("\n")
    null_positions: list[int] = [k for k, ln in enumerate(lines) if ln == _NULL_STEM_LINE]
    assert len(null_positions) == len(stems), (
        f"prize span has {len(null_positions)} unstamped stem rows but {len(stems)} "
        f"stems were rendered -- refusing to stamp a mismatched or partly-finalized manifest"
    )
    for k, stem in zip(null_positions, stems):
        lines[k] = f"  - stem: {stem}"
    return "\n".join(lines) + tail


def finalize_manifest(*, manifest_path: Path, tempo: int) -> int:
    """Render the prize demos, stamp their stems into *manifest_path* and rewrite the
    `_readme.csv` beside it. Returns the prize count rendered. Idempotent inputs must be
    a killed-run manifest (every prize stem null); a partly-finalized one is refused by
    the stamp's count check."""
    text: str = manifest_path.read_text(encoding="ascii")
    manifest: dict = yaml.load(text, Loader=yaml.CSafeLoader)
    assert "frame" in manifest, (
        f"{manifest_path} has no `frame:` header -- not a renderable manifest"
    )
    prizes: list[dict] = manifest.get("prizes") or []
    assert prizes, (
        f"{manifest_path} lists no prizes to finalize (empty grail stratum)"
    )
    frame: dict = manifest["frame"]
    results = [result_from_survivor(row=row, frame=frame) for row in prizes]
    # n=0: nothing rendered on rank alone, but every prize is rendered regardless of rank,
    # so a prizes-only input yields exactly the 422 prize demos with `prize_` stems.
    stems: list[str] = write_top_n(
        ranked=results, n=0, out=manifest_path.parent, tempo=tempo)
    assert all(stems), (
        "write_top_n left a prize unrendered -- every row passed here is a prize"
    )
    manifest_path.write_text(
        _stamp_prize_stems(text=text, stems=stems), encoding="ascii")
    write_frame_readme(frame_dir=manifest_path.parent)
    return len(stems)


def finalize_frame(*, frame_dir: Path, tempo: int) -> int:
    """Finalize the manifest inside *frame_dir* (the scratch `<frame>/` a sweep wrote)."""
    return finalize_manifest(manifest_path=frame_dir / PRIZES_MANIFEST, tempo=tempo)
