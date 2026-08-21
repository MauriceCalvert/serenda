r"""Audit and repoint the Sforzando SFZ sample-library paths baked into .rpp files.

    .venv/Scripts/python tools/fix_rpp_sample_paths.py --list
    .venv/Scripts/python tools/fix_rpp_sample_paths.py --check
    .venv/Scripts/python tools/fix_rpp_sample_paths.py \
        --from D:/projects/Barok/barok/source/serenda/src/publisher/Recorder_CE/ \
        --to   P:/Recorder_CE/  --write

Each consort instrument in src/publisher/fx_sources/ is a saved REAPER project whose
Sforzando track remembers, by ABSOLUTE path, which .sfz patch it loaded -- a path
buried in the plugin's compressed state chunk, not plain text (see
src/publisher/rpp_sforzando and the README beside this script). Relocate a sample
library and every render silently loads nothing; this tool rewrites those paths.

Modes (all default to scanning src/publisher/fx_sources/*.rpp; pass paths to narrow):
  --list           print every Sforzando slot's current .sfz path and exit.
  --check          verify each (remapped) .sfz exists on disk; exit non-zero if any
                   is missing -- a fast "are all renders wired up?" gate.
  --from/--to      a prefix remap (repeatable, paired): a slot path starting with
                   --from is repointed under --to. Dry-run unless --write.
  --write          apply the remaps in place (LF-terminated, verified round-trip).

Thin CLI: the codec + surgery live in src/publisher/rpp_sforzando (importable,
tested). No engine imports -- pure .rpp bytes.
"""
import argparse
import sys
from pathlib import Path

from publisher.rpp_sforzando import FileResult, Remap, repoint_file

_ROOT: Path = Path(__file__).resolve().parent.parent
_DEFAULT_DIR: Path = _ROOT / "src" / "publisher" / "fx_sources"


def _targets(paths: list[Path]) -> list[Path]:
    """The .rpp files to process: the given paths, or every .rpp in the default
    fx_sources directory."""
    if paths:
        for p in paths:
            assert p.is_file(), f"not a file: {p}"
        return paths
    files: list[Path] = sorted(_DEFAULT_DIR.glob("*.rpp"))
    assert files, f"no .rpp under {_DEFAULT_DIR}"
    return files


def _report(result: FileResult, *, checked: bool) -> None:
    """Print one file's slots: current -> repointed, change and existence flags."""
    if not result.slots:
        return
    print(result.path.relative_to(_ROOT) if result.path.is_relative_to(_ROOT)
          else result.path)
    for slot in result.slots:
        mark: str = " (CHANGED)" if slot.changed else ""
        exist: str = ""
        if checked:
            exist = "  [OK]" if slot.exists else "  [MISSING]"
        arrow: str = f"{slot.old}" if not slot.changed else f"{slot.old}\n      -> {slot.new}"
        print(f"    {arrow}{mark}{exist}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit/repoint Sforzando SFZ paths in REAPER .rpp files")
    parser.add_argument("paths", nargs="*", type=Path,
                        help="specific .rpp files (default: src/publisher/fx_sources/*.rpp)")
    parser.add_argument("--from", dest="froms", action="append", default=[],
                        metavar="PREFIX", help="source path prefix to remap (repeatable)")
    parser.add_argument("--to", dest="tos", action="append", default=[],
                        metavar="PREFIX", help="destination prefix (paired with --from)")
    parser.add_argument("--list", action="store_true",
                        help="just print current slot paths, then exit")
    parser.add_argument("--check", action="store_true",
                        help="verify each target .sfz exists; exit non-zero if any missing")
    parser.add_argument("--write", action="store_true",
                        help="apply the remaps in place (default: dry-run)")
    return parser


def _process(files: list[Path], remaps: tuple[Remap, ...], *,
             list_mode: bool, write: bool, checked: bool) -> int:
    """Report (and optionally write) every file; return the count of missing .sfz."""
    changed_files: int = 0
    total_slots: int = 0
    missing: int = 0
    for path in files:
        result: FileResult = repoint_file(
            path, () if list_mode else remaps, check_exists=checked)
        _report(result, checked=checked)
        total_slots += len(result.slots)
        missing += sum(1 for s in result.slots if checked and not s.exists)
        if result.changed and write:
            assert result.new_text is not None
            path.write_text(result.new_text, encoding="utf-8")
            print(f"    WROTE {path.name}")
        changed_files += int(result.changed)

    verb: str = "wrote" if write else ("would change" if remaps else "found")
    n: int = changed_files if remaps else total_slots
    unit: str = "file(s)" if remaps else "slot(s)"
    print(f"\n{verb} {n} {unit} across {len(files)} .rpp"
          + (f"; {missing} MISSING on disk" if checked else ""))
    return missing


def main() -> None:
    args = _build_parser().parse_args()
    assert len(args.froms) == len(args.tos), (
        f"--from and --to must be paired: got {len(args.froms)} --from, "
        f"{len(args.tos)} --to"
    )
    remaps: tuple[Remap, ...] = tuple(zip(args.froms, args.tos))
    assert not (args.list and args.write), "--list is read-only; drop --write"
    assert remaps or not args.write, "--write needs at least one --from/--to remap"
    missing: int = _process(
        _targets(args.paths), remaps,
        list_mode=args.list, write=args.write, checked=args.check)
    if args.check and missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
