"""The cello's comparator edition: a DCML score (bach_solo), read from its TSVs in NOTATED order.

Part of `tools/corpus/solo_strings_commit_check.py` (docs/Tier3_Design/dcml/dcml_programme.md S5; operator
ruling R2: DCML is the cello's COMPARATOR -- a witness, never the authority the NBA is for the violin). The
DCML corpus (CC BY-NC-SA 4.0) stays outside the repository, passed by root (`--dcml`).

TEXT AGAINST TEXT, NO REPEAT EXPANDED. The violin's edition is expanded to the source's played order;
DCML's repeat marks are not reliable enough for that (measured 2026-10-08: 1009/5 Bourree I marks one
repeat over the whole movement and none at the end of its A section, so `next` plays A B A B against
the source's A A B B). The committed cello file is FOLDED -- its written-out repeats dropped, so it is
the notated text in notated order -- and DCML's measures in `mc` order are the same, so the two are
compared as they are written: each measure placed at the running sum of the actual lengths before it.

It yields the violin reader's own `ComparatorScore` (`solo_strings_audit_score`), so the audit's diff, its
ornament excuse and its alignment test read both editions alike:

- notes from `notes/<name>.notes.tsv`, ties joined per pitch (`tied` 0 / -1 continue an open tie);
- ornaments from `chords/<name>.chords.tsv`: a chord whose `articulation` names an ornament
  (`ornamentTrill`, ...) ornaments every note of its `chord_id`; a `gracenote` is `grace`;
- repeat spans from `measures/<name>.measures.tsv` (`repeats`: `start` / `end`), for the report only.

A movement's DCML name is its catalogue triple's (`BWV1007_01_Prelude`): exactly one name under the root
must start `BWV<number>_<ordinal, two digits>_`, else the reader refuses.
"""
from __future__ import annotations

import csv
from fractions import Fraction
from pathlib import Path

from solo_strings_audit_score import ComparatorScore, ScoreNote

_QUARTERS: int = 4                     # DCML positions and durations are whole-note fractions
_TIE_CONTINUES: frozenset[str] = frozenset({"0", "-1"})
_ORNAMENT: str = "ornament"            # MuseScore articulation subtypes that are ornaments start so


def dcml_name(root: Path, number: str, ordinal: int) -> str:
    prefix = f"BWV{number}_{ordinal:02d}_"
    names = sorted(p.name.removesuffix(".notes.tsv") for p in (root / "notes").glob(f"{prefix}*.notes.tsv"))
    assert len(names) == 1, f"DCML root {root}: {len(names)} movements named {prefix}* ({names}); want exactly one"
    return names[0]


def read_dcml_comparator(root: Path, name: str) -> ComparatorScore:
    """One DCML movement as the comparator edition, in notated order, no repeat expanded."""
    measures = sorted(_rows(root / "measures" / f"{name}.measures.tsv"), key=lambda r: int(r["mc"]))
    assert measures, f"{name}: the DCML measures table is empty"
    starts, at = {}, Fraction(0)
    for row in measures:
        starts[int(row["mc"])] = at
        at += _quarters(Fraction(row["act_dur"]))
    first, last = measures[0], measures[-1]
    first_bar, first_len = _quarters(Fraction(first["timesig"])), _quarters(Fraction(first["act_dur"]))
    notes = _notes(_rows(root / "notes" / f"{name}.notes.tsv"), _ornaments(root, name), starts)
    return ComparatorScore(
        files=(name,), notes=tuple(sorted(notes, key=lambda n: (n.onset, n.pitch))),
        pickup=first_len if first_len < first_bar else Fraction(0), first_bar=first_bar,
        last_short=max(Fraction(0), _quarters(Fraction(last["timesig"]) - Fraction(last["act_dur"]))),
        metres=_changes(measures, "timesig"), fifths=tuple(int(k) for k in _changes(measures, "keysig", label=False)),
        repeat_spans=_repeat_spans(measures), endings=(), played=at)


def _rows(path: Path) -> list[dict[str, str]]:
    assert path.is_file(), f"no DCML table at {path}: is --dcml the bach_solo corpus root?"
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def _ornaments(root: Path, name: str) -> dict[str, tuple[str, ...]]:
    out: dict[str, tuple[str, ...]] = {}
    for row in _rows(root / "chords" / f"{name}.chords.tsv"):
        kinds = tuple(a for a in (row.get("articulation") or "").split(",") if a.startswith(_ORNAMENT))
        if kinds and row.get("chord_id"):
            out[row["chord_id"]] = kinds
    return out


def _notes(rows: list[dict[str, str]], ornaments: dict[str, tuple[str, ...]],
           starts: dict[int, Fraction]) -> list[ScoreNote]:
    out: list[list] = []
    open_ties: dict[int, list] = {}
    for row in sorted(rows, key=lambda r: (int(r["mc"]), Fraction(r["mc_onset"]))):
        onset = starts[int(row["mc"])] + _quarters(Fraction(row["mc_onset"]))
        end = onset + _quarters(Fraction(row["duration"]))
        pitch = int(row["midi"])
        if row.get("tied", "") in _TIE_CONTINUES and pitch in open_ties:
            open_ties[pitch][1] = end
            continue
        kinds = ornaments.get(row.get("chord_id", ""), ()) + (("grace",) if row.get("gracenote") else ())
        note = [onset, end, pitch, kinds]
        out.append(note)
        open_ties[pitch] = note
    return [ScoreNote(onset=o, end=e, pitch=p, ornaments=k) for o, e, p, k in out]


def _repeat_spans(rows: list[dict[str, str]]) -> tuple[Fraction, ...]:
    """Notated length of each repeated span, forward sign (or the start) to backward sign."""
    spans, start, at = [], Fraction(0), Fraction(0)
    for row in rows:
        marks = set((row.get("repeats") or "").split(","))
        if "start" in marks:
            start = at
        at += _quarters(Fraction(row["act_dur"]))
        if "end" in marks:
            spans.append(at - start)
            start = at
    return tuple(spans)


def _changes(rows: list[dict[str, str]], column: str, *, label: bool = True) -> tuple[str, ...]:
    out, last = [], None
    for row in rows:
        if row[column] != last:
            out.append(f"m{row['mn']} {row[column]}" if label else row[column])
            last = row[column]
    return tuple(out)


def _quarters(whole: Fraction) -> Fraction:
    return whole * _QUARTERS
