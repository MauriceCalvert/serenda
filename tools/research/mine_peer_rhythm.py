"""Mine the two-voice PEER RHYTHM grammar from the canonical corpus (peer_rhythm_grammar.md).

    python tools/research/mine_peer_rhythm.py [--db corpus/canonical.db] [--out <path>] [--restate-out <path>]

The spun dialogue's moving second voice was built from authored constants (a fixed density
ratio, an 8th-note floor, four shapes on a 7-bar clock). Operator ruling 2026-08-14: a number
that encodes a rhythm decision must be DRAWN from a corpus measurement, not authored. This is
the measurement -- one density value per movement (the planner draws a piece's from the
population) plus each metre's pooled per-16th-slot peer attack rate. The pure mine and its DB
reader live in `analysis.device.extract_peer_rhythm`; this is the thin argv-and-IO shell (A010).

**The population is every two-actuator movement, corpus-wide** -- NOT a genre slice. The peer
is the shared second voice of `spun_dialogue`, used by every device-schedule spun genre, so its
grammar is measured over Bach's whole two-voice CLAVIER texture, not one genre's. `actuators==2`
is the texture selector, and the solo-string refusal is what makes the population the clavier one
its own sentence claims (operator ruling 2026-09-21, #0523): an unaccompanied violin or cello is
ONE line whose double stops the encoding spreads across two actuators, so `actuators == 2` alone
reads it as a two-voice dialogue it never was. peer_rhythm_grammar.md section 2's census (262
movements, 14,325 two-voice bars) was taken before that refusal and before the #0461 rebuild split
the cello suites; the density median 0.60 and the 4/4 downbeat attack 0.86 are what to reproduce.

The mine STAGES to `data/mined/_corpus/`; promotion into `data/grammars/device_schedule/` is a
separate, deliberate manual act (the `mine_chord_quality.py` precedent, S10.3).
"""
import json
import sqlite3
import sys
from pathlib import Path

from analysis.device.extract_peer_rhythm_io import (
    emit, emit_restate, mine_slice_peer_restate, mine_slice_peer_rhythm,
)
from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.io.selection_source import solo_string_clause

_DEFAULT_DB: str = "corpus/canonical.db"
# The mine stages here; the leading underscore keeps `_corpus` out of the slice namespace,
# exactly as `mine_chord_quality.py` stages its corpus-wide table.
_DEFAULT_OUT: str = "data/mined/_corpus/peer_rhythm.yaml"
# The peer's bar-to-bar restatement over the SAME population (his Q2 ruling, 2026-10-02), its own artefact so the
# drawn rhythm grammar above is untouched by it.
_DEFAULT_RESTATE_OUT: str = "data/mined/_corpus/peer_restate.yaml"

# The population: every movement of exactly two actuators, solo-string sources refused. Two
# actuators is one producer of sound per voice (CLAUDE.md), so a two-actuator KEYBOARD movement
# IS a two-voice texture -- the one the spun peer plays. No genre filter: the peer grammar is
# shared across spun genres. `{source}` is `selection_source.solo_string_clause`, IMPORTED rather
# than restated: this query is a second selection authority beside `analysis.io.selection`
# (L017), and a second spelling of "which sources" is a second authority that goes stale behind
# the first (operator ruling 2026-09-21, #0523).
_POPULATION_QUERY: str = (
    "SELECT ID FROM vMovement WHERE actuators = 2 AND {source} ORDER BY ID")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    restate_out = Path(argv[argv.index("--restate-out") + 1] if "--restate-out" in argv else _DEFAULT_RESTATE_OUT)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the "
        f"main checkout only (CLAUDE.md); run this mine from there.")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    clause, params = solo_string_clause(conn, slice_name="peer_rhythm")
    movements = [int(r[0])
                 for r in conn.execute(_POPULATION_QUERY.format(source=clause), params)]
    assert movements, f"{db}: no two-actuator movement to mine the peer rhythm from"
    vocab = mine_slice_peer_rhythm(conn, movements)
    restate, restate_excluded = mine_slice_peer_restate(conn, movements)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(vocab, stamp_json=stamp_json), encoding="utf-8")
    restate_out.write_text(emit_restate(rows=restate, excluded=restate_excluded, stamp_json=stamp_json),
                           encoding="utf-8")
    print(f"{restate_out}: {len(restate)} movements' restatement rates; excluded {restate_excluded}")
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
