"""Finalize a DCP sweep manifest in place, without re-solving: render and name its prizes, and
name every ranked row.

A sweep killed before its final stage leaves a manifest whose survivors carry `stem: null`
and NO per-subject demo files (the demos, the stems and the `_readme.csv` are written once at
the end -- subject_dcp_run). This module completes that manifest FROM THE MANIFEST ALONE: it
rehydrates each prize row to its DcpSubjectResult (lossless -- the row carries the realisable
lines and the harmonic skeleton), renders the prize demo family with the canonical
`prize_<key>_<seed>_<NN>` stems via the sweep's own write_top_n, stamps those stems into the
manifest's prize rows, and regenerates the `_readme.csv` index so its `name` column matches the
rendered files and the stamped rows.

It then NAMES the `subjects:` span (operator ruling 2026-09-15): every library row carries a
stem, so a piece can say which subject it played and `--subject` can pin any of them. A name is
a pure function of the survivor and its rank (subject_dcp_output.survivor_stem), and the span
lists the top of the ranking in order, so a row's position IS its rank: a null row is stamped
with its name, and a named row must already carry exactly that name. Naming renders nothing --
demo files exist for the prizes (and a sweep's top --demos) only. A manifest whose prize span is
already finalized (a frame promoted before the ruling) skips the render and is only named.

Only null stems are filled; the criteria header, the capability tallies and every row body are
preserved VERBATIM. The manifest lists only an excerpt (the prizes plus the top-N ranked
subjects) of the full survivor set, so the sweep's write_dcp_manifest -- which recomputes the
tallies over the whole set -- cannot re-emit this file; a textual stamp of the stems is the
faithful completion.
"""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_output import PRIZE_STEM_PREFIX, survivor_stem, write_top_n
from subject_generator.subject_dcp_readme import write_frame_readme
from subject_generator.subject_dcp_render import result_from_survivor

# The line emit_survivor writes for an unnamed survivor (subject_dcp_report_survivor): a
# two-space list item whose only field is a null stem.
_NULL_STEM_LINE: str = "  - stem: null"
_STEM_LINE_PREFIX: str = "  - stem: "
# The top-level key that ends the prize span and opens the subjects span; a leading newline
# anchors it to column 0.
_SUBJECTS_MARKER: str = "\nsubjects:"


def _stamp_null_lines(*, text: str, stems: list[str], span: str) -> str:
    """Return *text* with its `stem: null` lines replaced, in order, by *stems*. FALSIFIABLE: a
    count mismatch between the null rows and the stems refuses to stamp."""
    lines: list[str] = text.split("\n")
    null_positions: list[int] = [k for k, ln in enumerate(lines) if ln == _NULL_STEM_LINE]
    assert len(null_positions) == len(stems), (
        f"{span} span has {len(null_positions)} unstamped stem rows but {len(stems)} "
        f"stems were given -- refusing to stamp a mismatched or partly-finalized manifest"
    )
    for k, stem in zip(null_positions, stems):
        lines[k] = f"{_STEM_LINE_PREFIX}{stem}"
    return "\n".join(lines)


def _stamp_prize_stems(*, text: str, stems: list[str]) -> str:
    """Return *text* with the prize span's `stem: null` lines replaced, in order, by *stems*.
    The prize span is everything before the top-level `subjects:` key; the subjects span (and
    the header) are left byte-for-byte."""
    idx: int = text.index(_SUBJECTS_MARKER)
    return _stamp_null_lines(text=text[:idx], stems=stems, span="prize") + text[idx:]


def _stamp_subject_stems(*, text: str, stems: list[str]) -> str:
    """Return *text* with the subjects span's `stem: null` lines replaced, in order, by *stems*;
    the header and the prize span are left byte-for-byte."""
    idx: int = text.index(_SUBJECTS_MARKER)
    return text[:idx] + _stamp_null_lines(text=text[idx:], stems=stems, span="subjects")


def _subject_names(*, manifest: dict) -> list[str]:
    """The name of every null-stem row of the `subjects:` span, in span order. A row's position
    is its rank, so its name is survivor_stem at that rank; a row that already carries a name
    must carry exactly that one. FALSIFIABLE: a name that disagrees with its rank refuses -- the
    span would not be the ranking's top in order, and positional naming would mislabel it."""
    names: list[str] = []
    for rank, row in enumerate(manifest.get("subjects") or []):
        name: str = survivor_stem(
            result=result_from_survivor(row=row, frame=manifest["frame"]), rank=rank)
        if row.get("stem") is None:
            names.append(name)
            continue
        assert row["stem"] == name, (
            f"subjects row {rank} (seed {row.get('seed')}) is named {row['stem']!r} but its "
            f"rank gives {name!r} -- the name disagrees with its rank, so the span is not the "
            f"ranking's top in order; re-sweep the frame rather than stamp positional names"
        )
    return names


def _render_unfinalized_prizes(
    *, manifest_path: Path, prizes: list[dict], frame: dict, tempo: int,
) -> list[str]:
    """Render the prize demo family and return its stems when the prize span is unfinalized;
    [] when every prize already carries a stem (a finalized frame -- nothing is re-rendered)."""
    if all(p.get("stem") for p in prizes):
        return []
    results = [result_from_survivor(row=row, frame=frame) for row in prizes]
    # n=0: nothing rendered on rank alone, but every prize is rendered regardless of rank.
    return write_top_n(ranked=results, n=0, out=manifest_path.parent, tempo=tempo)


def finalize_manifest(*, manifest_path: Path, tempo: int) -> int:
    """Complete *manifest_path* in place: render the prize demos and stamp their stems when the
    prize span is unfinalized, name every row of the subjects span, and rewrite the
    `_readme.csv` beside it. Returns the prize count rendered (0 when the prizes were already
    finalized). A partly-finalized prize span is refused by the stamp's count check."""
    text: str = manifest_path.read_text(encoding="ascii")
    manifest: dict = yaml.load(text, Loader=yaml.CSafeLoader)
    assert "frame" in manifest, (
        f"{manifest_path} has no `frame:` header -- not a renderable manifest"
    )
    prizes: list[dict] = manifest.get("prizes") or []
    assert prizes, (
        f"{manifest_path} lists no prizes to finalize (empty grail stratum)"
    )
    names: list[str] = _subject_names(manifest=manifest)
    rendered: list[str] = _render_unfinalized_prizes(
        manifest_path=manifest_path, prizes=prizes, frame=manifest["frame"], tempo=tempo)
    # A prize's ranked copy in the subjects span must carry the prize span's own name: the two
    # spans rank identically (grails lead), so a `prize_` name absent from the prize span means
    # the positional naming drifted from the ranking.
    prize_names: set[str] = set(rendered) | {str(p["stem"]) for p in prizes if p.get("stem")}
    stray: list[str] = [
        n for n in names if n.startswith(f"{PRIZE_STEM_PREFIX}_") and n not in prize_names]
    assert not stray, (
        f"{manifest_path}: subjects rows would be named {stray[:3]} but the prize span names no "
        f"such prize -- the subjects span is not ranked like the prize span; re-sweep the frame"
    )
    if rendered:
        text = _stamp_prize_stems(text=text, stems=rendered)
    manifest_path.write_text(_stamp_subject_stems(text=text, stems=names), encoding="ascii")
    write_frame_readme(frame_dir=manifest_path.parent)
    return len(rendered)
