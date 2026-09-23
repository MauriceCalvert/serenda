# lawcheck: M008 audit report, one flat function per report section of one movement
r"""Stage 0 source audit of a solo-string movement: is this MIDI the music, and what must be mended.

    .venv\Scripts\python.exe tools\corpus\solo_strings_audit.py --db <canonical.db>
        --comparator <Bach Violin Dataset scores root> [--out report.json] BWV:1006:1 [BWV:1001:4 ...]

violin_prelude.md S5 is the specification. Each movement is named by its catalogue triple, read from
the corpus READ-ONLY (`solo_strings_audit_corpus`), and its source file re-read from disk as bytes.
The report is JSON, one object per triple, in six sections:

1. `source`     tFile path; sha256 recomputed from the bytes against tFile.sha256; the corpus's
                actuators against the file's (track, channel) streams; metre, key and bar count as
                the corpus holds them against what the file states; markers; unpaired note events.
2. `encoding`   per stream: onset coincidence, held-under shares, velocity layers, a class
                (single / strands / chord_members / voices / echo) and the merge rule that makes the
                streams one sounding line on one actuator (`solo_strings_audit_encoding`).
3. `bars`       notated bars and pickup, from the first onset against the bar grid and the edition.
4. `repeats`    written-out repeats found on an exact lag, the section map, and a note-by-note
                comparison of the two passes of each (`solo_strings_audit_repeats`).
5. `comparator` the edition, repeats expanded to the source's played order, diffed bar by bar
                (`solo_strings_audit_compare`), ornaments excused only when the extra notes are the
                ornamented pitch's neighbours.
6. `verdict`    clean / needs-repair (with the repair list) / open (`solo_strings_audit_verdict`).

`audit_source` takes a parsed source, so the must-reject fixtures (`tests/
corpus_solo_strings_audit_test.py`) doctor an in-memory copy of a real one; nothing on disk is ever
written but `--out`. Exit code 0: a measurement, not a gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from fractions import Fraction

import yaml

from corpus.tools.canonical.source_roots import COMMITTED_DIR, on_disk
from solo_strings_audit_compare import comparator_report
from solo_strings_audit_corpus import CorpusFacts, Triple, corpus_facts, open_corpus, parse_triple
from solo_strings_audit_encoding import encoding_report
from solo_strings_audit_midi import BarGrid, MidiSource, locate, read_midi
from solo_strings_audit_names import at_text, pitch_name, where_of
from solo_strings_audit_repeats import repeat_report
from solo_strings_audit_score import ComparatorScore, read_comparator
from solo_strings_audit_verdict import verdict

_HERE: str = os.path.dirname(os.path.abspath(__file__))
_REPO: str = os.path.normpath(os.path.join(_HERE, "..", ".."))
_TABLE: str = os.path.join(_HERE, "solo_strings_comparator.yaml")
_DB: str = os.path.join(_REPO, "corpus", "canonical.db")
_PITCH_CLASS: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL: dict[str, int] = {"\u266d": -1, "b": -1, "\u266f": 1, "#": 1}
_OCTAVE: int = 12


def comparator_files(table: str, triple: Triple) -> list[str]:
    """The edition's files for a triple, relative to the scores root; [] when none is mapped."""
    with open(table, encoding="utf-8") as handle:
        rows = yaml.safe_load(handle)["movements"]
    hits = [r["files"] for r in rows if (r["catalog"], str(r["number"]), int(r["ordinal"]))
            == (triple.catalog, triple.number, triple.ordinal)]
    assert len(hits) <= 1, f"{triple.label()} is mapped {len(hits)} times in {table}"
    return hits[0] if hits else []


def _tonic(key: str | None) -> int | None:
    if not key:
        return None
    name = key.split()[0]
    assert name[0] in _PITCH_CLASS, f"key {key!r} does not start with a note name"
    return (_PITCH_CLASS[name[0]] + sum(_ACCIDENTAL[c] for c in name[1:])) % _OCTAVE


def _stream_table(facts: CorpusFacts, source: MidiSource) -> tuple[list[dict], bool]:
    """The corpus's actuators beside the file's streams, in MIDI order (tActuator.ordinal)."""
    streams = sorted({n.stream for n in source.notes})
    counts = {s: sum(n.stream == s for n in source.notes) for s in streams}
    rows = [{"ordinal": a.ordinal, "notes": a.notes, "junk": a.junk, "instrument": a.instrument,
             "bars": [a.first_bar, a.last_bar],
             "stream": list(streams[i]) if i < len(streams) else None,
             "stream_notes": counts[streams[i]] if i < len(streams) else None}
            for i, a in enumerate(facts.actuators)]
    same = len(streams) == len(facts.actuators) and all(r["notes"] == r["stream_notes"] for r in rows)
    return rows, same


def source_section(facts: CorpusFacts, sha: str, source: MidiSource, grid: BarGrid) -> dict:
    actuators, same = _stream_table(facts, source)
    stated = [(t - facts.origin_tick, num, den) for t, num, den in source.metres if num > 1]
    last = source.notes[-1].onset         # the final sonority: every note sounding at the last onset
    sonority = sorted(n.pitch for n in source.notes if n.onset == last or n.onset < last < n.release)
    tonic = _tonic(facts.key)
    return {
        "triple": facts.triple.label(), "path": facts.path, "title": facts.title, "genre": facts.genre,
        "sha256_on_disk": sha, "sha256_corpus": facts.sha256, "sha_matches": sha == facts.sha256,
        "ppq": source.ppq, "corpus_ppq": facts.ppq, "midi_format": source.midi_format,
        "actuators": actuators, "actuators_match_streams": same,
        "metre_corpus": [f"{t}: {n}/{d}" for t, n, d in facts.metre], "metre_authority": facts.metre_authority,
        "metre_source": [f"{t}: {n}/{d}" for t, n, d in stated],
        "anacrusis_markers": [f"{t}: {n}/{d}" for t, n, d in source.metres if n == 1],
        "metre_agrees": list(facts.metre) == stated,
        "key_corpus": facts.key, "key_authority": facts.key_authority, "key_sig_corpus": facts.key_sig,
        "key_signatures_source": [f"{t}: {k}" for t, k in source.keys],
        "final_sonority": [pitch_name(p) for p in sonority],
        "tonic_is_final_bass": tonic == sonority[0] % _OCTAVE,
        "corpus_last_bar": max((a.last_bar or 0) for a in facts.actuators),
        "corpus_bars_agree": max((a.last_bar or 0) for a in facts.actuators) == locate(grid, last)[0],
        "markers": [where_of(grid, t) | {"tick": t, "text": text} for t, text in source.markers],
        "orphan_note_offs": [where_of(grid, t) | {"pitch": pitch_name(p), "stream": list(s)}
                             for t, p, s in source.orphan_offs],
        "unreleased_notes": [where_of(grid, t) | {"pitch": pitch_name(p), "stream": list(s)}
                             for t, p, s in source.unreleased],
    }


def bars_section(source: MidiSource, grid: BarGrid, score: ComparatorScore | None) -> dict:
    last_bar, _ = locate(grid, source.notes[-1].onset)
    bar, at = locate(grid, source.notes[0].onset)
    report = {"source_bars": last_bar, "first_onset": {"bar": bar, "at": at_text(at)}}
    if score is None:
        return report | {"pickup": "unknown: no edition", "reading": (
            f"{last_bar} bars on the grid; the first onset {at_text(at)} quarters into bar {bar} is a "
            "pickup or a rest, which only an edition can say")}
    pickup = "none" if score.pickup == 0 else f"{at_text(score.pickup)} quarters"
    closing = f"; the last bar is short by {at_text(score.last_short)} quarters" if score.last_short else ""
    return report | {"pickup": pickup, "edition_last_bar_short": at_text(score.last_short),
                     "reading": f"{last_bar} bars, pickup {pickup}; {_opening(score, at)}{closing}"}


def _opening(score: ComparatorScore, at: Fraction) -> str:
    """What the silence before the first onset is: a rest in a full bar 1, or a pickup's padding."""
    if score.pickup:
        return f"bar 1 is the padded pickup bar ({at_text(at)} quarters of padding)"
    if at:
        return f"bar 1 is full and opens on {at_text(at)} quarters of rest"
    return "bar 1 opens on its downbeat"


def audit_source(facts: CorpusFacts, sha: str, source: MidiSource, score: ComparatorScore | None) -> dict:
    grid = BarGrid(ppq=source.ppq, origin=facts.origin_tick, metre=facts.metre_map)
    assert grid.metre.usable, (
        f"{facts.triple.label()}: the corpus cannot bar this movement ({grid.metre.reason}); settle its "
        "metre first -- every later section of the audit counts bars")
    assert source.notes, f"{facts.triple.label()}: the source holds no paired notes"
    source_part = source_section(facts, sha, source, grid)
    bars = bars_section(source, grid, score)
    repeats = repeat_report(source.notes, grid, bars["source_bars"])
    comparator = None if score is None else comparator_report(source.notes, grid, score)
    return {"source": source_part, "encoding": encoding_report(source.notes, grid), "bars": bars,
            "repeats": repeats, "comparator": comparator,
            "verdict": verdict(source_part, repeats, comparator, source.ppq)}


def audit(facts: CorpusFacts, data: bytes, score: ComparatorScore | None) -> dict:
    return audit_source(facts, hashlib.sha256(data).hexdigest(), read_midi(data), score)


def audit_triple(conn: sqlite3.Connection, triple: Triple, comparator_root: str | None, table: str) -> dict:
    facts = corpus_facts(conn, triple)
    # A committed source is stored under its root token (violin_prelude.md S5.4): read the
    # running checkout's copy of it.
    path = on_disk(facts.path, committed_dir=COMMITTED_DIR)
    assert os.path.isfile(path), f"{triple.label()}: source {path} is not on disk"
    with open(path, "rb") as handle:
        data = handle.read()
    files = comparator_files(table, triple) if comparator_root else []
    paths = [os.path.join(comparator_root, f) for f in files]
    missing = [p for p in paths if not os.path.isfile(p)]
    assert not missing, f"{triple.label()}: comparator files missing under --comparator: {missing}"
    score = read_comparator(paths, files) if paths else None
    return audit(facts, data, score)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Stage 0 audit of solo-string movements (violin_prelude.md S5).")
    parser.add_argument("triples", nargs="+", help="catalogue triples, CATALOG:NUMBER:ORDINAL (BWV:1006:1)")
    parser.add_argument("--db", default=_DB, help="the canonical corpus DB, opened read-only")
    parser.add_argument("--comparator", default=None, help="the comparator edition's scores root")
    parser.add_argument("--table", default=_TABLE, help="triple -> comparator files (YAML)")
    parser.add_argument("--out", default=None, help="write the JSON here instead of stdout")
    args = parser.parse_args(argv)
    assert os.path.isfile(args.db), f"{args.db} not found: pass --db (the main checkout's corpus\\canonical.db)"
    assert args.comparator is None or os.path.isdir(args.comparator), f"--comparator {args.comparator} is not a directory"
    conn = open_corpus(args.db)
    report = {t.label(): audit_triple(conn, t, args.comparator, args.table)
              for t in map(parse_triple, args.triples)}
    text = json.dumps(report, indent=1, ensure_ascii=True)
    if args.out is None:
        print(text)
        return 0
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
