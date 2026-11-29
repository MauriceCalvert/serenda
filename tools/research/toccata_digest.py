"""A bar-by-bar DIGEST of a keyboard movement, for a musical reading of its sections (docs/Tier3_Design/toccata.md S6p):
every part's attacks with their pitches and values, the chords and cadences stated, and the themes found. A VIEW,
nothing re-derived: a reader (or an agent) reads the music off it.

    .venv\\Scripts\\python.exe tools\\research\\toccata_digest.py --bwv 911 --ordinal 1 [--bars 5-33] [--out <file>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_digest.py --note <piece.note> [--trace <piece.trace>] [--out <file>]

One block a bar:

    b12 [4/4] key G minor | cad PAC G minor @3
      H: 1 G:minor  3 D:dom7
      T: a2 subject
      a0: 1 G5/16 1.25 F5/16 1.5 D#5/8 ...
      a2: 1 G2/2 ...

A BACH movement (`--bwv`, `--ordinal`), off the MAIN checkout's `corpus/canonical.db`:
- `aN` is the actuator's ordinal: MIDI order, NOT register (CLAUDE.md). Its attacks are `beat pitch/value`: the beat
  in quarters from the bar's start (1-based), the pitch spelt sharp (internal default), the value the MIDI gate rounded
  to the nearest plain or dotted note (`/8.` a dotted eighth). A gate is a played length, often shorter than the
  written one (CLAUDE.md), so a value is how long the key is held, not the notation.
- `H:` the `tHarmony` chords that start in the bar: beat, root, quality (the corpus's own reading).
- `key` the `tKeyArea` the bar lies in; `cad` the `tCadence` rows stated at the bar; `T:` the `tTheme` rows starting in
  the bar, the actuator and its role (`texture` where the row names none).

One of OURS (`--note`, a 4/4 `.note`, offsets and values in whole notes), so it is read with the same eyes: `aN` is the
`.note` track, the value the written one, and `H:` the plan's own harmony (`L2h Harmony bar B[+f] KEY NUMERAL ...` in
its `--trace`); there is no key area, cadence or theme row.

Exit 0 always: a view.
"""

import argparse
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_reader import pitch_name
from common.constants import PITCH_CLASS_NAMES
from main_corpus import CANONICAL_DB

_DB: Path = CANONICAL_DB             # the main checkout's, from any worktree (tools/research/main_corpus.py)
_GRID: int = 64              # a stated onset is placed on the 64th grid
# The note values a length is rounded to, in quarters: whole to 64th, each plain and dotted.
_VALUES: tuple[tuple[Fraction, str], ...] = tuple(
    (Fraction(4, d) * m, f"{d}{'.' if m != 1 else ''}") for d in (1, 2, 4, 8, 16, 32, 64)
    for m in (Fraction(1), Fraction(3, 2)))

# Text keyed by bar: a header's suffixes, a bar's H and T rows, or the tokens that build them.
Rows = dict[int, list[str]]


def _value(quarters: Fraction) -> str:
    """The plain or dotted note value nearest *quarters* (module docstring)."""
    return min(_VALUES, key=lambda v: abs(v[0] - quarters))[1]


def _render(title: str, metre: str, bars: range, head: Rows, rows: Rows,
            attacks: list[tuple[int, int, str]]) -> str:
    """One block a bar (module docstring): its header with *head*'s suffix, its *rows*, then each part's attacks."""
    out: list[str] = [title]
    for b in bars:
        out.append(f"b{b} [{metre}]" + "".join(head.get(b, [])))
        out.extend(rows.get(b, []))
        parts: dict[int, list[str]] = {}
        for _bar, part, token in (x for x in attacks if x[0] == b):
            parts.setdefault(part, []).append(token)
        out.extend(f"  a{p}: " + " ".join(parts[p]) for p in sorted(parts))
    return "\n".join(out)


def _movement(db: sqlite3.Connection, bwv: str, ordinal: int) -> tuple[int, int, int, int, str]:
    row = db.execute("select ID, ppq, time_num, time_den, key from vMovement where catalog_number = ? and ordinal = ?",
                     (bwv, ordinal)).fetchone()
    assert row is not None, f"BWV {bwv} has no preferred movement {ordinal}: read vMovement for its ordinals"
    assert row[2] and row[3], f"BWV {bwv}/{ordinal} states no metre: the digest cannot place a chord in a bar"
    return row


def digest(db: sqlite3.Connection, bwv: str, ordinal: int, bars: str | None) -> str:
    """The digest of BWV *bwv*'s movement *ordinal*, its bars *bars* (`lo-hi`) or all (module docstring)."""
    mid, ppq, num, den, key = _movement(db, bwv, ordinal)
    bar_q: Fraction = Fraction(4 * num, den)
    q = lambda sql: db.execute(sql, (mid,)).fetchall()  # noqa: E731 -- one movement's rows, six times
    last: int = q("select max(bar) from vNoteStrict where movement = ?")[0][0]
    lo, hi = (int(x) for x in bars.split("-")) if bars else (1, last)
    bar_of = lambda quarters: int(Fraction(quarters).limit_denominator(_GRID) // bar_q) + 1  # noqa: E731
    beat_in = lambda quarters: f"{float(Fraction(quarters).limit_denominator(_GRID) % bar_q) + 1:g}"  # noqa: E731
    acts = dict(q("select ID, ordinal from tActuator where movement = ?"))
    areas = q("select bar_lo, bar_hi, key from vKeyArea where movement = ?")
    head: Rows = {b: [f" key {next((k for a, z, k in areas if a <= b <= z), '-')}"] for b in range(lo, hi + 1)}
    for b, onset, kind, ckey in q("select bar, onset, type, key from vCadence where movement = ? order by onset"):
        head.setdefault(b, []).append(f" | cad {kind} {ckey} @{beat_in(onset * 4)}")
    chords: Rows = {}
    for onset, root, quality in q("select onset, root_pc, quality from vHarmony where movement = ? order by onset"):
        chords.setdefault(bar_of(onset), []).append(f"{beat_in(onset)} {PITCH_CLASS_NAMES[root]}:{quality}")
    themes: Rows = {}
    for off, act, role in q("select off_lo, actuator, role from vTheme where movement = ? order by off_lo"):
        themes.setdefault(bar_of(off * 4), []).append(f"{'a' + str(acts[act]) if act is not None else 'texture'} {role}")
    rows: Rows = {b: ([f"  H: {'  '.join(chords[b])}"] if b in chords else [])
                  + ([f"  T: {', '.join(themes[b])}"] if b in themes else []) for b in range(lo, hi + 1)}
    attacks = [(b, a, f"{beat:g} {pitch_name(m)}/{_value(Fraction(gate, ppq))}") for b, beat, a, m, gate in db.execute(
        "select bar, beat, actuator_ordinal, midiNote, release_tick - onset_tick from vNoteStrict where movement = ? "
        "order by onset_tick, midiNote desc", (mid,))]
    metres = q("select * from tMovementMetre where movement = ?")
    title = (f"BWV {bwv}/{ordinal}, {key}, {num}/{den}, bars {lo}-{hi}"
             + (f" (METRE CHANGES: {len(metres)} tMovementMetre rows; H/T placed as {num}/{den})" if metres else ""))
    return _render(title, f"{num}/{den}", range(lo, hi + 1), head, rows, attacks)


def digest_note(note: Path, trace: Path | None) -> str:
    """The digest of one of OUR 4/4 pieces, its plan's harmony from *trace* (module docstring)."""
    notes = [r.split(",") for r in note.read_text(encoding="ascii").splitlines()[1:]]
    chords: Rows = {}
    for words in (line.split() for line in (trace.read_text(encoding="utf-8").splitlines() if trace else [])
                  if line.startswith("L2h Harmony bar ")):
        at = words[3].split("+")
        if len(words) >= 6 and at[0].isdigit():
            chords.setdefault(int(at[0]), []).append(
                f"{float(Fraction(at[1] if len(at) > 1 else 0) * 4 + 1):g} {words[4]}:{words[5]}")
    attacks = [(int(bar), int(track), f"{float((Fraction(off) - int(bar) + 1) * 4 + 1):g} {pitch_name(int(midi))}/"
                f"{_value(Fraction(value) * 4)}") for off, midi, value, track, bar, _beat, _pitch in notes]
    last = max(b for b, _t, _x in attacks)
    return _render(f"{note.name}, 4/4, bars 1-{last} (ours)", "4/4", range(1, last + 1), {},
                   {b: [f"  H: {'  '.join(c)}"] for b, c in chords.items()}, attacks)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", type=Path, default=_DB)
    p.add_argument("--bwv", default=None)
    p.add_argument("--ordinal", type=int, default=None)
    p.add_argument("--bars", default=None, help="lo-hi, default the whole movement")
    p.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 pieces instead of a Bach movement")
    p.add_argument("--trace", type=Path, default=None, help="its .trace, for the plan's harmony")
    p.add_argument("--out", type=Path, default=None)
    a = p.parse_args()
    assert (a.note is None) != (a.bwv is None), "name a Bach movement (--bwv and --ordinal) or one of ours (--note)"
    assert a.note is not None or a.ordinal is not None, "--bwv needs --ordinal"
    text = digest_note(a.note, a.trace) if a.note is not None else digest(
        sqlite3.connect(f"file:{a.db.as_posix()}?mode=ro", uri=True), a.bwv, a.ordinal, a.bars)
    sys.stdout.write(text + "\n" if a.out is None else "")
    if a.out is not None:
        a.out.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
