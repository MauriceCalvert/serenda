"""The compose's final check of a .note under its FORMATION's pair scope (the players as composed, not one keyboard).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\proto\\check_formation.py <file.note> <formation name>
"""
import sys
from pathlib import Path

sys.path[:0] = ["src", ".", "tools"]
from check_piece_cli import load_note_csv  # noqa: E402
from checker.pair_scope import formation_scope  # noqa: E402
from checker.piece_checker import check_piece, report_faults  # noqa: E402
from common.formation_load import load_formation  # noqa: E402
from driver_capability import default_voice_ranges  # noqa: E402

notes = load_note_csv(path=Path(sys.argv[1]))
scope = formation_scope(load_formation(sys.argv[2]))
faults = check_piece(notes=notes, metre=(4, 4), voice_ranges=default_voice_ranges(notes), pairs=scope)
for f in sorted(faults, key=lambda f: f.onset):
    bar = int(f.onset) + 1
    print(f"bar {bar} beat {float((f.onset - (bar - 1)) * 4 + 1):g}: [{f.severity}] {f.kind} {f.voices} -- {f.detail[:110]}")
print(f"{sum(f.severity == 'error' for f in faults)} error(s), {sum(f.severity != 'error' for f in faults)} warning(s)")
