"""Re-solve the countersubjects of ONE committed subject line in a 3-voice frame (operator 2026-12-15).

A re-sweep re-solves every line of a frame. This keeps one subject LINE and re-solves only what was laid against
it, with the sweep's own code and its own library settings, so the row it writes is the row a re-sweep would write:

1. The line is rebuilt from its committed row (`subject_dcp_pool.row_subject`) and frozen.
2. Its countersubject is solved by the sweep's own unit task (`search_seed`: the library fill under the re-strike cap
   and every priced family, gated by the statement walk, the answer and the invertibility certifier), and the
   frame's own per-subject choice keeps one (`rank_results`).
3. CS2 is layered on that pair by the layered sweep's own per-survivor task (`layer_one`), with its distances, draw
   budget, re-strike cap and shadow price, and the receipt it writes holds the new rows.
4. The line's rows in the frame's manifest are swapped for the new ones and the manifest is rewritten with the
   writer that built it (`write_export`), which reproduces every other row byte for byte.
5. The catalogue entry is swapped the same way. A layered row's line stem hashes the subject WITH its countersubject
   (`candidate_stem`'s context), so a new countersubject is a new line: the old entry's record for this frame leaves
   the catalogue and the new line's record joins it (`convert_subject`, `merge_entries`).

Why it exists: publish 025 (Invention F) drew row CCOCNDXG, whose countersubject sat on degree 6 against the tonic for
the whole bar. The off-chord price (`counterpoint.law_off_chord`) fixes the solve; the operator asked for that ONE
subject to be re-solved now and the library re-swept later. The receipts are scratch, under the caller's directory.
"""
import logging
from pathlib import Path

import yaml

from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_collect import frame_key
from subject_generator.subject_dcp_layered import LAYERED_DISTANCES, LAYERED_DRAW_LIMIT
from subject_generator.subject_dcp_manifest_catalogue import by_subject, convert_subject, merge_entries
from subject_generator.subject_dcp_pool import layer_one, row_subject
from subject_generator.subject_dcp_report_survivor import emit_survivor
from subject_generator.subject_dcp_result_rank import rank_results
from subject_generator.subject_dcp_search import DcpSubjectResult, search_seed

_logger: logging.Logger = logging.getLogger("dcp_resolve_subject")

_LINE_PARTS: int = 4          # candidate, key, d<opening>, line hash: the part of a row stem naming its line
_LAYERED_VOICES: int = 3
_OCTAVE: int = 8


def line_of(stem: str) -> str:
    """The line a row stem `candidate_<key>_d<opening>_<line>_<combination>` combines."""
    parts: list[str] = stem.split("_")
    assert len(parts) == _LINE_PARTS + 1 and parts[0] == "candidate", (
        f"row {stem!r} is not named `candidate_<key>_d<opening>_<line>_<combination>`: re-promote the frame")
    return "_".join(parts[:_LINE_PARTS])


def line_rows(manifest: dict, line: str) -> list[dict]:
    """The manifest's rows of *line*, in manifest order."""
    rows: list[dict] = [row for row in manifest["subjects"] if line_of(row["stem"]) == line]
    assert rows, f"the manifest holds no row of line {line}: name a line the frame carries (its catalogue stem)"
    return rows


def _survivor_row(result: DcpSubjectResult) -> dict:
    """A 2-voice survivor as the manifest row the layered sweep reads (the writer's own block, parsed back)."""
    lines: list[str] = ["rows:"]
    emit_survivor(lines=lines, result=result, stem="")
    return yaml.safe_load(chr(10).join(lines))["rows"][0]


def resolve_rows(*, row: dict, frame: dict, scratch: Path, tempo: int) -> list[dict]:
    """The new 3-voice rows of *row*'s subject line: its countersubject re-solved, then CS2 layered (module
    docstring, steps 1-3). *scratch* receives the layered receipt. Empty when the pair admits no third line."""
    assert frame["voice_count"] == _LAYERED_VOICES, (
        f"frame {frame} is not a 3-voice frame: this tool re-solves a layered line (CS1 and CS2)")
    metre: tuple[int, int] = (int(frame["metre"][0]), int(frame["metre"][1]))
    seed: int = int(row["seed"])
    brief = build_search_brief(mode=row["home_mode"], seed=seed, length_bars=frame["bars"], metre=metre,
                               harmonic_rhythm=frame["harmonic_rhythm"], opening_degree=int(row["subject_degrees"][0]))
    subject = row_subject(row=row, brief=brief)
    skeleton: list[str] = [str(numeral) for numeral in row["harmonic_skeleton"]]
    collected, survivors = search_seed(brief=brief, seed=seed, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                                       harmonic_slots=skeleton, subjects=[subject])
    kept: list[DcpSubjectResult] = rank_results(results=survivors)
    assert len(kept) == 1, (
        f"{collected} pair(s) solved against the line and {len(kept)} kept: the subject admits no clean "
        f"countersubject under the library's laws -- a musical result, so leave its old rows")
    base: dict = _survivor_row(kept[0])
    assert _OCTAVE in base["invertible_at"], (
        f"the kept countersubject inverts at {base['invertible_at']}, not the octave a layered triple needs")
    _logger.info("countersubject re-solved: %s (from %d pairs)", base["cs_degrees"], collected)
    layer_one(seed, base, length_bars=frame["bars"], metre=metre, harmonic_rhythm=frame["harmonic_rhythm"],
              distances=LAYERED_DISTANCES, limit=LAYERED_DRAW_LIMIT, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
              price_shadow=True, checkpoints=scratch, tempo=tempo, develop_phrasing=True)
    receipts: list[Path] = sorted(scratch.glob("candidate_*.yaml"))
    assert len(receipts) <= 1, f"{scratch} holds {len(receipts)} receipts: re-solve into an empty directory"
    return [] if not receipts else list(yaml.safe_load(receipts[0].read_text(encoding="utf-8"))["combinations"])


def replace_rows(manifest: dict, line: str, rows: list[dict]) -> dict:
    """*manifest* with *line*'s rows swapped for *rows*, in the packer's order (by line stem, each line's rows in
    receipt order) and its row tally updated."""
    assert rows, "no new rows to swap in: keep the line's old rows"
    new_lines: set[str] = {line_of(row["stem"]) for row in rows}
    assert len(new_lines) == 1, f"the new rows combine {len(new_lines)} lines, not one"
    kept: list[dict] = [row for row in manifest["subjects"] if line_of(row["stem"]) != line]
    assert len(kept) < len(manifest["subjects"]), f"the manifest holds no row of line {line}"
    assert not new_lines & {line_of(row["stem"]) for row in kept}, (
        f"line {next(iter(new_lines))} is already in the manifest: it was re-solved before")
    merged: list[dict] = sorted(kept + rows, key=lambda row: line_of(row["stem"]))
    return {**manifest, "subjects": merged, "listed_in_manifest": len(merged)}


def replace_entry(catalogue: dict, line: str, frame: dict, rows: list[dict]) -> dict:
    """*catalogue* with the old *line*'s record for *frame* removed (its entry too, when that was its only frame) and
    the new line's record merged in."""
    key: tuple = frame_key({"frame": frame})
    entries: list[dict] = []
    found: bool = False
    for entry in catalogue["subjects"]:
        if entry["stem"] != line:
            entries.append(entry)
            continue
        found = True
        frames: list[dict] = [record for record in entry["frames"] if frame_key(record) != key]
        assert len(frames) < len(entry["frames"]), f"catalogue entry {entry['id']} has no record for frame {frame}"
        if frames:
            entries.append({**entry, "frames": frames})
    assert found, f"the catalogue holds no entry for line {line}"
    groups: dict[str, list[dict]] = by_subject(rows)
    converted: list[dict] = [convert_subject(stem, group, frame) for stem, group in groups.items()]
    return merge_entries({**catalogue, "subjects": entries}, converted, sources=[f"resolved:{line}"])
