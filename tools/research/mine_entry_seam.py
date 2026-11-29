# lawcheck: M008 a measurement script -- one function per statistic, read-then-report
"""Mine a slice's ENTRY SEAMS: how each voice crosses from an episode into the next entry.

    python tools/research/mine_entry_seam.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/entry_seam.yaml`: at every join where a corpus `tTheme` episode row
ends and an entry row begins, each voice's move from its last note into its first note of the
entry, classed by the entry-seam law's own classifier (`counterpoint.entry_seam_law.join_move`),
and whether two voices attacking together at the join move by parallel perfects. The law is
fingerprints W1 S4.7c's (*The entry seam*); this is its measurement.

Population: every join of the slice's movements, in the corpus's two entry confidences
(`analysis.form.entry_population`: `exact` is the head, the answer, a ritornello and an exact
subject restatement; `all` adds the contour restatements). KIND: a join is `sequential` when the
episode's last bar lies inside a detected sequence run (the DETECT pass's own floor), else
`free`. Core: `src/analysis/form/entry_seam_read.py`. Reads, never writes, the corpus (mode=ro).

A010: argv is read out here through `analysis.io.tool_args`. Both flags are REQUIRED (L021).
"""
import os
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.discovery_io import load_decorated
from analysis.form.beat_grid import as_fraction
from analysis.form.entry_population import POPULATION_ROLES, bar_of, entries_from_rows
from analysis.form.entry_seam_read import JoinRead, read_join
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping, render_scalar
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import METRE_REFUSALS, mean_midi, metre_or_refusal, voice_rows
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from counterpoint.entry_seam_law import LAWFUL_MOVES, MOVE_CLASSES
from theory.metre import bar_length

_OUT_NAME: str = "entry_seam.yaml"
_USAGE: str = "python tools/research/mine_entry_seam.py --db <canonical.db> --slice <name>"
_THEME_SQL = ("SELECT off_lo, off_hi, actuator, role, confidence FROM tTheme "
              "WHERE movement = ? ORDER BY off_lo")
_AREA_SQL = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"


def _serenda_key(corpus_key: str) -> str:
    """`A minor` -> `Am`, `A# major` -> `A#`: the corpus's key name as a serenda key string."""
    tonic, mode = corpus_key.split()
    assert mode in ("major", "minor"), f"corpus key {corpus_key!r} names no mode"
    return tonic + ("m" if mode == "minor" else "")


def _key_at(areas: list[tuple[int, int, str]], bar: Fraction):
    """The key the corpus states at an onset: the `tKeyArea` row holding its bar. Key areas tile
    every movement from bar 1 (the chord layer `tHarmony` does not: it leaves unlabelled windows),
    so the spelling reads the one statement that covers every note."""
    def key_at(onset: Fraction) -> str:
        at: int = bar_of(off_lo=onset, bar_length=bar)
        held = [key for lo, hi, key in areas if lo <= at <= hi]
        assert len(held) == 1, (f"bar {at} lies in {len(held)} key areas; tKeyArea tiles each "
                                f"movement exactly once, so this is a corpus fault")
        return held[0]
    return key_at


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int],
              runs: tuple[tuple[int, int, int], ...]) -> list[dict]:
    """Every join of one movement, read."""
    bar: Fraction = bar_length(metre=metre)
    rows = conn.execute(_THEME_SQL, (movement,)).fetchall()
    entries = {e.off_lo: e for e in entries_from_rows(
        rows=[(lo, a, role, c) for lo, _hi, a, role, c in rows if role in POPULATION_ROLES],
        runs=runs, bar_length=bar)}
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: -mean_midi(voices[label]))
    key_at = _key_at([(lo, hi, _serenda_key(k)) for lo, hi, k
                      in conn.execute(_AREA_SQL, (movement,))], bar)
    out: list[dict] = []
    for _lo, hi, _a, role, _c in rows:
        join: Fraction = as_fraction(hi)
        if role != "episode" or join not in entries:
            continue
        entering = frozenset(labels.index(str(a)) for lo, _h, a, r, _c in rows
                             if r in POPULATION_ROLES and as_fraction(lo) == join)
        last_bar: int = bar_of(off_lo=join - bar / 16, bar_length=bar)
        out.append({"read": read_join(voices=[voices[label] for label in labels],
                                      entering=entering, join=join, key_at=key_at),
                    "bar": bar_of(off_lo=join, bar_length=bar),
                    "at": join - (bar_of(off_lo=join, bar_length=bar) - 1) * bar,
                    "exact": entries[join].exact,
                    "sequential": any(first <= last_bar < first + length
                                      for first, length, _s in runs)})
    return out


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice and every join of its movements."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    per_work: dict[str, list[dict]] = {}
    refused: list[list[str]] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        if isinstance(metre, str):
            assert metre in METRE_REFUSALS, f"{work}: unknown metre refusal {metre!r}"
            refused.append([work, metre])
            continue
        piece = decorated[movement]
        runs = flat_runs(sequence_runs(piece, body_bars(piece), min_bars=SEQ_MIN_BARS))
        per_work[work] = _movement(conn, movement=movement, metre=metre, runs=runs)
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "refused": refused,
            "slice_name": slice_name, "n_works": len(by_work)}


def _tally(joins: list[dict]) -> dict:
    """Moves by the voice's part in the entry and by class, the law's n/n, the pairs."""
    reads: list[JoinRead] = [j["read"] for j in joins]
    moves = [(v.enters, v.move) for r in reads for v in r.voices]
    return {
        "joins": len(reads),
        "entering": dict(Counter(m for e, m in moves if e).most_common()),
        "other": dict(Counter(m for e, m in moves if not e).most_common()),
        "lawful": [sum(1 for _e, m in moves if m in LAWFUL_MOVES), len(moves)],
        "parallel_pairs": [sum(r.parallel_pairs for r in reads),
                           sum(r.attacking_pairs for r in reads)],
    }


def _pooled(per_work: dict[str, list[dict]]) -> dict:
    """Both populations, and the exact one by kind."""
    joins: list[dict] = [j for rows in per_work.values() for j in rows]
    assert joins, "no join in this slice; the corpus states none, or the population is wrong"
    exact = [j for j in joins if j["exact"]]
    return {"all": _tally(joins), "exact": _tally(exact),
            "exact_sequential": _tally([j for j in exact if j["sequential"]]),
            "exact_free": _tally([j for j in exact if not j["sequential"]])}


def _row(work: str, j: dict) -> dict:
    """One join as a flow row: where, which population and kind, and every voice top first."""
    return {"work": work, "bar": j["bar"], "at": j["at"], "exact": j["exact"],
            "sequential": j["sequential"],
            "voices": [[v.rank, v.enters, v.last, v.first, v.second, v.move]
                       for v in j["read"].voices],
            "pairs": [j["read"].parallel_pairs, j["read"].attacking_pairs]}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict[str, list[dict]] = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Every ENTRY SEAM of the slice: where a tTheme episode row ends and an entry row",
            "begins, each voice's move from its last note into its first note of the entry,",
            "classed by counterpoint.entry_seam_law.join_move (the law's own classifier), and",
            "the pairs attacking together at the join that move there by parallel perfects.",
            "Core: src/analysis/form/entry_seam_read.py; the law: fingerprints_w1_form.md 4.7c.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "refused": len(result["refused"]),
                    "classes": list(MOVE_CLASSES), "lawful": sorted(LAWFUL_MOVES)},
        caveats=[
            "The joins are the corpus's own tTheme rows: an episode is the ABSENCE of the head "
            "from the whole texture, so a head restatement inside running figuration ends an "
            "episode too. `exact` is the stronger population (entry_population's rule).",
            "Both pitches of a move are spelled in the tKeyArea key of the arrival's bar, sharp-only "
            "(theory.grid_harmony.degree_of_pc), as the engine spells.",
            "`voices` rows are [rank (0 = top), enters, last, first, second, move]; `pairs` is "
            "[parallel, attacking together]. A voice holding across the join does not attack "
            "there, so its pair is not judged for parallels.",
            "`at` is the join's offset in its bar, in whole notes.",
        ])
    lines += ["refused:" + (" []" if not result["refused"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["refused"]]
    lines += ["pooled:"]
    lines += render_mapping(_pooled(per_work), indent=2)
    lines += ["per_work:"]
    for work, joins in per_work.items():
        lines += [f"  {render_scalar(work)}:" + (" []" if not joins else "")]
        lines += [f"    - {render_flow(_row(work, j))}" for j in joins]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(result['per_work'])} measured, {len(result['refused'])} refused")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
