"""The expert annotations a DCML score source carries, stored as GIVEN facts (dcml_programme.md S2).

`tools/corpus/dcml_to_midi.py` writes a score's annotations into its MIDI file as text events on
the conductor track, each starting `dcml:` -- one per measure (the written measure and the repeat
map: which measure follows it on each pass) and one per label (the local key, the chord as root,
bass and DCML type, the cadence, the phrase mark, and the label as the annotator wrote it). They
are facts OF THE FILE, as its notes are, so the load pass stores them as written, in three
relations -- relations and not nullable columns, the corpus's standing rule for optional facts:

  tScoreMeasure  -- one row per written measure: its tick and its `next` (the repeat map).
  tScoreChord    -- one row per label naming a chord: local key, root, bass, DCML type.
  tScoreMark     -- one row per cadence or phrase mark, with the local key it sits in. A mark is
                    its own row because a cadence may stand on a label of its own (`|PAC` at the
                    arrival, measured 10 times over the three corpora), and a phrase mark often
                    does (444 chordless labels).

Nothing here interprets them; the interpret pass TRANSCRIBES the labels into Tier 2
(`interpret_score_labels`). A file outside the DCML family carries none and gets no rows; a DCML
file whose events do not parse is refused loudly -- the converter writes nothing else.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.midi_load.load_rows import SourceParse

_PREFIX = "dcml:"
_NONE = "-"
_KEY_MODES = {"M": 0, "m": 1}


@dataclass(frozen=True)
class ScoreMeasure:
    at_tick: int
    part: int
    mc: int
    next: str               # successors as written, comma-separated; -1 ends the piece


@dataclass(frozen=True)
class ScoreLabel:
    at_tick: int
    seq: int                # order among the labels at one tick
    key_pc: int
    key_minor: int
    root_pc: int | None
    bass_pc: int | None
    chord_type: str | None
    cadence: str | None
    phrase: str | None
    label: str


def score_facts(parse: SourceParse) -> tuple[tuple[ScoreMeasure, ...], tuple[ScoreLabel, ...]]:
    """The measures and labels a DCML source's text events state, in file order."""
    texts = sorted((e.at_tick, e.number, e.seq, e.text or "") for c in parse.chunks for e in c.events
                   if e.kind == "text" and (e.text or "").startswith(_PREFIX))
    measures, labels, seq_at = [], [], {}
    for at_tick, _chunk, _seq, text in texts:
        kind, _sp, body = text[len(_PREFIX):].partition(" ")
        fields = dict(f.split("=", 1) for f in body.split(" ") if "=" in f)
        if kind == "measure":
            measures.append(ScoreMeasure(at_tick=at_tick, part=int(fields["part"]),
                                         mc=int(fields["mc"]), next=fields["next"]))
        elif kind == "label":
            seq_at[at_tick] = seq_at.get(at_tick, -1) + 1
            labels.append(_label(at_tick, seq_at[at_tick], body, fields))
    assert measures and labels, (
        f"{parse.path}: a DCML source states no measures or no labels -- it was not written by "
        f"tools/corpus/dcml_to_midi.py; regenerate the DCML root")
    return tuple(measures), tuple(labels)


def write_score_facts(conn: sqlite3.Connection, *, movement_id: int, parse: SourceParse) -> None:
    measures, labels = score_facts(parse)
    conn.executemany(
        "INSERT INTO tScoreMeasure (movement, part, mc, at_tick, next) VALUES (?, ?, ?, ?, ?)",
        [(movement_id, m.part, m.mc, m.at_tick, m.next) for m in measures])
    conn.executemany(
        "INSERT INTO tScoreChord (movement, at_tick, seq, key_pc, key_minor, root_pc, bass_pc, "
        "chord_type, label) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [(movement_id, x.at_tick, x.seq, x.key_pc, x.key_minor, x.root_pc, x.bass_pc,
          x.chord_type, x.label) for x in labels if x.root_pc is not None])
    conn.executemany(
        "INSERT INTO tScoreMark (movement, at_tick, seq, kind, value, key_pc, key_minor, label) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(movement_id, x.at_tick, x.seq, kind, value, x.key_pc, x.key_minor, x.label)
         for x in labels for kind, value in (("cadence", x.cadence), ("phrase", x.phrase))
         if value is not None])


def _label(at_tick: int, seq: int, body: str, fields: dict[str, str]) -> ScoreLabel:
    key = fields["key"]
    assert key[:-1].isdigit() and key[-1] in _KEY_MODES, f"dcml label key {key!r} is not <pc><M|m>"
    chord = (fields["root"], fields["bass"], fields["type"])
    assert len({v == _NONE for v in chord}) == 1, (
        f"dcml label {body!r}: root, bass and type are stated together or not at all")
    return ScoreLabel(at_tick=at_tick, seq=seq, key_pc=int(key[:-1]), key_minor=_KEY_MODES[key[-1]],
                      root_pc=_int(fields["root"]), bass_pc=_int(fields["bass"]),
                      chord_type=_text(fields["type"]), cadence=_text(fields["cad"]),
                      phrase=_text(fields["phrase"]), label=body.split("text=", 1)[1])


def _int(value: str) -> int | None:
    return None if value == _NONE else int(value)


def _text(value: str) -> str | None:
    return None if value == _NONE else value
