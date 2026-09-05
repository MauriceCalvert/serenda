# lawcheck: M008 an analysis/reporting CLI -- the mine plus the per-movement reproduction of the
# design's own section 2.1 table, read as one report; cutting it at a statement count would
# separate the numbers from the census that explains them.

"""Mine the canon RHYTHM grammar from the canonical corpus (canon_breathing_solution.md section 2).

    python tools/mine_canon_rhythm.py [--db corpus/canonical.db] [--out <path>]

The design's complaint had no band: *"fourteen bars without a rest, without a long note"* is a
judgement until Bach's own canons say how long he holds and how often he breathes. This is that
measurement, committed as data the composer DRAWS from (A003/D018 -- never a constant).

**The population is every canon movement of two or three actuators.** Two actuators is a bare
canonic pair; three is the accompanied canon (the pair plus a free bass), the texture the
`_accompanied` genres model. Which actuator is the bass is ASSERTED by register, never assumed
from its ordinal (CLAUDE.md: ordinal is MIDI order).

It stages to `data/mined/_corpus/`, like `mine_peer_rhythm.py` and `mine_chord_quality.py`; the
consumer (`counterpoint.gesture_rhythm`) reads it live from there.

The run also prints, per movement, the numbers the design's section 2.1 table states, so the
Stage-0 gate -- *the harness reproduces section 2.1* -- is checked by reading the run.
"""
import json
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.device.canon_rhythm_types import VoiceRhythm                # noqa: E402
from analysis.device.extract_canon_rhythm_emit import emit                # noqa: E402
from analysis.device.extract_canon_rhythm_io import mine_slice_canon_rhythm   # noqa: E402
from analysis.device.extract_canon_rhythm_table import tables_by_class    # noqa: E402
from analysis.io.corpus_provenance import stamp_of, to_json               # noqa: E402

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/canon_rhythm.yaml"

# The population: every canon movement of two or three actuators. `genre` is the CORPUS's own
# label (canonical.db's column), a different namespace from data/genres (M010).
_POPULATION_QUERY: str = (
    "SELECT ID FROM vMovement WHERE genre = 'canon' AND actuators IN (2, 3) ORDER BY ID")


def _report_movements(voices: list[VoiceRhythm]) -> None:
    """Per movement and voice, the design's own section 2.1 row: base value, the long-value
    shares, the longest held interval and the rest share. Reading these IS the Stage-0 gate."""
    print("  movement ord role      base   >=1/4  >=1/2  longest  rest")
    for v in sorted(voices, key=lambda x: (x.movement, x.ordinal)):
        ge_q = sum(1 for d in v.iois if d >= Fraction(1, 4)) / len(v.iois)
        ge_m = sum(1 for d in v.iois if d >= Fraction(1, 2)) / len(v.iois)
        base = max(sorted(set(v.iois)), key=lambda d: v.iois.count(d))
        print(f"  {v.movement:>8} {v.ordinal:>3} {v.role:<9} {str(base):<6} "
              f"{ge_q:.3f}  {ge_m:.3f}  {str(v.longest_ioi):<8} {v.rest_share:.3f}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main "
        f"checkout only (CLAUDE.md); run this mine with --db pointing at it.")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    movements = [int(r[0]) for r in conn.execute(_POPULATION_QUERY)]
    assert movements, f"{db}: no 2- or 3-actuator canon movement to mine the canon rhythm from"
    voices, excluded = mine_slice_canon_rhythm(conn, movements)
    tables = tables_by_class(voices)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(tables, stamp_json=stamp_json, movements=len(movements),
                        population=_POPULATION_QUERY, excluded=excluded), encoding="utf-8")
    print(f"{out}: {len(movements)} movements, {len(voices)} voices, {len(tables)} metre classes")
    for mid, reason in sorted(excluded.items()):
        print(f"  EXCLUDED: movement {mid} -- {reason}")
    for cls in sorted(tables):
        for role in sorted(tables[cls]):
            t = tables[cls][role]
            minim, quarter, rest = t.two_bar_window
            print(f"  {cls}/{role}: {t.movements} movements, {t.voices} voices, 2-bar windows "
                  f"minim {minim:.3f} quarter {quarter:.3f} rest {rest:.3f}")
    _report_movements(voices)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
