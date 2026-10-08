# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements written as one
# artefact; cutting it at a statement count would scatter them away from the artefact they build.

"""Mine the SEQUENCE sections of Bach's keyboard toccatas into data/mined/toccata/seq.yaml (toccata.md S6q.2): one
`sequence` row per section that sequences bar for bar in a one-bar model with `_MIN_LINKS` links or more, every value
read by `tools/toccata_seq_study.py`'s own functions (A007), so the artefact and the study never read the corpus two
ways.

    .venv\\Scripts\\python.exe tools\\mine_toccata_sequences.py [--db <canonical.db>] [--out <yaml>]

A row (S6q.1 rules 2-7):

  work, metre, key    the movement's; a planner composing in another metre must not draw the row (S6d.2)
  bars                [first, last]: the section from its first bar to the last bar that reads as a LINK (below)
  start_degree        the first link's local tonic x, as a degree of the home key
  steps               the move from each link's x to the next, in degrees of the home key, signed by the semitone move
                      (a fourth down is -3, a fifth up +4): the path, taken whole by the planner
  groups              [layout, links] in order: PLAIN where the figure (the busiest line) is the highest part,
                      EXCHANGED where it is the lowest (the hands exchanged, 910/2 b67)
  models              per layout, the first linked bar of its first group: its local key and its LINES in register
                      order (highest first attack first), each `onsets` (fractions of the bar), `values` (each
                      attack's WRITTEN value: the largest valid duration inside its gap to the next attack -- Bach's
                      quarter then a 16th rest at the figure's head; a line's LAST attack has no next, so its value
                      is its gate, a played length shorter than the written one, rounded UP to a plain value, capped
                      at the bar's end: the quarters his inner lines end on) and
                      `notes`, one list an onset of [pos, raise]: the note's diatonic POSITION in the link's key
                      (`theory.harmony_scale.diatonic_pos_of_midi`, the key's natural scale) and `raise` 1 where the
                      pitch is the natural a semitone below, raised (#0360: E# is E raised). The figure's JOIN, its
                      attacks in the bar's last 16th, is counted, never stored: it is the next link's (rule 5).

A LINK is a bar whose first half spells one dominant seventh whole, x a fourth above its root, and whose second half
sounds x's third, minor or major (rule 3: V7 -> x); a bar sounding both thirds, or neither, is no link (910/2 b82, the
close). A section's row stops at the first bar that is no link. A section with fewer than `_MIN_LINKS` restating
bars, a model of fewer than `_MIN_LINES` parts (the fast music's two-part sequences: not this slice's, the four-part
Adagio's), or a layout with no linked bar, writes no row and says why. Exit code 0 always.
"""

import argparse
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from common.constants import PITCH_CLASS_NAMES_MIXED, VALID_DURATIONS
from theory.grid_harmony import degree_of_pc
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi, parse_key
from toccata_seq_study import _DB, SECTIONS, Bar, Part, Restatement, read_bars, restatements

_REPO: Path = Path(__file__).resolve().parents[1]
_OUT: Path = _REPO / "data" / "mined" / "toccata" / "seq.yaml"
_MIN_LINKS: int = 3
_MIN_LINES: int = 3                             # a model of fewer parts is the fast music's, not the Adagio's
_PCS: int = 12
_DEGREES: int = 7
_DOM7: tuple[int, ...] = (0, 4, 7, 10)          # a dominant seventh from its root
_FOURTH: int = 5                                # x lies a fourth above its dominant
_MINOR_THIRD, _MAJOR_THIRD = 3, 4
_JOIN_WINDOW: Fraction = Fraction(1, 16)        # the figure's attacks in the bar's last 16th are the join
_PLAIN, _EXCHANGED = "plain", "exchanged"


def _fraction(v: Fraction) -> str:
    return f"{v.numerator}/{v.denominator}"


def _key_name(pc: int, minor: bool) -> str:
    return PITCH_CLASS_NAMES_MIXED[pc % _PCS] + ("m" if minor else "")


def _home(key: str) -> str:
    """The movement's stored key ('F<sharp> minor', the sign U+266F) as the engine's ('F#m')."""
    root, mode = key.replace("\u266f", "#").replace("\u266d", "b").split()
    assert mode in ("major", "minor"), f"movement key {key!r}: neither major nor minor"
    return root + ("m" if mode == "minor" else "")


def _pcs(b: Bar, *, lo: Fraction, hi: Fraction) -> frozenset[int]:
    return frozenset(m % _PCS for p in b.parts.values() for o, s in zip(p.onsets, p.stacks) for m in s if lo <= o < hi)


def figure_part(b: Bar) -> int:
    """The part carrying the figure: the busiest line."""
    return max(b.parts, key=lambda a: len(b.parts[a].onsets))


def link_tonic(b: Bar, *, home: str) -> tuple[int, bool] | None:
    """The link's local tonic (pc, minor) read off the bar (module docstring), or None where the first half spells no
    dominant seventh whole (or more than one), or the second half sounds no one third of x."""
    half: Fraction = b.whole / 2
    first: frozenset[int] = _pcs(b, lo=Fraction(0), hi=half)
    roots: list[int] = [r for r in range(_PCS) if all((r + i) % _PCS in first for i in _DOM7)]
    if len(roots) != 1:
        return None
    x: int = (roots[0] + _FOURTH) % _PCS
    second: frozenset[int] = _pcs(b, lo=half, hi=b.whole - _JOIN_WINDOW)
    minor_third, major_third = (x + _MINOR_THIRD) % _PCS in second, (x + _MAJOR_THIRD) % _PCS in second
    return (x, minor_third) if minor_third != major_third else None


def _step(a: tuple[int, bool], b: tuple[int, bool], *, home: str) -> int:
    """The move from link *a*'s tonic to *b*'s in degrees of *home*, signed by the semitone move (module docstring)."""
    semis: int = (b[0] - a[0]) % _PCS
    semis = semis - _PCS if semis > _PCS // 2 else semis
    dd: int = (degree_of_pc(pc=b[0], key=home) - degree_of_pc(pc=a[0], key=home)) % _DEGREES
    if dd == 0:
        return 0
    return dd if semis > 0 else dd - _DEGREES


def _note(midi: int, *, root: int, scale: tuple[int, ...], where: str) -> list[int]:
    pos = diatonic_pos_of_midi(midi=midi, root_pc=root, scale=scale)
    if pos is not None:
        return [pos, 0]
    below = diatonic_pos_of_midi(midi=midi - 1, root_pc=root, scale=scale)
    assert below is not None, f"{where}: MIDI {midi} is neither a natural of the link's key nor a raised one"
    return [below, 1]


def _value(gate: Fraction, gap: Fraction, *, last: bool) -> Fraction:
    """The attack's written value (module docstring)."""
    fitting = [v for v in VALID_DURATIONS if v <= gap]
    assert fitting, f"a gap of {gap} holds no valid duration"
    if not last:
        return max(fitting)
    plain = [v for v in fitting if v.numerator == 1 and v >= gate]
    return min(plain) if plain else max(fitting)


def line_row(p: Part, *, x: tuple[int, bool], whole: Fraction, figure: bool, where: str) -> tuple[dict, int]:
    """One part's line in the model (module docstring) and the join attacks it dropped."""
    scale: tuple[int, ...] = MINOR_SCALE_ST if x[1] else MAJOR_SCALE_ST
    kept = [(o, s, g) for o, s, g in zip(p.onsets, p.stacks, p.gates) if not (figure and o >= whole - _JOIN_WINDOW)]
    gaps = [(kept[i + 1][0] if i + 1 < len(kept) else whole) - o for i, (o, _s, _g) in enumerate(kept)]
    row = {"onsets": [_fraction(o) for o, _s, _g in kept],
           "values": [_fraction(_value(g, gap, last=i + 1 == len(kept)))
                      for i, ((_o, _s, g), gap) in enumerate(zip(kept, gaps))],
           "notes": [[_note(m, root=x[0], scale=scale, where=f"{where} at {o}") for m in s] for o, s, _g in kept]}
    return row, len(p.onsets) - len(kept)


def model_row(b: Bar, *, x: tuple[int, bool], where: str) -> dict:
    """The model read off bar *b*: its key and its lines in register order (module docstring)."""
    fig: int = figure_part(b)
    order = sorted(b.parts, key=lambda a: -b.parts[a].pitches[0])
    lines, joins = [], 0
    for a in order:
        row, dropped = line_row(b.parts[a], x=x, whole=b.whole, figure=a == fig, where=f"{where} a{a}")
        lines.append(row)
        joins += dropped
    return {"bar": b.number, "key": _key_name(*x), "lines": lines, "join": joins}


def layout_of(b: Bar) -> str:
    fig: int = figure_part(b)
    lowest = min(b.parts, key=lambda a: b.parts[a].pitches[0])
    return _EXCHANGED if fig == lowest else _PLAIN


def _groups(layouts: list[str]) -> list[list]:
    out: list[list] = []
    for lay in layouts:
        if out and out[-1][0] == lay:
            out[-1][1] += 1
            continue
        out.append([lay, 1])
    return out


def section_row(db: sqlite3.Connection, bwv: str, ordinal: int, lo: int, hi: int) -> dict | str:
    """The section's row, or why it writes none (module docstring)."""
    bars, title = read_bars(db, bwv, ordinal, lo, hi)
    key: str = _home(title.split(", ")[1])
    metre: str = title.split(", ")[2]
    tonics: list[tuple[int, bool]] = []
    for b in bars:
        x = link_tonic(b, home=key)
        if x is None:
            break
        tonics.append(x)
    kept: list[Bar] = bars[:len(tonics)]
    rs: dict[int, Restatement] = restatements(kept)
    linked: set[int] = set(rs) | {r.of for r in rs.values()}
    if len(linked) < _MIN_LINKS:
        return f"{title} b{lo}-{hi}: {len(linked)} linked bars among the {len(kept)} that read as V7 -> x links"
    layouts: list[str] = [layout_of(b) for b in kept]
    models: dict[str, dict] = {}
    for b, lay, x in zip(kept, layouts, tonics):
        if lay not in models and b.number in linked:
            models[lay] = model_row(b, x=x, where=f"{title} b{b.number}")
    missing = [g for g, _n in _groups(layouts) if g not in models]
    if missing:
        return f"{title} b{lo}-{hi}: the {missing[0]} layout has no linked bar to read a model from"
    thin = [lay for lay, m in models.items() if len(m["lines"]) < _MIN_LINES]
    if thin:
        return f"{title} b{lo}-{hi}: the {thin[0]} model has {len(models[thin[0]]['lines'])} parts, the fast music's"
    return {"work": f"BWV {bwv}/{ordinal}", "metre": metre, "key": key, "bars": [lo, kept[-1].number],
            "start_degree": degree_of_pc(pc=tonics[0][0], key=key),
            "steps": [_step(a, b, home=key) for a, b in zip(tonics, tonics[1:])],
            "groups": _groups(layouts), "models": models}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--out", type=Path, default=_OUT, help="the artefact to write")
    args = parser.parse_args()
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    rows: list[dict] = []
    for bwv, ordinal, lo, hi, _what in SECTIONS:
        row = section_row(db, bwv, ordinal, lo, hi)
        if isinstance(row, str):
            print(f"skipped: {row}")
            continue
        rows.append(row)
        print(f"row: {row['work']} b{row['bars'][0]}-{row['bars'][1]} {row['metre']} {row['key']}: start {row['start_degree']}, "
              f"steps {row['steps']}, groups {row['groups']}, models {sorted(row['models'])}")
    assert rows, "no section sequences bar for bar: the study's SECTIONS or the corpus changed"
    doc = {"corpus_stamp": to_json(stamp_of(db, str(args.db))), "schema": "witnesses", "slice": "toccata_sequences",
           "tool": "tools/mine_toccata_sequences.py", "sequence": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110), encoding="utf-8")
    print(f"wrote {args.out}: {len(rows)} sequence rows")


if __name__ == "__main__":
    main()
