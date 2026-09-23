"""The Stage 0 solo-string source audit (`tools/corpus/solo_strings_audit.py`, violin_prelude.md S5).

Every must-reject fixture doctors an IN-MEMORY copy of a real source -- the notes parsed from its bytes,
or the bytes themselves -- and never a file on disk:

(a) one pitch changed in one bar       -> the comparator diff reports exactly that bar;
(b) a repeat played A A B A A B        -> flagged as a playback error (a replayed section);
(c) two bars swapped                   -> both flagged;
(d) bytes whose sha no longer matches  -> flagged.

MUST-ACCEPT: BWV 1006/1 comes out 138 bars, no pickup, its strands merged to one line, and no comparator
disagreement outside ornaments EXCEPT the source faults named in `_SOURCE_FAULTS_1006_1`, each with the
evidence that the MIDI and not the edition is wrong. The tool was not tuned to hide them; the commit
table repairs them in the committed file, and this test reads the PLAYED source, so they stay.

The source audited is the PLAYED one the commit table names (`tools/corpus/solo_strings_commit.yaml`),
read through `solo_strings_commit_movement.played_source`, the one reader that checks its sha256. No
corpus DB holds it any more -- the committed root replaced it (violin_prelude.md S5.4) -- so the DB's
facts of the movement are re-stated from the file (`solo_strings_file_facts`, the override
`solo_strings_commit_check` shares): its path and sha, its bar grid, one actuator per stream.

Real data lives outside the repository, so these skip, naming what is absent: the comparator edition
(SERENDA_COMPARATOR, its `scores` root; checked first), the played source on the operator's drive (the
table's path), and `canonical.db` (SERENDA_CORPUS, a corpus dir, the tests/analysis convention; the
worktree's own by default). A misconfigured path is a hard error, never a skip, and so is a played
source whose sha is not the table's. The synthetic fixtures at the end need none of them. The
comparator is kept outside the repository with the rest of the audit's evidence
(`corpus/sources/bach/_readme.md`), and an unset SERENDA_COMPARATOR says so out loud: the skip reason
names the variable and the folder, and a warning carries it into pytest's default summary, which does
not print skip reasons.
"""
from __future__ import annotations

import dataclasses
import io
import os
import random
import sys
import warnings
from fractions import Fraction
from pathlib import Path

import mido
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "corpus"))
import solo_strings_audit as audit_tool  # noqa: E402
import solo_strings_commit as commit_tool  # noqa: E402
from corpus.tools.canonical.quantise_rebar import build_metre_map  # noqa: E402
from solo_strings_audit_corpus import CorpusFacts, Triple, corpus_facts, open_corpus  # noqa: E402
from solo_strings_audit_encoding import encoding_report  # noqa: E402
from solo_strings_audit_midi import BarGrid, MidiSource, SourceNote, locate, read_midi  # noqa: E402
from solo_strings_audit_repeats import repeat_report  # noqa: E402
from solo_strings_audit_score import ComparatorScore, read_comparator  # noqa: E402
from solo_strings_commit_movement import played_source  # noqa: E402
from solo_strings_commit_table import MovementPlan, load_commit_table  # noqa: E402
from solo_strings_file_facts import file_facts  # noqa: E402

_BWV1001_4 = Triple("BWV", "1001", 4)   # binary, repeats written out: A 54 + B 82, each x2
_BWV1006_1 = Triple("BWV", "1006", 1)
_BAR_1001_4 = 720                        # 3/8 at ppq 480
# Where the comparator edition is kept (corpus/sources/bach/_readme.md): its `scores` root.
_COMPARATOR_HOME = r"d:\downloads\serenda\sources\comparator\bach-violin\scores"

# Where 1006/1 disagrees with the edition because the SOURCE is wrong (measured 2026-09-23).
# Bar 128, eighth semiquaver: the MIDI plays G#5 where the edition has A5 (the arpeggio D#-F#-A-C# |
# B-D#-F#-A then A-G#-A-F#). Bach's own organ arrangement of this Preludio, the Sinfonia of BWV 29
# (BWV 29/1, the organ -- the 13th actuator in MIDI order -- a whole tone lower; the file is
# "Cantata No.29_Wir danken dir Gott, wir danken dir (Inauguration of Town Council), BWV29 -
# 1.Sinfonia in D.mid"), has G5 there -- A5 in E -- so the independent edition and Bach's
# arrangement agree against the MIDI.
_SOURCE_FAULTS_1006_1: dict[int, tuple[list[str], list[str]]] = {
    128: (["7/4 G#5(80)"], ["7/4 A5(81)"]),
}


def _corpus_db() -> str:
    env = os.environ.get("SERENDA_CORPUS")
    root = env or str(Path(__file__).resolve().parents[1] / "corpus")
    assert os.path.isdir(root), f"corpus dir {root!r} does not exist (SERENDA_CORPUS={env!r})"
    path = os.path.join(root, "canonical.db")
    if not os.path.isfile(path):
        pytest.skip(f"canonical.db not at {path} (set SERENDA_CORPUS to the main checkout's corpus dir)")
    return path


def _comparator_root() -> str:
    root = os.environ.get("SERENDA_COMPARATOR")
    if not root:
        why = ("SERENDA_COMPARATOR is not set, so the comparator edition cannot be read and the "
               "checks against it cannot run. Set it to the edition's scores root, kept outside the "
               f"repository at {_COMPARATOR_HOME} (corpus/sources/bach/_readme.md).")
        warnings.warn(why, stacklevel=2)
        pytest.skip(why)
    assert os.path.isdir(root), f"SERENDA_COMPARATOR={root!r} is not a directory"
    return root


@dataclasses.dataclass(frozen=True)
class Movement:
    facts: CorpusFacts
    data: bytes
    source: MidiSource
    score: ComparatorScore


def _plan(triple: Triple) -> MovementPlan:
    """The commit table's row for a triple: it names the played source and the sha it must have."""
    _, plans = load_commit_table(commit_tool._TABLE)
    hits = [p for p in plans if (p.catalog, p.number, p.ordinal) == (triple.catalog, triple.number, triple.ordinal)]
    assert len(hits) == 1, f"{triple.label()}: {len(hits)} rows in {commit_tool._TABLE}"
    assert "path" in hits[0].source, f"{triple.label()}: a violin movement's played source is a file, not a re-split"
    return hits[0]


def _movement(triple: Triple) -> Movement:
    root = _comparator_root()
    plan = _plan(triple)
    path = plan.source["path"]
    if not os.path.isfile(path):
        pytest.skip(f"{triple.label()}: its played source {path} (named by the commit table) is not on this machine")
    data, _ = played_source(plan, cello={})          # a path source: the cello re-split is never reached
    source = read_midi(data)
    facts, _ = file_facts(corpus_facts(open_corpus(_corpus_db()), triple), path, plan.source["sha256"], data,
                          plan.metre, source.notes, plan.instrument)
    files = audit_tool.comparator_files(audit_tool._TABLE, triple)
    return Movement(facts=facts, data=data, source=source,
                    score=read_comparator([os.path.join(root, f) for f in files], files))


@pytest.fixture(scope="module")
def bwv1001_4() -> Movement:
    return _movement(_BWV1001_4)


@pytest.fixture(scope="module")
def bwv1006_1() -> Movement:
    return _movement(_BWV1006_1)


def _audit(movement: Movement, notes: list[SourceNote]) -> dict:
    """The audit of a doctored copy: same bytes' sha, notes replaced in memory."""
    doctored = dataclasses.replace(movement.source, notes=tuple(sorted(
        notes, key=lambda n: (n.onset, n.pitch, n.stream))))
    return audit_tool.audit_source(movement.facts, movement.facts.sha256, doctored, movement.score)


def _bar_of(note: SourceNote, bar_ticks: int) -> int:
    return note.onset // bar_ticks + 1


def _moved(note: SourceNote, ticks: int) -> SourceNote:
    return dataclasses.replace(note, onset=note.onset + ticks, release=note.release + ticks)


def _edition_bars(report: dict) -> list[int]:
    return [row["bar"] for row in report["comparator"]["disagreeing_bars"] if row["class"] != "ornament"]


def check_bwv1001_4_as_it_stands_is_clean(bwv1001_4: Movement) -> None:
    """The baseline every 1001/4 fixture doctors: A 54 + B 82 each x2, no disagreement, clean."""
    report = audit_tool.audit(bwv1001_4.facts, bwv1001_4.data, bwv1001_4.score)
    assert report["repeats"]["summary"] == "A 54 x2 + B 82 x2"
    assert report["bars"]["source_bars"] == 272 and report["bars"]["pickup"] == "none"
    assert _edition_bars(report) == []
    assert report["verdict"]["verdict"] == "clean", report["verdict"]


def check_rejects_one_changed_pitch_in_exactly_its_bar(bwv1001_4: Movement) -> None:
    """(a) one pitch raised a semitone in bar 30 -> the edition disagrees in bar 30 and nowhere else;
    and because bar 30 lies in a notated repeat whose twin (bar 84) agrees, the twin is the repair."""
    notes = list(bwv1001_4.source.notes)
    target = next(i for i, n in enumerate(notes) if _bar_of(n, _BAR_1001_4) == 30)
    notes[target] = dataclasses.replace(notes[target], pitch=notes[target].pitch + 1)
    report = _audit(bwv1001_4, notes)
    assert _edition_bars(report) == [30]
    assert report["comparator"]["disagreeing_bars"][0]["class"] == "pitch"
    assert report["verdict"]["verdict"] == "needs-repair"
    assert [(r["kind"], r["bar"]) for r in report["verdict"]["repairs"]] == [("playback_error", 30)]


def check_rejects_a_repeat_played_a_a_b_a_a_b(bwv1001_4: Movement) -> None:
    """(b) the repeat of B jumps back to A: A A B A A B -> a replayed section, a playback error."""
    a_a = [n for n in bwv1001_4.source.notes if _bar_of(n, _BAR_1001_4) <= 108]
    b_one = [n for n in bwv1001_4.source.notes if 109 <= _bar_of(n, _BAR_1001_4) <= 190]
    b_two = [n for n in bwv1001_4.source.notes if _bar_of(n, _BAR_1001_4) >= 191]
    notes = a_a + b_one + [_moved(n, 190 * _BAR_1001_4) for n in a_a] + [
        _moved(n, 108 * _BAR_1001_4) for n in b_two]
    report = _audit(bwv1001_4, notes)
    kinds = [r["kind"] for r in report["verdict"]["repairs"]]
    assert "replayed_section" in kinds, report["repeats"]["sections"]
    assert report["verdict"]["verdict"] == "open"       # and the edition disagrees from bar 191 on
    assert report["comparator"]["runs"], "the replayed span must show as a run of disagreeing bars"


def check_rejects_two_swapped_bars_both(bwv1001_4: Movement) -> None:
    """(c) bars 20 and 30 swapped -> the edition disagrees in both, and each is repaired from its twin."""
    swap = {20: 10 * _BAR_1001_4, 30: -10 * _BAR_1001_4}
    bar_notes = {b: sorted((n.onset % _BAR_1001_4, n.pitch) for n in bwv1001_4.source.notes
                           if _bar_of(n, _BAR_1001_4) == b) for b in swap}
    assert bar_notes[20] != bar_notes[30], "the fixture needs two bars that differ"
    notes = [_moved(n, swap.get(_bar_of(n, _BAR_1001_4), 0)) for n in bwv1001_4.source.notes]
    report = _audit(bwv1001_4, notes)
    assert _edition_bars(report) == [20, 30]
    repaired = sorted({r["bar"] for r in report["verdict"]["repairs"] if r["kind"] == "playback_error"})
    assert repaired == [20, 30]


def check_rejects_bytes_whose_sha_no_longer_matches(bwv1006_1: Movement) -> None:
    """(d) one velocity changed in the file's bytes -> the sha no longer matches the commit table's."""
    midi = mido.MidiFile(file=io.BytesIO(bwv1006_1.data))
    track = next(t for t in midi.tracks if any(m.type == "note_on" for m in t))
    index = next(i for i, m in enumerate(track) if m.type == "note_on" and m.velocity > 0)
    track[index] = track[index].copy(velocity=track[index].velocity - 1)
    buffer = io.BytesIO()
    midi.save(file=buffer)
    doctored = buffer.getvalue()
    assert doctored != bwv1006_1.data
    report = audit_tool.audit(bwv1006_1.facts, doctored, bwv1006_1.score)
    assert report["source"]["sha_matches"] is False
    assert "source_changed" in [r["kind"] for r in report["verdict"]["repairs"]]


def check_accepts_bwv1006_1(bwv1006_1: Movement) -> None:
    """MUST-ACCEPT: 138 full bars, no pickup, strands merged, nothing but named source faults open."""
    report = audit_tool.audit(bwv1006_1.facts, bwv1006_1.data, bwv1006_1.score)
    assert report["source"]["sha_matches"]
    bars = report["bars"]
    assert (bars["source_bars"], bars["pickup"], bars["first_onset"]) == (138, "none", {"bar": 1, "at": "1/2"})
    assert report["comparator"]["grid_agrees"] and report["comparator"]["edition_bars"] == 138
    encoding = report["encoding"]
    assert [s["class"] for s in encoding["streams"]] == ["strands", "strands", "strands", "chord_members"]
    assert encoding["hazards"] == {"unison_twins": [], "same_pitch_overlaps": []}
    assert "ONE actuator" in encoding["merge_rule"]
    rows = {row["bar"]: (row["source_only"], row["edition_only"])
            for row in report["comparator"]["disagreeing_bars"] if row["class"] != "ornament"}
    assert {b: rows[b] for b in rows} == {b: v for b, v in _SOURCE_FAULTS_1006_1.items() if b in rows}
    assert set(rows) <= set(_SOURCE_FAULTS_1006_1), f"new disagreements: {set(rows) - set(_SOURCE_FAULTS_1006_1)}"


# ---- synthetic fixtures: no external data --------------------------------------------------------

_PPQ = 480
_BAR = 1440                                # 3/4


def _grid() -> BarGrid:
    return BarGrid(ppq=_PPQ, origin=0, metre=build_metre_map(changes=((Fraction(0), 3, 4),)))


def _line(bars: int, seed: int) -> list[SourceNote]:
    """Semiquavers of seeded pitches: a section nothing inside it repeats (a formula would have a
    period, and a period shorter than four bars is itself a written-out repeat)."""
    step = _PPQ // 4
    draw = random.Random(seed)
    return [SourceNote(onset=i * step, release=(i + 1) * step, pitch=draw.randrange(55, 91),
                       velocity=100, stream=(1, 0)) for i in range(bars * 12)]


def check_rejects_a_second_pass_entering_off_the_grid() -> None:
    """A section whose second pass enters a semiquaver late (#0474) is an off-grid entry, however
    exactly its notes repeat."""
    late = _PPQ // 4
    section = _line(8, seed=3)
    notes = section + [_moved(n, 8 * _BAR + late) for n in section]
    report = repeat_report(tuple(notes), _grid(), 17)
    first = report["sections"][0]
    assert (first["bars"], first["passes"], first["entry_drift_ticks"], first["on_grid"]) == (8, 2, late, False)


def check_accepts_a_second_pass_on_the_grid() -> None:
    section = _line(8, seed=3)
    notes = section + [_moved(n, 8 * _BAR) for n in section]
    report = repeat_report(tuple(notes), _grid(), 16)
    assert report["summary"] == "A 8 x2" and report["sections"][0]["on_grid"]
    assert report["passes"][0]["differences"] == []


def check_classifies_strands_apart_from_chord_members() -> None:
    """One line dealt alternately to two streams is strands; a stream only ever struck with them is
    chord members."""
    line = _line(2, seed=5)
    dealt = [dataclasses.replace(n, stream=(1 + i % 2, i % 2)) for i, n in enumerate(line)]
    chord = [dataclasses.replace(line[0], pitch=line[0].pitch - 12, stream=(3, 2))]
    report = encoding_report(tuple(sorted(dealt + chord, key=lambda n: (n.onset, n.pitch))), _grid())
    assert [s["class"] for s in report["streams"]] == ["strands", "strands", "chord_members"]


def check_locates_the_padded_pickup_bar() -> None:
    """A padded pickup's first onset sits at bar - pickup in bar 1 (the corpus convention)."""
    assert locate(_grid(), _BAR - _PPQ // 2) == (1, Fraction(5, 2))
