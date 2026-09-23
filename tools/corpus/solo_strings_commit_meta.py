"""The conductor facts a committed solo-string source keeps: metre, key signature, opening tempo.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.1 "Bars, pickup, metre"). What the
source states is read from its bytes and carried, mapped through the fold:

- the time signature at tick 0 is the one the commit table states -- the NOTATED metre (operator
  ruling 2026-09-23: alla-breve movements stored as 2/2) -- and it must keep the source's bar length,
  since the table renames a metre and never re-bars the music; later genuine changes are carried;
- a numerator-1 signature (an anacrusis marker, #0220) is refused: the committed files write an upbeat
  as a padded bar 1, and a marker would re-bar it;
- key signatures are carried at their ticks; the tempo in force at the first note is stated at tick 0,
  for playback only (the build drops tempo; a sequencer's fast tempo over a padded upbeat bar and its
  closing ritardando are not kept);
- a signature inside a dropped second pass must restate what is in force, or the fold is refused.
"""
from __future__ import annotations

import io
from fractions import Fraction

import mido

from solo_strings_commit_fold import fold_tick
from solo_strings_commit_table import Section

_KINDS: tuple[str, ...] = ("time_signature", "key_signature", "set_tempo")


def _metas(data: bytes) -> list[tuple[int, mido.MetaMessage]]:
    found = []
    for track in mido.MidiFile(file=io.BytesIO(data)).tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.is_meta and msg.type in _KINDS:
                found.append((tick, msg))
    return sorted(found, key=lambda e: e[0])


def _value(msg: mido.MetaMessage) -> tuple:
    return (msg.numerator, msg.denominator) if msg.type == "time_signature" else (msg.key,)


def _changes(metas: list, kind: str, sections: tuple[Section, ...]) -> list[tuple[int, mido.MetaMessage]]:
    kept: list[tuple[int, mido.MetaMessage]] = []
    for tick, msg in (m for m in metas if m[1].type == kind):
        same = bool(kept) and _value(kept[-1][1]) == _value(msg)
        committed = fold_tick(tick, sections)
        assert committed is not None or same, f"a {kind} change at tick {tick} lies inside a dropped pass"
        if not same:
            kept.append((committed, msg))
    return kept


def conductor(data: bytes, metre: tuple[int, int], sections: tuple[Section, ...],
              first_onset: int) -> tuple[list, dict]:
    """(the conductor track's (tick, message) list, what it states for the manifest)."""
    metas = _metas(data)
    markers = [t for t, m in metas if m.type == "time_signature" and m.numerator < 2]
    assert not markers, f"anacrusis markers at ticks {markers}: the committed file pads bar 1 instead"
    times = _changes(metas, "time_signature", sections)
    assert times and times[0][0] == 0, "the source states no time signature at tick 0"
    first = times[0][1]
    assert Fraction(first.numerator, first.denominator) == Fraction(*metre), (
        f"the table's metre {metre[0]}/{metre[1]} does not keep the source's bar of "
        f"{first.numerator}/{first.denominator}: the table renames a metre, never re-bars the music")
    times[0] = (0, first.copy(numerator=metre[0], denominator=metre[1]))
    keys = _changes(metas, "key_signature", sections)
    tempo = [m for t, m in metas if m.type == "set_tempo" and t <= first_onset][-1:]
    events = times + keys + [(0, m) for m in tempo]
    return events, {"time_signatures": [f"{t}: {m.numerator}/{m.denominator}" for t, m in times],
                    "source_time_signature": f"{first.numerator}/{first.denominator}",
                    "key_signatures": [f"{t}: {m.key}" for t, m in keys],
                    "playback_tempo_bpm": round(mido.tempo2bpm(tempo[0].tempo), 3) if tempo else None}
