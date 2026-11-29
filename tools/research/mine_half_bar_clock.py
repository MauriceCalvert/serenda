# lawcheck: M008 an analysis/reporting CLI -- one bar reading plus the per-metre clock, the hold
# correlate, the two move tables and the figure-at-change census, read as one report; cutting it at
# a statement count would separate the numbers from the reading that defines them.

"""Measure the prelude's HALF-BAR HARMONIC CLOCK (prelude break plan step B3, 2026-09-16).

    python tools/research/mine_half_bar_clock.py [--db corpus/canonical.db] [--slice preludes]

Break-plan step B3 moves the harmony inside the bar. Three questions had to be settled from the
corpus before any design (prelude_break_plan.md S5.3 B3), and this is the measurement that settles
them, over the members of the slice's own break grammar (`data/mined/<slice>/break_grammar.yaml`,
which names each member's two-voice contract):

  1. what a "half bar" is in each composable metre -- where a bar's second chord lands, and how
     often a bar keeps ONE chord;
  2. WHICH bars keep one chord -- the one structural correlate found, the root falling a fifth
     into the next downbeat (the dominant held into its resolution);
  3. how the running figure meets the change -- whether the statement RE-SEATS on the new chord
     at the change or runs through it.

and it emits the two move tables the planner's second-chord draw reads (the within-bar move and
the move from the second chord into the next downbeat) to `data/mined/_corpus/half_bar_clock.yaml`,
beside `chord_quality.yaml` -- the same prelude population, read by `planner.half_bar_clock`.

**The bar reading.** Each notated beat of a bar takes the root of the `tHarmony` row covering it;
a bar with a beat no row covers is UNNAMED and skipped (the identifier withholds low-confidence
windows, and the compound metres are the worst named -- recorded per metre, not hidden). Then a
single-beat chord between two equal roots is collapsed into them: a running figure's neighbour
tone reads as a one-beat chord at beat resolution (BWV 847 bar 2 alternates F minor and D
diminished every quarter), and counting it as a harmony would count the figure. A bar's chords are
the maximal runs of equal roots left: ONE, TWO, or THREE+.

**The figure reading (4/4, the change on beat 3).** The running voice is the actuator with more
onsets in the bar (a tie is skipped). At the change: is the first running note at or after it a
tone of the NEW chord; do the two half-bars share a rhythm; given a shared rhythm, do they share
a contour (interval signs) and the exact intervals. The control is the one-chord bars read at the
same beat.

Exit code 0 always: this is a measurement, not a gate.
"""

import argparse
import bisect
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import (from_json, require_current_interpret, stamp_of,
                                            to_json)

_DEFAULT_DB: str = "corpus/canonical.db"
_MINED_ROOT: Path = Path("data/mined")
_OUT_NAME: str = "half_bar_clock.yaml"
# tHarmony onsets and spans are whole-note floats on the corpus's quantised grid; this rounds them
# back onto it (the canonical quantise grid is far coarser than 1/96).
_GRID: int = 96
# The simple duple metres whose midpoint is a notated beat and whose rows are well named -- the
# population of the two move tables and the hold correlate. Compound metres are named too poorly
# (6/8 14% of bars) to carry a table; triple metres have no half bar to split at.
_DUPLE: tuple[str, ...] = ("4/4", "2/4", "2/2")
# The metres the prelude composes in, reported whatever their naming.
_REPORTED: tuple[str, ...] = ("4/4", "2/4", "2/2", "6/8", "12/8", "3/4", "3/8", "9/8")
# The one figure census: 4/4 bars whose single change lands on beat 3 (index 2 of the quarters).
_FIGURE_METRE: str = "4/4"
_FIGURE_CHANGE_BEAT: int = 2
_QUALITY_OFFSETS: dict[str, tuple[int, ...]] = {
    "major": (0, 4, 7), "minor": (0, 3, 7), "diminished": (0, 3, 6), "dim7": (0, 3, 6, 9),
    "dom7": (0, 4, 7, 10), "major7": (0, 4, 7, 11), "minor7": (0, 3, 7, 10),
    "halfdim7": (0, 3, 6, 10),
}
_CONTRACTS: tuple[str, ...] = ("swap_dialogue", "interlocked_bass_engine", "slow_bass",
                               "fixed_leaping_bass")


def _q(value: float) -> Fraction:
    return Fraction(value).limit_denominator(_GRID)


def _fold(semitones: int) -> int:
    """A pitch-class interval folded into [-5, +6] -- the harmonic grammar's convention, so +5 is
    the root falling a fifth (rising a fourth)."""
    return ((semitones + 5) % 12) - 5  # lawcheck: L028 every term is semitones -- one unit, a fold


def _members(conn: sqlite3.Connection, db: str, slice_name: str) -> list[tuple[str, int, str]]:
    """`(label, movement, contract)` for every member of the slice's break grammar, its corpus
    stamp checked against `db` FIRST.

    The stamp check is not ceremony. These are raw movement ids, read out of another artefact
    and joined straight against the corpus; ids are assigned by the build, so a break grammar
    staged against an earlier generation addresses DIFFERENT music through the same ids --
    present, not absent, so nothing downstream notices and `src/planner/half_bar_clock.py`
    reads the result LIVE at compose time. `analysis.io.mined_slice` enforces exactly this
    contract for a staged slice's own ids; a reader that skips it is a second, weaker
    authority (L017, #0523).
    """
    path: Path = _MINED_ROOT / slice_name / "break_grammar.yaml"
    assert path.is_file(), (
        f"{path} not found: the half-bar clock is measured over the members of the slice's own "
        f"break grammar, which names each member's contract. Mine it first "
        f"(python tools/research/mine_prelude_break.py --slice {slice_name}).")
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    staged = from_json(raw.get("corpus"), source=str(path))
    live = stamp_of(conn, db)
    assert staged == live, (
        f"{path} was staged against a DIFFERENT corpus generation than {db}. "
        f"Break grammar: {staged.derivations}; db: {live.derivations}. "
        f"Its `movement:` ids therefore address different music. Re-mine the break grammar "
        f"first (python tools/research/mine_prelude_break.py --db {db} --slice {slice_name}); "
        f"artefacts are regenerated, never repointed")
    rows = raw.get("preludes")
    assert isinstance(rows, dict) and rows, f"{path}: no `preludes` member rows"
    out: list[tuple[str, int, str]] = []
    for label, row in rows.items():
        assert row.get("contract") in _CONTRACTS, (
            f"{path}: member {label} has contract {row.get('contract')!r}, not one of {_CONTRACTS}")
        out.append((str(label), int(row["movement"]), str(row["contract"])))
    return out


def _bar_roots(rows: list[tuple], onsets: list[Fraction], start: Fraction, num: int,
               beat: Fraction) -> "list[tuple[int, str]] | None":
    """Each notated beat's (root, quality), or None when any beat is unnamed."""
    out: list[tuple[int, str]] = []
    for k in range(num):
        t: Fraction = start + k * beat
        i: int = bisect.bisect_right(onsets, t) - 1
        if i < 0:
            return None
        onset, span, root, quality = rows[i]
        if t >= _q(onset) + _q(span):
            return None
        out.append((int(root), str(quality)))
    return out


def _collapse(roots: list[int]) -> list[int]:
    """A single-beat chord between two equal roots is the figure's neighbour, not a harmony."""
    out: list[int] = list(roots)
    for i in range(1, len(out) - 1):
        if out[i - 1] == out[i + 1] and out[i] != out[i - 1]:
            out[i] = out[i - 1]
    return out


def _changes(roots: list[int]) -> list[int]:
    """The beat indices at which a new chord starts (0 first)."""
    return [0] + [i for i in range(1, len(roots)) if roots[i] != roots[i - 1]]


def _figure_census(notes: list[tuple[int, int, Fraction]], start: Fraction, bar: Fraction,
                   new_chord: frozenset[int]) -> "dict[str, int] | None":
    """The running voice at the half bar of one 4/4 bar, or None when no voice runs."""
    per_voice: Counter = Counter(a for a, _m, _o in notes)
    if len(per_voice) < 2:
        return None
    (runner, n1), (_other, n2) = per_voice.most_common(2)
    if n1 == n2:
        return None
    run = sorted((o, m) for a, m, o in notes if a == runner)
    half: Fraction = start + bar / 2
    first = [(o, m) for o, m in run if o >= half]
    if not first:
        return None
    out: dict[str, int] = {"bars": 1, "first_note_in_new_chord": int(first[0][1] % 12 in new_chord)}
    h1 = [(o - start, m) for o, m in run if o < half]
    h2 = [(o - half, m) for o, m in first if o < start + bar]
    same_rhythm: bool = bool(h1) and [o for o, _m in h1] == [o for o, _m in h2]
    out["halves_same_rhythm"] = int(same_rhythm)
    if same_rhythm and len(h1) >= 2:
        i1 = [h1[k + 1][1] - h1[k][1] for k in range(len(h1) - 1)]
        i2 = [h2[k + 1][1] - h2[k][1] for k in range(len(h2) - 1)]
        out["rhythm_pairs"] = 1
        out["same_contour"] = int([(v > 0) - (v < 0) for v in i1] == [(v > 0) - (v < 0) for v in i2])
        out["same_intervals"] = int(i1 == i2)
    return out


def _measure(conn: sqlite3.Connection, members: list[tuple[str, int, str]]) -> dict:
    """Every count the report and the artefact carry, keyed by population then metre."""
    changed = {int(r[0]) for r in conn.execute("SELECT DISTINCT movement FROM tMovementMetre")}
    clock = defaultdict(lambda: defaultdict(Counter))
    second_beat = defaultdict(lambda: defaultdict(Counter))
    hold = defaultdict(lambda: defaultdict(Counter))
    within = defaultdict(Counter)
    landing = defaultdict(Counter)
    figure = defaultdict(lambda: defaultdict(Counter))
    per_piece: dict[str, dict] = {}
    skipped: Counter = Counter()
    for label, mv, contract in members:
        if mv in changed:
            skipped["metre_changes_inside_the_movement"] += 1
            continue
        num, den = (int(v) for v in conn.execute(
            "SELECT time_num, time_den FROM tMovement WHERE ID = ?", (mv,)).fetchone())
        metre: str = f"{num}/{den}"
        bar: Fraction = Fraction(num, den)
        beat: Fraction = Fraction(1, den)
        rows = conn.execute("SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? "
                            "ORDER BY onset", (mv,)).fetchall()
        notes = conn.execute("SELECT actuator, midiNote, Offset FROM vNoteStrict WHERE movement = ? "
                             "ORDER BY Offset", (mv,)).fetchall()
        if not rows or not notes:
            skipped["no_harmony_or_notes"] += 1
            continue
        onsets: list[Fraction] = [_q(r[0]) for r in rows]
        by_bar: dict[int, list] = defaultdict(list)
        for actuator, midi, offset in notes:
            by_bar[int(_q(offset) / bar)].append((int(actuator), int(midi), _q(offset)))
        nbars: int = max(by_bar) + 1
        readings: dict[int, tuple[list[int], list[tuple[int, str]]]] = {}
        for b in range(nbars):
            named = _bar_roots(rows, onsets, b * bar, num, beat)
            for pop in ("all", contract):
                clock[pop][metre]["bars"] += 1
            if named is None:
                continue
            readings[b] = (_collapse([r for r, _q2 in named]), named)
        piece = Counter()
        for b, (roots, named) in readings.items():
            changes: list[int] = _changes(roots)
            kind: str = ("one", "two", "three_plus")[min(len(changes), 3) - 1]
            piece[kind] += 1
            for pop in ("all", contract):
                clock[pop][metre]["named"] += 1
                clock[pop][metre][kind] += 1
                if kind == "two":
                    second_beat[pop][metre][changes[1] + 1] += 1
            nxt = readings.get(b + 1)
            if metre in _DUPLE and nxt is not None:
                x, z = roots[0], nxt[0][0]
                falls: str = "falling_fifth" if _fold(z - x) == 5 else "other"
                for pop in ("all", contract):
                    hold[pop][falls]["bars"] += 1
                    hold[pop][falls]["one"] += kind == "one"
                    # The move tables read only the bars whose one change lands ON the half bar --
                    # the slot the planner draws. A last-beat approach chord is a different event.
                    if kind == "two" and changes[1] == num // 2:
                        y: int = roots[changes[1]]
                        within[pop][_fold(y - x)] += 1
                        landing[pop][_fold(z - y)] += 1
            if metre == _FIGURE_METRE and kind in ("one", "two"):
                if kind == "two" and changes[1] != _FIGURE_CHANGE_BEAT:
                    continue
                root, quality = named[_FIGURE_CHANGE_BEAT]
                census = _figure_census(by_bar[b], b * bar, bar, frozenset(
                    (root + o) % 12 for o in _QUALITY_OFFSETS[quality]))
                if census is not None:
                    for pop in ("all", contract):
                        figure[pop][kind].update(census)
        named_bars: int = sum(piece.values())
        if named_bars:
            per_piece[label] = {"movement": mv, "metre": metre, "contract": contract,
                                "named_bars": named_bars, "one": round(piece["one"] / named_bars, 2)}
    return {"clock": clock, "second_beat": second_beat, "hold": hold, "within": within,
            "landing": landing, "figure": figure, "per_piece": per_piece, "skipped": skipped}


def _share(part: int, whole: int) -> float:
    return round(part / whole, 3) if whole else 0.0


def _population_block(m: dict, pop: str) -> dict:
    clock_out: dict = {}
    for metre in _REPORTED:
        c = m["clock"][pop].get(metre)
        if not c or not c["named"]:
            continue
        clock_out[metre] = {
            "bars": c["bars"], "named": c["named"], "named_share": _share(c["named"], c["bars"]),
            "one": _share(c["one"], c["named"]), "two": _share(c["two"], c["named"]),
            "three_plus": _share(c["three_plus"], c["named"]),
            "second_chord_beat": dict(sorted(m["second_beat"][pop][metre].items())),
        }
    hold_out: dict = {k: {"bars": v["bars"], "one": _share(v["one"], v["bars"])}
                      for k, v in sorted(m["hold"][pop].items())}
    fig_out: dict = {}
    for kind, c in sorted(m["figure"][pop].items()):
        pairs: int = c["rhythm_pairs"]
        fig_out[kind] = {
            "bars": c["bars"],
            "first_note_in_chord_at_half": _share(c["first_note_in_new_chord"], c["bars"]),
            "halves_same_rhythm": _share(c["halves_same_rhythm"], c["bars"]),
            "same_contour_given_rhythm": _share(c["same_contour"], pairs),
            "same_intervals_given_rhythm": _share(c["same_intervals"], pairs),
            "rhythm_pairs": pairs,
        }
    return {"clock": clock_out, "hold": hold_out,
            "within_bar": dict(sorted(m["within"][pop].items())),
            "landing": dict(sorted(m["landing"][pop].items())),
            "figure_at_half": fig_out}


def _emit(*, m: dict, stamp_json: str, slice_name: str, members: int) -> str:
    head: str = (
        f"# The HALF-BAR HARMONIC CLOCK of the {slice_name} slice (prelude break plan step B3), mined\n"
        "# by tools/research/mine_half_bar_clock.py over the members of break_grammar.yaml. A bar's chords are the\n"
        "# runs of equal roots over its notated beats (tHarmony), a single-beat chord between two equal\n"
        "# roots collapsed as the figure's neighbour; a bar with an unnamed beat is skipped.\n"
        "#\n"
        "# clock: per metre, the share of NAMED bars carrying one / two / three+ chords, and in the\n"
        "#   two-chord bars the 1-based beat the second chord lands on.\n"
        "# hold: simple duple metres, the one-chord share of bars whose root FALLS A FIFTH into the next\n"
        "#   downbeat (the dominant held into its resolution) against every other bar.\n"
        "# within_bar / landing: simple duple two-chord bars whose change lands ON the half bar, the\n"
        "#   signed fold ([-5, +6], +5 = the root falling a fifth) of the change X->Y and of the second\n"
        "#   chord into the next downbeat Y->Z.\n"
        "#   The planner's second-chord draw reads these counts (`all`).\n"
        "# figure_at_half: 4/4 bars changing on beat 3 (`two`) and the one-chord control (`one`), the\n"
        "#   running voice at the half bar.\n"
        "# Regenerable: python tools/research/mine_half_bar_clock.py --slice " + slice_name + "\n")
    body: dict = {
        "meta": {"corpus": json.loads(stamp_json), "slice": slice_name, "members": members,
                 "skipped": dict(m["skipped"]), "duple_metres": list(_DUPLE)},
        "all": _population_block(m, "all"),
        "swap_dialogue": _population_block(m, "swap_dialogue"),
        "per_piece": m["per_piece"],
    }
    return head + yaml.safe_dump(body, sort_keys=False, default_flow_style=None, width=100)


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=Path(_DEFAULT_DB))
    ap.add_argument("--slice", default="preludes")
    args = ap.parse_args(argv)
    assert args.db.is_file(), (
        f"corpus DB not found: {args.db}. The canonical corpus is gitignored and lives in the "
        f"main checkout only (CLAUDE.md); run this measurement with --db pointing at it.")
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    require_current_interpret(conn, str(args.db))
    members = _members(conn, args.db.name, args.slice)
    m = _measure(conn, members)
    stamp_json: str = json.dumps(to_json(stamp_of(conn, args.db.name)))
    conn.close()
    out: Path = _MINED_ROOT / "_corpus" / _OUT_NAME
    out.write_text(_emit(m=m, stamp_json=stamp_json, slice_name=args.slice, members=len(members)),
                   encoding="utf-8")
    for pop in ("all", "swap_dialogue"):
        block = _population_block(m, pop)
        print(f"\n== {pop}")
        for metre, c in block["clock"].items():
            print(f"  {metre:5s} named {c['named']:4d}/{c['bars']:4d}  one {c['one']:.3f}  two {c['two']:.3f}"
                  f"  three+ {c['three_plus']:.3f}  second chord on beat {c['second_chord_beat']}")
        print(f"  hold {block['hold']}")
        print(f"  figure {block['figure_at_half']}")
    print(f"\n{out}: {len(members)} members")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
