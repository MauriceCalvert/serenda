"""Write one canonical movement, laid out from DCML scores (`dcml_place`), as a Standard MIDI File.

The canonical build reads MIDI; a DCML score enters it as a MIDI file this module writes, so the
build's whole chain -- roster, digest, identity, segmentation, quantise, selection, certify's
re-reads -- stays ONE path (A007). The file is a TRANSCRIPTION, never a performance:

  * ppq `PPQ` = 1440, at which every position and duration in the three DCML corpora is an
    integer tick (measured 2026-10-08: the onset and duration denominators' LCM is 5760 per whole
    note); a position that is not is refused, never rounded;
  * format 1: track 0 the conductor (metre, the global key, the annotations), then one track per
    score staff on its own channel, its program given by the movement table (`dcml_sources.yaml`);
  * written durations as gate times, one velocity, no tempo (the corpus drops tempo entire, E13);
  * the expert annotations as TEXT events on the conductor track, one per label, measure and part,
    each starting `dcml:`. The build stores the labels as given facts of the file (stage S2); the
    filename states the ordinal, so the segmenter never reads them as movement markers.
"""
from __future__ import annotations

from fractions import Fraction

import mido

from dcml_movement_read import DcmlLabel, DcmlMovement
from dcml_place import Layout

PPQ = 1440
_TICKS_PER_WHOLE = 4 * PPQ
_VELOCITY = 80
_NO_VALUE = "-"


def midi_file(parts: list[DcmlMovement], layout: Layout, *, program: int, title: str) -> mido.MidiFile:
    staves = sorted({n.staff for p in parts for n in p.notes})
    out = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    out.tracks.append(_track(_conductor(parts, layout, title)))
    for channel, staff in enumerate(staves):
        events = [(0, 0, mido.MetaMessage("track_name", name=f"staff {staff}")),
                  (0, 1, mido.Message("program_change", channel=channel, program=program))]
        events += _notes(parts, layout, staff=staff, channel=channel)
        out.tracks.append(_track(events))
    return out


def _conductor(parts: list[DcmlMovement], layout: Layout, title: str) -> list:
    key = _midi_key(parts[0].global_key)
    events = [(0, 0, mido.MetaMessage("track_name", name=title)),
              (0, 1, mido.MetaMessage("key_signature", key=key))]
    events += [(_tick(at), 2, mido.MetaMessage("time_signature", numerator=num, denominator=den))
               for at, num, den in layout.metres]
    for index, part in enumerate(parts):
        events.append((_tick(layout.starts[(index, min(part.measures))]), 3,
                       _text(f"dcml:source {part.name} part={index + 1}")))
        events += [(_tick(layout.starts[(index, mc)]), 4,
                    _text(f"dcml:measure part={index + 1} mc={mc} "
                          f"next={','.join(map(str, m.next))}"))
                   for mc, m in sorted(part.measures.items())]
        events += [(_tick(layout.starts[(index, lab.at.mc)] + lab.at.onset), 5, _label_text(lab))
                   for lab in part.labels]
    return events


def _notes(parts: list[DcmlMovement], layout: Layout, *, staff: int, channel: int) -> list:
    events = []
    for index, part in enumerate(parts):
        for n in (n for n in part.notes if n.staff == staff):
            on = layout.starts[(index, n.mc)] + n.onset
            events.append((_tick(on), 3, mido.Message("note_on", channel=channel, note=n.midi,
                                                      velocity=_VELOCITY)))
            events.append((_tick(on + n.duration), 2, mido.Message("note_off", channel=channel,
                                                                   note=n.midi, velocity=0)))
    return events


def _label_text(label: DcmlLabel) -> mido.MetaMessage:
    tonic, minor = label.key
    fields = (f"key={tonic}{'m' if minor else 'M'}", f"root={_or(label.root_pc)}",
              f"bass={_or(label.bass_pc)}", f"type={_or(label.chord_type)}",
              f"cad={_or(label.cadence)}", f"phrase={_or(label.phrase)}", f"text={label.label}")
    return _text("dcml:label " + " ".join(fields))


def _or(value: object) -> str:
    return _NO_VALUE if value in (None, "") else str(value)


def _text(text: str) -> mido.MetaMessage:
    assert text.isascii(), f"annotation {text!r} is not ASCII; a MIDI text event is latin-1"
    return mido.MetaMessage("text", text=text)


def _midi_key(global_key: str) -> str:
    """DCML `A` / `c#` / `Eb` / `bb` -> mido `A` / `C#m` / `Eb` / `Bbm`."""
    assert global_key, "DCML movement states no global key"
    name = global_key[0].upper() + global_key[1:]
    return name + ("m" if global_key[0].islower() else "")


def _tick(at: Fraction) -> int:
    ticks = at * _TICKS_PER_WHOLE
    assert ticks.denominator == 1, (
        f"position {at} whole notes is {ticks} ticks at ppq {PPQ}: not an integer. Raise PPQ to a "
        f"multiple that holds it; never round a written position")
    return int(ticks)


def _track(events: list) -> mido.MidiTrack:
    """Absolute (tick, order, message) -> a delta-timed track. At one tick the order key puts
    metadata first and a note-off before a note-on, so a repeated pitch never overlaps itself."""
    track = mido.MidiTrack()
    now = 0
    for tick, _order, message in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(message.copy(time=tick - now))
        now = tick
    return track
