"""JOIN two composed sections into one piece (docs/Tier3_Design/toccata.md S6o.1): the capriccio, then its fugue, one
work played straight through (his "Harpsichord, fugue inside", after BWV 910-916).

Each section is composed whole by its own engine; the join moves the second after the first and touches nothing else.
- `join_notes`: the second's `.note` rows after the first's, offsets moved by the first's bars, bars renumbered.
- `join_midi`: the second's events moved by the first's length in ticks, track by track. The second's tempo, metre
  and key metas enter at the seam, so each section keeps its own tempo (an Adagio, then an Allegro: two sections, not a
  tempo change inside one, S6m).

Absolutely defensive: the two must share the `.note` header, the ticks per beat and the track layout (one formation),
and the first must have struck its last note before the seam; anything else is refused naming what differs.

The `.lines` sidecar (`output.note_lines`, G3d design S7.1: the `.note` rows naming a chord's LINE note where it is
not the lowest member) is NOT joined: the joined genres (the capriccio and its fugue) mark no grip, so neither
section ever writes one, and an unnamed group reads its lowest member. A joined genre that ever grips must carry
`.lines` across the seam too (offsets moved as `join_notes` moves the rows), or the joined piece's line reading
silently reverts to the lowest member.
"""
from __future__ import annotations

from fractions import Fraction

import mido

from common.note_event import note_decimal

NOTE_HEADER: str = "offset,midi,duration,track,bar,beat,pitch"
_FIELDS: int = 7
_SEAM_METAS: frozenset[str] = frozenset({"set_tempo", "time_signature", "key_signature"})


def join_notes(first: str, second: str, *, bars: int, bar_length: Fraction,
               offset: Fraction | None = None) -> str:
    """The `.note` text of *first* (*bars* bars of *bar_length*) followed by *second* (module docstring)."""
    a, b = first.splitlines(), second.splitlines()
    assert a and b and a[0] == NOTE_HEADER and b[0] == NOTE_HEADER, (
        f"both sections' .note files must begin with the engine's header {NOTE_HEADER!r}")
    assert all(len(r.split(",")) == _FIELDS for r in a[1:] + b[1:]), f"every .note row has {_FIELDS} fields"
    late = [r for r in a[1:] if int(r.split(",")[4]) > bars]
    assert not late, f"the first section has notes past its {bars} bars, e.g. {late[0]!r}: the bar count is wrong"
    assert b[1:] and Fraction(b[1].split(",")[0]) == 0, "the second section must start at its offset 0, bar 1"
    shift: Fraction = bars * bar_length if offset is None else offset
    moved = []
    for row in b[1:]:
        offset, midi, duration, track, bar, beat, pitch = row.split(",")
        moved.append(",".join([note_decimal(Fraction(offset) + shift), midi, duration, track, str(int(bar) + bars),
                               beat, pitch]))
    return "\n".join([NOTE_HEADER] + a[1:] + moved)


def _absolute(track: mido.MidiTrack) -> list[tuple[int, mido.Message]]:
    """*track*'s messages with absolute tick times, its end-of-track left out."""
    out: list[tuple[int, mido.Message]] = []
    now: int = 0
    for msg in track:
        now += msg.time
        if msg.type != "end_of_track":
            out.append((now, msg))
    return out


def _track(events: list[tuple[int, mido.Message]]) -> mido.MidiTrack:
    """A track of *events* (absolute times, already in order), delta-timed, with its end-of-track."""
    out = mido.MidiTrack()
    now: int = 0
    for t, msg in events:
        out.append(msg.copy(time=t - now))
        now = t
    out.append(mido.MetaMessage("end_of_track", time=0))
    return out


def _tempo(midi: mido.MidiFile) -> int:
    """The section's one tempo (microseconds a beat): each section is composed at one."""
    tempos = [m.tempo for track in midi.tracks for _t, m in _absolute(track) if m.type == "set_tempo"]
    assert len(tempos) == 1, f"a section carries one tempo, this one {tempos}"
    return tempos[0]


def join_midi(first: mido.MidiFile, second: mido.MidiFile, *, ticks: int, one_tempo: bool,
              gap_ticks: int = 0) -> mido.MidiFile:
    """*first* followed by *second* (module docstring), every track the first's events, then the second's.

    - Two tempos (*one_tempo* False, the grid `.mid`): the second enters *ticks* later, its tempo, metre and key metas
      at the seam.
    - ONE tempo (the `.human.mid` that is RENDERED: REAPER reads one tempo, so a second played the fugue at the
      Adagio's, S6o.1's critique F1): the second's ticks are rescaled by its tempo over the first's, so it sounds at
      its own speed under the first's tempo, as S6m.1's flattening does. It enters after the later of the seam and the
      first's last event (its humanised release, which can run past the bar line).
    """
    assert first.ticks_per_beat == second.ticks_per_beat, (
        f"the sections differ in ticks per beat ({first.ticks_per_beat} vs {second.ticks_per_beat})")
    assert len(first.tracks) == len(second.tracks), (
        f"the sections differ in tracks ({len(first.tracks)} vs {len(second.tracks)}): compose both for one formation")
    struck = [t for track in first.tracks for t, m in _absolute(track) if m.type == "note_on" and m.velocity > 0]
    assert one_tempo or not struck or max(struck) < ticks, (
        f"the first section strikes a note at tick {max(struck)}, at or past the seam {ticks}: the length is wrong "
        f"(the grid; a humanised onset may drift past the bar line, and the one-tempo join enters after it)")
    scale = Fraction(_tempo(second), _tempo(first)) if one_tempo else Fraction(1)
    seam: int = max([ticks] + [t for track in first.tracks for t, _m in _absolute(track)]) if one_tempo else ticks
    seam += gap_ticks
    joined = mido.MidiFile(type=1, ticks_per_beat=first.ticks_per_beat)
    for i, (a, b) in enumerate(zip(first.tracks, second.tracks)):
        later = [(seam + round(t * scale), m) for t, m in _absolute(b)
                 if i or not one_tempo and m.is_meta and m.type in _SEAM_METAS]
        joined.tracks.append(_track(sorted(_absolute(a) + later, key=lambda e: e[0])))
    return joined


def join_performances(movements: list[mido.MidiFile], *, gap_seconds: float) -> mido.MidiFile:
    """Join performances on one clock with a pause after each movement's release."""
    assert movements and gap_seconds >= 0, "provide movements and a nonnegative inter-movement pause"
    first, *later = movements
    gap_ticks = round(mido.second2tick(gap_seconds, first.ticks_per_beat, _tempo(first)))
    joined = first
    for movement in later:
        joined = join_midi(joined, movement, ticks=0, one_tempo=True, gap_ticks=gap_ticks)
    return joined
