"""A movement's corpus facts re-stated from a FILE the corpus does not hold: the one override (A007).

Used by `tools/corpus/solo_strings_commit_check.py` and the audit's real-data tests
(`tests/corpus_solo_strings_audit_test.py`), violin_prelude.md S5. Since the committed root replaced
the played BWV 1001-1012 sources (S5.4, `source_exclusions.yaml`), no corpus DB holds a played file,
and the one it holds for a movement is the committed text: merged to one stream, its repeats folded.
Any other file the audit reads -- the committed file unfolded to its played line, or the played
source the commit table names -- keeps what the corpus knows of the MOVEMENT (title, genre, key, metre
authority) and takes from the file what only the file can say:

- its path and sha256 (the caller's: the manifest's, or the commit table's, each checked at its read);
- its bar grid: the file's own time signatures from tick 0, the table's metre stated first
  (`solo_strings_commit_meta.conductor`, the grid `solo_strings_commit_bars.committed_grid` draws) --
  every committed file and every played source it came from opens bar 1 at tick 0;
- one actuator per (track, channel) stream of the notes audited, barred on that grid.
"""
from __future__ import annotations

import dataclasses

from solo_strings_audit_corpus import ActuatorFacts, CorpusFacts
from solo_strings_audit_midi import BarGrid, SourceNote, locate, read_midi
from solo_strings_commit_bars import committed_grid
from solo_strings_commit_meta import conductor


def _actuator(ordinal: int, notes: list[SourceNote], grid: BarGrid, instrument: str) -> ActuatorFacts:
    onsets = [n.onset for n in notes]
    return ActuatorFacts(ordinal=ordinal, notes=len(notes), junk=0, instrument=instrument,
                         first_bar=locate(grid, min(onsets))[0], last_bar=locate(grid, max(onsets))[0])


def file_facts(facts: CorpusFacts, path: str, sha256: str, data: bytes, metre: tuple[int, int],
               notes: tuple[SourceNote, ...], instrument: str) -> tuple[CorpusFacts, BarGrid]:
    """(`facts` with the file's path, sha256, grid and actuators in place of the corpus's; that grid).

    `data` is the file whose conductor bars the movement, `notes` the line audited on it (the file's
    own, or the committed file's unfolded)."""
    assert notes, f"{facts.triple.label()}: no notes to audit in {path}"
    events, _ = conductor(data, metre, (), 0)
    grid = committed_grid(read_midi(data).ppq, events)
    streams = sorted({n.stream for n in notes})
    actuators = tuple(_actuator(i, [n for n in notes if n.stream == s], grid, instrument)
                      for i, s in enumerate(streams, start=1))
    restated = dataclasses.replace(
        facts, path=path, sha256=sha256, ppq=grid.ppq, origin_tick=grid.origin, metre_map=grid.metre,
        metre=tuple((t, m.numerator, m.denominator) for t, m in events if m.type == "time_signature"),
        actuators=actuators)
    return restated, grid
