"""Finalize a DCP sweep manifest in place, without re-solving: render its prizes' demos and name
every row BY ITS RANK.

A row's NAME is a pure function of the survivor and its RANK -- its position in the frame's whole
library order (subject_dcp_output.survivor_stem: `prize_`/`subject_` + key + seed + NN). The sweep
names every row at every rewrite (subject_dcp_run / subject_dcp_layered), so a sweep killed before
its final stage leaves a manifest whose rows are NAMED but whose prize demos -- written once, at
the end -- are absent, with no `_readme.csv`. This module completes that manifest FROM THE MANIFEST
ALONE: it rehydrates each prize row to its DcpSubjectResult (lossless -- the row carries the
realisable lines and the harmonic skeleton), renders the demo family of every prize whose files
are missing, under its name, via the sweep's own write_top_n, and regenerates the `_readme.csv`
index so its `name` column matches the rendered files.

RANK, NEVER SPAN POSITION. The `subjects:` span is the top of the order, so a listed row's
position IS its rank. The `prizes:` span lists every grail in the order, but under the
quality-first order (subject_quality_first.md P8) a grail may sit anywhere in it, so a prize's
place in the prize span is NOT its rank: a listed prize takes the rank of its own ranked copy in
the subjects span, and an unlisted one the NN of the name the sweep gave it. A LEGACY manifest --
written before the sweep's rewrite named its rows, every row `stem: null` -- is named wherever the
rank is in the file (every subjects row, every listed prize); an unlisted, unnamed prize's rank is
not, and it is refused with the fix named (re-run the sweep). Every name a row already carries must
be exactly its rank's, and the prize span must rise in rank; either disagreement refuses, so a
finalized manifest's stems equal its rank positions (operator ruling 2026-09-15: every library row
is named, so a piece can say which subject it played and `--subject` can pin it).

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
from subject_generator.subject_dcp_search import DcpSubjectResult

# The line emit_survivor writes for an unnamed survivor (subject_dcp_report_survivor): a
# two-space list item whose only field is a null stem.
_NULL_STEM_LINE: str = "  - stem: null"
_STEM_LINE_PREFIX: str = "  - stem: "
# The top-level key that ends the prize span and opens the subjects span; a leading newline
# anchors it to column 0.
_SUBJECTS_MARKER: str = "\nsubjects:"
# The demo files write_top_n writes for EVERY rendered survivor (subject_dcp_output._write_survivor).
# The .pdf is best-effort -- skipped when LilyPond is absent, and for a triple -- so its absence never
# marks a demo family incomplete.
_DEMO_SUFFIXES: tuple[str, ...] = (".mid", ".note", ".yaml")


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


def stem_rank(stem: str) -> int:
    """The rank a sweep name carries: the NN survivor_stem ends it with. Only the digits are read
    here; a caller that names the row re-derives the whole name from this rank, so a foreign key,
    seed or prefix is refused there. FALSIFIABLE: a name with no trailing rank refuses."""
    tail: str = stem.rsplit("_", 1)[-1]
    assert tail.isdigit(), (
        f"stem {stem!r} does not end in a rank -- not a sweep name (prefix_key_seed_NN, "
        f"subject_dcp_output.survivor_stem); re-sweep the frame"
    )
    return int(tail)


def _identity(row: dict) -> tuple:
    """A manifest row's SUBJECT: the ranking's own one-row-per-subject identity (mode, degrees,
    durations, pitch levels -- subject_dcp_result_rank._dedup_key), by which a prize row finds its
    own ranked copy in the subjects span."""
    return (row["home_mode"], tuple(row["subject_degrees"]), tuple(row["subject_durations"]),
            tuple(row["subject_pitch_levels"]))


def _prize_rank(*, row: dict, listed_at: dict[tuple, int], listed: int) -> int:
    """One prize row's rank: its ranked copy's position when the subjects span lists it, else the
    NN of the name the sweep gave it, which must then lie beyond the listed span. FALSIFIABLE: an
    unlisted, unnamed prize refuses -- its rank is not in the manifest."""
    position: int | None = listed_at.get(_identity(row))
    if position is not None:
        return position
    stem: str | None = row.get("stem")
    assert stem is not None, (
        f"prize row (seed {row.get('seed')}) is neither listed in the subjects span nor named, so "
        f"its rank (its name's NN) is not in this manifest: under the quality-first order a grail's "
        f"place in the prize span is not its rank. The manifest predates the sweep rewrite that "
        f"names every row by its rank -- re-run the sweep (tools/dcp/dcp_subject_search.py), whose "
        f"killed-run record then names every row"
    )
    rank: int = stem_rank(stem)
    assert rank >= listed, (
        f"prize {stem} names rank {rank}, inside the {listed}-row subjects span, but that span does "
        f"not list it -- the name disagrees with its rank; re-sweep the frame"
    )
    return rank


def prize_ranks(*, prizes: list[dict], subjects: list[dict]) -> list[int]:
    """Each `prizes:` row's rank in the library order (see the module docstring), from the
    manifest alone. FALSIFIABLE: a subjects span listing one subject twice (not a ranking's one row
    per subject) and a prize span that does not rise in rank (reordered, or a name that disagrees
    with its rank) both refuse."""
    listed_at: dict[tuple, int] = {_identity(row): rank for rank, row in enumerate(subjects)}
    assert len(listed_at) == len(subjects), (
        f"the subjects span lists {len(subjects) - len(listed_at)} subject(s) twice -- a ranking "
        f"keeps one row per subject, so this is not a sweep's span; re-sweep the frame"
    )
    ranks: list[int] = [
        _prize_rank(row=row, listed_at=listed_at, listed=len(subjects)) for row in prizes]
    assert all(a < b for a, b in zip(ranks, ranks[1:])), (
        f"the prize span's ranks {ranks[:12]} do not rise -- `prizes:` lists the grails in the "
        f"library order, so the span was reordered or a name disagrees with its rank; re-sweep "
        f"the frame"
    )
    return ranks


def _names(
    *, rows: list[dict], ranks: list[int], frame: dict, span: str,
) -> tuple[list[DcpSubjectResult], list[str]]:
    """Each row rehydrated, and its NAME at its rank (survivor_stem). FALSIFIABLE: a row that
    already carries a name must carry exactly its rank's."""
    results: list[DcpSubjectResult] = [result_from_survivor(row=row, frame=frame) for row in rows]
    names: list[str] = [survivor_stem(result=r, rank=rank) for r, rank in zip(results, ranks)]
    wrong: list[tuple[str, str]] = [
        (row["stem"], name) for row, name in zip(rows, names) if row.get("stem") not in (None, name)]
    assert not wrong, (
        f"{span} row named {wrong[0][0]!r} but its rank gives {wrong[0][1]!r} ({len(wrong)} such "
        f"row(s)) -- the name disagrees with its rank, so the span is not the ranking's in order; "
        f"re-sweep the frame rather than stamp positional names"
    )
    return results, names


def _check_grails(*, prize_names: list[str], subject_names: list[str]) -> None:
    """FALSIFIABLE: every prize-span row is a grail, and every grail the subjects span lists is a
    prize-span row (`prizes:` holds every grail, always full)."""
    prefix: str = f"{PRIZE_STEM_PREFIX}_"
    not_grails: list[str] = [n for n in prize_names if not n.startswith(prefix)]
    assert not not_grails, (
        f"the prize span holds {not_grails[:3]}, which are not grails -- `prizes:` is the grail "
        f"stratum only; re-sweep the frame"
    )
    stray: list[str] = [
        n for n in subject_names if n.startswith(prefix) and n not in set(prize_names)]
    assert not stray, (
        f"the subjects span lists grails {stray[:3]} that the prize span omits -- `prizes:` holds "
        f"every grail; re-sweep the frame"
    )


def _render_missing(
    *, out: Path, results: list[DcpSubjectResult], names: list[str], tempo: int,
) -> list[str]:
    """Render, under its name, the demo family of every prize whose files are not all beside the
    manifest, and return those names; [] when every family is present (a finalized or promoted
    frame re-renders nothing)."""
    missing: list[int] = [
        k for k, name in enumerate(names)
        if not all((out / f"{name}{suffix}").is_file() for suffix in _DEMO_SUFFIXES)]
    if not missing:
        return []
    # n=0: nothing is rendered on rank alone, and every prize is rendered regardless of rank.
    return write_top_n(ranked=[results[k] for k in missing], n=0, out=out, tempo=tempo,
                       stems=[names[k] for k in missing])


def _unnamed(*, rows: list[dict], names: list[str]) -> list[str]:
    """The names of *rows*' `stem: null` rows, in span order -- what the textual stamp fills."""
    return [name for row, name in zip(rows, names) if row.get("stem") is None]


def finalize_manifest(*, manifest_path: Path, tempo: int) -> int:
    """Complete *manifest_path* in place: name every row of both spans by its rank, render the
    demo family of every prize whose files are missing, stamp the null stems, and rewrite the
    `_readme.csv` beside it. Returns the prize count rendered (0 when every prize's demos were
    already there)."""
    text: str = manifest_path.read_text(encoding="ascii")
    manifest: dict = yaml.load(text, Loader=yaml.CSafeLoader)
    assert "frame" in manifest, (
        f"{manifest_path} has no `frame:` header -- not a renderable manifest"
    )
    prizes: list[dict] = manifest.get("prizes") or []
    assert prizes, (
        f"{manifest_path} lists no prizes to finalize (empty grail stratum)"
    )
    subjects: list[dict] = manifest.get("subjects") or []
    frame: dict = manifest["frame"]
    _, subject_names = _names(
        rows=subjects, ranks=list(range(len(subjects))), frame=frame, span="subjects")
    results, prize_names = _names(
        rows=prizes, ranks=prize_ranks(prizes=prizes, subjects=subjects), frame=frame, span="prize")
    _check_grails(prize_names=prize_names, subject_names=subject_names)
    rendered: list[str] = _render_missing(
        out=manifest_path.parent, results=results, names=prize_names, tempo=tempo)
    text = _stamp_prize_stems(text=text, stems=_unnamed(rows=prizes, names=prize_names))
    text = _stamp_subject_stems(text=text, stems=_unnamed(rows=subjects, names=subject_names))
    manifest_path.write_text(text, encoding="ascii")
    write_frame_readme(frame_dir=manifest_path.parent)
    return len(rendered)
