"""The .mid subject import, end to end (tools/dcp/dcp_subject_import.py's orchestration, A008 shell).

Read the operator's line -> freeze it as a product-A subject -> solve or construct its
countersubjects over every skeleton its close admits -> rank them -> merge into the imported
library; and, at 3 voices, layer CS2 over the rows just written. Each stage is its own module;
this one wires them and REPORTS -- what was derived (bars, head notes, skeletons), what was not
enforced (the composer's own rules the line breaks), and what came back.

Both FRAME KINDS are written by default. A genre chooses which it draws -- the invention draws the
LINE frame, every other shipped genre the INVERTIBLE one -- so a subject imported into one alone
would be unreachable from half the roster. CS2 layers onto the invertible frame only: triple
counterpoint needs every pair octave-invertible, which is that frame's own gate.
"""
import logging
from pathlib import Path

from common.constants import SUBJECT_LIBRARY_IMPORTED
from subject_generator.subject_dcp_frame import frame_dirname, library_root
from subject_generator.subject_dcp_import import (
    admitting_skeletons, import_brief, skeleton_refusal, solve_imported)
from subject_generator.subject_dcp_import_layer import layer_import
from subject_generator.subject_dcp_import_write import write_import
from subject_generator.subject_dcp_pool import configure_logging
from subject_generator.subject_import_build import ImportedSubject, build_subject
from subject_generator.subject_import_grid import frame_bars
from subject_generator.subject_import_read import ImportedLine, read_line

_logger: logging.Logger = logging.getLogger("dcp_subject_import")

# The sweep seed an imported unit reports. An import is not a seed draw -- its subject is given --
# so the field is a constant, and a row's IDENTITY is its stem, which carries the operator's name.
_IMPORT_SEED: int = 0
# Path characters an import name may never contain, checked EXPLICITLY rather than through os.sep:
# on Windows os.sep is the backslash alone, so an os.sep-only guard lets a forward-slashed
# traversal through (CLAUDE.md, Coding).
_PATH_CHARS: tuple[str, ...] = ("/", "\\", ".", ":")
# The frame kinds an import writes, by the `--invertible` choice. `both` is the default: a genre
# picks the kind it draws, so writing one alone would put the subject out of half the roster's
# reach. CS2 layers onto the invertible frame only (a triple needs every pair octave-invertible).
FRAME_KINDS: dict[str, tuple[bool, ...]] = {
    "both": (True, False), "true": (True,), "false": (False,)}


def assert_import_name(name: str) -> None:
    """An import name is an ASCII word: it becomes a file stem and a manifest value, so it may not
    carry a path separator, a dot or a non-ASCII character."""
    assert name and name.isascii() and name.isidentifier(), (
        f"--name {name!r} must be an ASCII word of letters, digits and underscores, not starting "
        f"with a digit: it names files and is written into the manifest")
    assert not any(ch in name for ch in _PATH_CHARS), (
        f"--name {name!r} contains a path character {_PATH_CHARS}")


def resolve_metre(*, line: ImportedLine, override: tuple[int, int] | None) -> tuple[int, int]:
    """The frame's metre: the operator's override, else the file's own time signature."""
    if override is not None:
        return override
    assert line.metre is not None, (
        "the .mid declares no time signature, so its metre is unknown -- pass --metre N/D, or "
        "export the subject with its time signature")
    return line.metre


def _report(*, imported: ImportedSubject) -> None:
    """What the reader DERIVED and what it declined to enforce -- the operator's to judge."""
    subject = imported.subject
    _logger.info("subject in %s: %d notes, degrees %s, levels %s, durations %s, %d bar(s), "
                 "head of %d note(s) (the answer's tonal/real choice reads it)",
                 subject.home_key, len(subject.degrees), list(subject.degrees),
                 list(subject.pitch_levels), [str(d) for d in subject.durations],
                 imported.bars, imported.head_notes)
    if imported.advisories:
        _logger.warning(
            "this subject breaks the COMPOSER's own rules %s (counterpoint.gesture_legal); it is "
            "yours, so they are reported and not enforced (operator ruling 2026-09-19)",
            list(imported.advisories))


def read_subject(
    *, midi: Path, key: str, name: str, metre: tuple[int, int] | None, bars: int | None,
    head_notes: int | None,
) -> ImportedSubject:
    """The `.mid` at *midi* as a frozen subject, reported."""
    assert_import_name(name)
    line: ImportedLine = read_line(midi)
    frame_metre: tuple[int, int] = resolve_metre(line=line, override=metre)
    imported: ImportedSubject = build_subject(
        line=line, key=key, metre=frame_metre, name=name, head_override=head_notes,
        bars=bars if bars is not None else frame_bars(line=line, metre=frame_metre))
    _report(imported=imported)
    return imported


def import_one_frame(
    *, imported: ImportedSubject, name: str, harmonic_rhythm: str, invertible: bool,
    source_path: Path,
    demos: int, tempo: int, workers: int,
) -> Path:
    """Solve, rank and merge one FRAME KIND of this subject; returns the frame folder written."""
    brief = import_brief(subject=imported.subject, bars=imported.bars,
                         harmonic_rhythm=harmonic_rhythm, invertible=invertible)
    skeletons = admitting_skeletons(subject=imported.subject, brief=brief,
                                    harmonic_rhythm=harmonic_rhythm)
    assert skeletons, skeleton_refusal(
        subject=imported.subject, brief=brief, harmonic_rhythm=harmonic_rhythm)
    _logger.info("%s frame: %d admitting skeleton(s) %s", "invertible" if invertible else "line",
                 len(skeletons), [list(s) for s in skeletons])
    collected, ranked = solve_imported(
        subject=imported.subject, brief=brief, skeletons=skeletons, seed=_IMPORT_SEED,
        workers=workers)
    assert ranked, (
        f"{collected} countersubject(s) were built against this subject for the "
        f"{'invertible' if invertible else 'line'} frame and NONE certified: every one failed the "
        f"statement walk, the countersubject span or motion floor, the answer, or invertibility. "
        f"The subject admits no clean countersubject as written -- a musical result, not a tool "
        f"failure. Re-voice the line and import again")
    frame_dir: Path = library_root(SUBJECT_LIBRARY_IMPORTED) / frame_dirname(
        metre=imported.subject.metre, bars=imported.bars, harmonic_rhythm=harmonic_rhythm,
        voice_count=2, invertible=invertible)
    stems: list[str] = write_import(
        frame_dir=frame_dir, name=name, results=ranked, pairs_collected=collected,
        demos=demos, tempo=tempo, source=name, source_path=source_path,
        frame={"metre": list(imported.subject.metre), "bars": imported.bars,
               "harmonic_rhythm": harmonic_rhythm, "invertible": invertible})
    _logger.info("wrote %d row(s) to %s; pin one with --subject-library imported --subject %s",
                 len(stems), frame_dir, stems[0])
    return frame_dir


def layer_cs2(
    *, imported: ImportedSubject, name: str, harmonic_rhythm: str, frame_dir: Path,
    source_path: Path,
    layer_rows: int, demos: int, tempo: int, workers: int,
) -> None:
    """Layer CS2 over this import's invertible-frame rows into the `_3v` frame beside them."""
    metre: tuple[int, int] = imported.subject.metre
    triples, ranked = layer_import(frame_dir=frame_dir, name=name, metre=metre,
                                   bars=imported.bars, harmonic_rhythm=harmonic_rhythm,
                                   rows=layer_rows, workers=workers)
    assert ranked, (
        f"{triples} candidate triple(s) and none admitted: this subject and its countersubjects "
        f"carry no clean third line. The 2-voice rows above are written and usable")
    dir3: Path = library_root(SUBJECT_LIBRARY_IMPORTED) / frame_dirname(
        metre=metre, bars=imported.bars, harmonic_rhythm=harmonic_rhythm, voice_count=3)
    stems: list[str] = write_import(
        frame_dir=dir3, name=name, results=ranked, pairs_collected=triples, demos=demos,
        tempo=tempo, source=name, source_path=source_path,
        frame={"metre": list(metre), "bars": imported.bars,
               "harmonic_rhythm": harmonic_rhythm, "invertible": True, "voice_count": 3})
    _logger.info("wrote %d triple row(s) to %s; pin one with --subject %s",
                 len(stems), dir3, stems[0])


def run_import(
    *, midi: Path, key: str, name: str, metre: tuple[int, int] | None, bars: int | None,
    harmonic_rhythm: str, head_notes: int | None, voices: int, demos: int, tempo: int,
    layer_rows: int, invertible: str, workers: int,
) -> None:
    """Import *midi* as the subject *name* and write its rows into the imported library, solving
    its independent skeletons (and CS2 rows) on *workers* processes."""
    configure_logging(log_file=None)
    imported: ImportedSubject = read_subject(
        midi=midi, key=key, name=name, metre=metre, bars=bars, head_notes=head_notes)
    written: dict[bool, Path] = {
        kind: import_one_frame(imported=imported, name=name, harmonic_rhythm=harmonic_rhythm,
                               invertible=kind, demos=demos, tempo=tempo, source_path=midi,
                               workers=workers)
        for kind in FRAME_KINDS[invertible]}
    if voices == 2:
        return
    assert True in written, (
        "--voices 3 layers CS2 onto the INVERTIBLE frame (a triple needs every pair "
        "octave-invertible), which --invertible false did not write; drop that flag")
    layer_cs2(imported=imported, name=name, harmonic_rhythm=harmonic_rhythm,
              frame_dir=written[True], layer_rows=layer_rows, demos=demos, tempo=tempo, workers=workers,
              source_path=midi)
