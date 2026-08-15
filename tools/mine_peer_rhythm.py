"""Mine the two-voice PEER RHYTHM grammar from the canonical corpus (peer_rhythm_grammar.md).

    python tools/mine_peer_rhythm.py [--db corpus/canonical.db] [--out <path>]

The spun dialogue's moving second voice was built from authored constants (a fixed density
ratio, an 8th-note floor, four shapes on a 7-bar clock). Operator ruling 2026-08-14: a number
that encodes a rhythm decision must be DRAWN from a corpus measurement, not authored. This is
the measurement -- one density value per movement (the planner draws a piece's from the
population) plus each metre's pooled per-16th-slot peer attack rate. The pure mine and its DB
reader live in `analysis.device.extract_peer_rhythm`; this is the thin argv-and-IO shell (A010).

**The population is every two-actuator movement, corpus-wide** -- NOT a genre slice. The peer
is the shared second voice of `spun_dialogue`, used by every device-schedule spun genre, so its
grammar is measured over Bach's whole two-voice clavier texture, not one genre's. `actuators==2`
is the selector; the mine reproduces peer_rhythm_grammar.md section 2 (262 movements, 14,325
two-voice bars, per-piece density median 0.60, 4/4 downbeat attack 0.86).

The mine STAGES to `data/mined/_corpus/`; promotion into `data/grammars/device_schedule/` is a
separate, deliberate manual act (the `mine_chord_quality.py` precedent, S10.3).
"""
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.device.extract_peer_rhythm_io import (                 # noqa: E402
    emit, mine_slice_peer_rhythm,
)
from analysis.io.corpus_provenance import stamp_of, to_json          # noqa: E402

_DEFAULT_DB: str = "corpus/canonical.db"
# The mine stages here; the leading underscore keeps `_corpus` out of the slice namespace,
# exactly as `mine_chord_quality.py` stages its corpus-wide table.
_DEFAULT_OUT: str = "data/mined/_corpus/peer_rhythm.yaml"

# The population: every movement of exactly two actuators. Two actuators is one producer of
# sound per voice (CLAUDE.md), so a two-actuator movement IS a two-voice texture -- the one
# the spun peer plays. No genre filter: the peer grammar is shared across spun genres.
_POPULATION_QUERY: str = "SELECT ID FROM vMovement WHERE actuators = 2 ORDER BY ID"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the "
        f"main checkout only (CLAUDE.md); run this mine from there.")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    movements = [int(r[0]) for r in conn.execute(_POPULATION_QUERY)]
    assert movements, f"{db}: no two-actuator movement to mine the peer rhythm from"
    vocab = mine_slice_peer_rhythm(conn, movements)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(vocab, stamp_json=stamp_json), encoding="utf-8")
    print(
        f"{out}: {len(vocab.densities)} movements, {vocab.total_two_voice_bars} two-voice "
        f"bars, {len(vocab.profiles)} metre profiles")
    for reason, n in sorted(vocab.excluded.items()):
        print(f"  EXCLUDED (density): {reason} -- {n} movement(s)")
    for metre, bars in sorted(vocab.profile_excluded.items()):
        print(f"  UNPROFILED metre {metre}: {bars} bars (< profiling floor)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
