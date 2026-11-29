# lawcheck: M008 a reporting tool: the census and the scan are flat lists of single-purpose measurements
r"""Same-voice chords in composed `.note` files: the CENSUS of every co-onset same-track group per genre, and the
SCAN of a gripping piece (docs/Tier3_Design/scarlatti_grips/design.md S8.2 step B0a, S11.4 item 3).

    .venv\Scripts\python.exe tools\research\grip_scan.py census <root>
    .venv\Scripts\python.exe tools\research\grip_scan.py scan <folder> [--table <grip_plan.yaml>]

A GROUP is two or more rows of one track at one offset. Its LINE is the row the piece's `<stem>.lines` names
(`offset,track,midi`, design S7.1), else its lowest; its MEMBERS are the rest. Both are read the one way the engine
reads them (L017): the rows through `check_piece_cli.load_note_csv` (which decodes the sidecar with
`output.note_lines.mark_lines`), the line and members through `theory.voice_line.voice_lines` / `voice_members`.

`census`: per genre (each piece's `.brief`), over every `.note` under the root: the pieces, the pieces with a group,
the groups by size, the groups whose one-track span exceeds 12 semitones (by span), the groups with a RAISED member
(a member pitch class outside the home key's diatonic scale -- natural minor in minor -- a semitone above one inside
it: chromatic against the home signature, the census's proxy for a raise the checker will judge once it reads
members), and OCTAVE SPLITS (two pitches of one group on one letter, by the `.note`'s sharp-default naming, in
different octaves with different pitch classes: G#3 against G2, an octave doubling spelled apart).

`scan`: every S11.4 item-3 fault of a two-track gripping piece: a group off the eligible grid, on a line note shorter
than the eligible value, or in a bar outside every body span (the trace's `L2s surface bars a-b`); an upper-track
member at or above its line, or a lower-track member at or below it; a group its hand cannot hold (the harpsichord
hand at the ruled span: over 12 semitones, over 3 notes, or outside its compass -- `ActuatorReach.can_hold`, the grip
search's own hard rule, design S5.1); a member on a key the other track sounds at that instant. The eligible grid and
value are the mined grip table's for the piece's metre (`eligible`, one authority with the planner). Exit 1 when any
fault is found.

The span threshold of both is R8's ruled hand span (`ruled_hand_span`, 12), which the 2026-10-09 ruling makes the
harpsichord hand's.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import yaml

# Share the checker CLI from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_piece_cli import load_note_csv
from common.domain import Note
from common.domain_model_parts import PITCH_CLASSES
from playability.playability_body_reach import body_reach, ruled_hand_span
from playability.playability_reach_model import ActuatorReach
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key
from theory.voice_line import voice_lines, voice_members

_REPO: Path = Path(__file__).resolve().parents[2]
_TABLE: Path = _REPO / "data" / "mined" / "scarlatti_binary" / "grip_plan.yaml"
_INSTRUMENT: str = "harpsichord"        # the gripping genre's instrument (design S5)
_SHARP_LETTERS: str = "CCDDEFFGGAAB"   # the .note's sharp-default letter of each pitch class
_BODY_SPAN = re.compile(r"^L2s surface bars (\d+)-(\d+) ")

Group = tuple[Note, tuple[Note, ...]]   # (line, members in pitch order)


def groups_of(notes: list[Note]) -> list[Group]:
    """Every co-onset same-track group of two or more notes (*notes* read by `load_note_csv`, so marked by the
    sidecar): its line note and its members in pitch order, by the line rule (`theory.voice_line`), onset then track."""
    members: dict[int, dict[int, tuple[Note, ...]]] = voice_members(notes=notes)
    out: list[Group] = [(line_note, members[voice][line_note.onset.ticks])
                        for voice, line in voice_lines(notes=notes).items() for line_note in line
                        if line_note.onset.ticks in members[voice]]
    return sorted(out, key=lambda g: (g[0].onset.ticks, g[0].voice))


def _raised(pitch: int, key: str) -> bool:
    """True when *pitch*'s class lies outside *key*'s diatonic scale (natural minor in minor) a semitone above one
    inside it."""
    tonic, mode = parse_key(key)
    scale: set[int] = {(tonic + s) % PITCH_CLASSES for s in (MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST)}
    return pitch % PITCH_CLASSES not in scale and (pitch - 1) % PITCH_CLASSES in scale


def _octave_split(pitches: list[int]) -> bool:
    """Two pitches on one sharp-default letter, in different octaves, with different pitch classes."""
    pcs: list[int] = [p % PITCH_CLASSES for p in pitches]
    return any(_SHARP_LETTERS[pcs[i]] == _SHARP_LETTERS[pcs[j]] and pcs[i] != pcs[j] and abs(a - b) > 1
               for i, a in enumerate(pitches) for j, b in enumerate(pitches) if j > i)


@dataclass(frozen=True)
class GenreCensus:
    """One genre's census: `counts` holds pieces, with_groups, raised and splits; `sizes` the groups by size; `wide`
    the groups over the hand span, by span."""
    counts: Counter = field(default_factory=Counter)
    sizes: Counter = field(default_factory=Counter)
    wide: Counter = field(default_factory=Counter)


def census(root: Path) -> dict[str, GenreCensus]:
    """The census (module docstring) of every `.note` under *root*, by genre."""
    span: int = ruled_hand_span()
    out: dict[str, GenreCensus] = defaultdict(GenreCensus)
    for note_path in sorted(root.rglob("*.note")):
        brief: dict = yaml.safe_load(note_path.with_suffix(".brief").read_text(encoding="utf-8"))
        row: GenreCensus = out[brief["genre"]]
        found: list[Group] = groups_of(load_note_csv(note_path))
        row.counts.update(pieces=1, with_groups=int(bool(found)))
        for line, members in found:
            pitches: list[int] = sorted([line.pitch, *(m.pitch for m in members)])
            row.sizes[len(pitches)] += 1
            if pitches[-1] - pitches[0] > span:
                row.wide[pitches[-1] - pitches[0]] += 1
            row.counts.update(raised=int(any(_raised(m.pitch, brief["home_key"]) for m in members)),
                              splits=int(_octave_split(pitches)))
    return out


def _body_bars(trace: Path) -> set[int]:
    """The bars of every body span the trace names (`L2s surface bars a-b`)."""
    bars: set[int] = set()
    for text in trace.read_text(encoding="utf-8").splitlines():
        hit = _BODY_SPAN.match(text)
        if hit:
            bars |= set(range(int(hit.group(1)), int(hit.group(2)) + 1))
    return bars


def _eligible(table: Path, metre: list[int]) -> tuple[Fraction, Fraction]:
    """(grid, shortest) of the mined grip table for *metre*; a metre the table does not hold is refused."""
    metres: dict = yaml.safe_load(table.read_text(encoding="utf-8"))["metres"]
    key: str = f"{metre[0]}/{metre[1]}"
    assert key in metres, f"{table} holds no eligibility for {key}: no grip may sound in it"
    return Fraction(metres[key]["eligible"]["grid"]), Fraction(metres[key]["eligible"]["shortest"])


def scan_piece(note_path: Path, table: Path) -> list[str]:
    """Every S11.4 item-3 fault of one two-track piece (module docstring), as report lines."""
    brief: dict = yaml.safe_load(note_path.with_suffix(".brief").read_text(encoding="utf-8"))
    notes: list[Note] = load_note_csv(note_path)
    tracks: dict[int, list[Note]] = defaultdict(list)
    for n in notes:
        tracks[n.voice].append(n)
    assert len(tracks) == 2, f"{note_path}: the scan reads a two-hand piece, got tracks {sorted(tracks)}"
    upper: int = max(tracks, key=lambda v: sum(n.pitch for n in tracks[v]) / len(tracks[v]))
    hands: tuple[ActuatorReach, ...] = body_reach(instrument=_INSTRUMENT, hand_span=ruled_hand_span()).actuators
    hand_of: dict[bool, ActuatorReach] = {True: max(hands, key=lambda a: a.hi), False: min(hands, key=lambda a: a.hi)}
    grid, shortest = _eligible(table, brief["metre"])
    bar: Fraction = Fraction(brief["metre"][0], brief["metre"][1])
    body: set[int] = _body_bars(note_path.with_suffix(".trace"))
    faults: list[str] = []
    for line, members in groups_of(notes):
        where: str = f"{note_path.name} track {line.voice} at {line.onset}"
        pitches: tuple[int, ...] = (line.pitch, *(m.pitch for m in members))
        other: list[Note] = [n for n in notes if n.voice != line.voice and n.onset <= line.onset < n.onset + n.duration]
        on_top: bool = line.voice == upper
        checks: tuple[tuple[bool, str], ...] = (
            (line.onset % grid != 0, "off the eligible grid"),
            (line.duration < shortest, f"on a line note of {line.duration}, shorter than {shortest}"),
            (int(line.onset // bar) + 1 not in body, "outside every body span"),
            (on_top and any(m.pitch >= line.pitch for m in members), "an upper member at or above its line"),
            (not on_top and any(m.pitch <= line.pitch for m in members), "a lower member at or below its line"),
            (not hand_of[on_top].can_hold(pitches), f"{sorted(pitches)}: beyond the hand ({hand_of[on_top].name})"),
            (any(m.pitch == o.pitch for m in members for o in other), "a member on a key the other hand sounds"),
        )
        faults += [f"{where}: {text}" for hit, text in checks if hit]
    return faults


def _print_census(rows: dict[str, GenreCensus]) -> None:
    print(f"genre: pieces (with groups) | groups by size | spans > {ruled_hand_span()} | raised | octave splits")
    for genre, row in sorted(rows.items()):
        c: Counter = row.counts
        print(f"{genre}: {c['pieces']} ({c['with_groups']}) | {dict(sorted(row.sizes.items()))} | "
              f"{dict(sorted(row.wide.items()))} | {c['raised']} | {c['splits']}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("census", help="co-onset same-track groups per genre under a root")
    c.add_argument("root", type=Path)
    s = sub.add_parser("scan", help="the S11.4 item-3 faults of every gripping piece in a folder")
    s.add_argument("folder", type=Path)
    s.add_argument("--table", type=Path, default=_TABLE)
    ns = ap.parse_args(argv)
    if ns.command == "census":
        _print_census(census(ns.root))
        return 0
    faults: list[str] = [f for p in sorted(ns.folder.rglob("*.note")) for f in scan_piece(p, ns.table)]
    print("\n".join(faults) if faults else "scan: no fault")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
