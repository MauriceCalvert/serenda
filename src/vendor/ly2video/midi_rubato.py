#!/usr/bin/env python3
# lawcheck: vendored -- ly2video (GPL-3), aspiers/ly2video commit 23f7e5c, scripts/midi-rubato
# MODIFIED by Serenda, 2026-10-05 (GPL-3 s5a): ported to Python 3 and made importable;
# see src/vendor/ly2video/_readme.md for the list.

"""
midi-rubato - inserts tempo change events into a .midi file
Copyright (C) 2013 Adam Spiers <music@adamspiers.org>

This program inserts MIDI tempo changes from a beat map file into a
MIDI file.  A beat map file is a text file with a list of beats, one
per line, where each line is whitespace delimited with the following
fields (doc/beatmap-files.md upstream):

  - label,     e.g. "C5" for the 5th measure of section C
  - section,   e.g. "3" for section C
  - measure,   e.g. "5" for the 5th measure of the section
  - beat,      e.g. "2" for the 2nd beat of the measure
  - timestamp, e.g. "0:02:56.280" for just under 3 minutes
  - beat value numerator and denominator, e.g. "1 1" for a quarter-note beat
  - tempo,     e.g. "60" for 60 beats per minute (omitted on the final beat)

You can generate a beat map file from an .xsc file via the
xsc2beatmap found in the same location as this program.

ly2video's cli calls generate_adjusted_midi_file() in-process (upstream ran this
file as a `midi-rubato` subprocess, which cannot run on Windows); it still runs
standalone as `python -m vendor.ly2video.midi_rubato SRC-MIDI BEATMAP DST-MIDI`.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.
"""

import sys

from fractions import Fraction
from optparse import OptionParser

import mido

from .utils import debug, progress

def parse_args():
    parser = OptionParser("Usage: %prog SRC-MIDI BEATMAP DST-MIDI")

    if len(sys.argv) != 4:
        parser.print_help()
        sys.exit(0)

    src, beatmap, dst = sys.argv[1:]

    return src, beatmap, dst

def main():
    src, beatmap, dst = parse_args()
    generate_adjusted_midi_file(src, dst, beatmap)

def make_time_abs(midiFile):
    """
    Changes the time of all messages to absolute time in ticks
    """
    for track in midiFile.tracks:
        time = 0
        for event in track:
            time += event.time
            event.time = time

def make_time_rel(midiFile):
    """
    Changes the time of all messages to incremental time in ticks
    """
    for track in midiFile.tracks:
        prev_time = 0
        for event in track:
            tmp_time = event.time
            event.time -= prev_time
            prev_time = tmp_time

def get_tempos_from_beatmap(filename, resolution):
    qpms = [ ]  # quarter-notes per minute
    quarter = Fraction(0)
    with open(filename, encoding="utf-8") as beatmap:
        for line in beatmap.readlines():
            fields = line.split()
            label, section, measure, beat, timestamp = fields[0:5]
            beat_value = Fraction(int(fields[5]), int(fields[6]))

            # There is no tempo for the final beat
            if len(fields) == 8:
                bpm = float(fields[7])
                qpm = bpm * beat_value
                tick = round(resolution * quarter)
                qpms.append((tick, bpm, qpm, int(section), int(measure), int(beat)))
                quarter += beat_value
            else:
                break
    return qpms


def new_tempo_event(tick, new_bpm, new_qpm, section, measure, beat):
    debug("inserting %6.2fbpm (%6.2fqpm) @ section %d bar %3d beat %d tick %6d" %
          (new_bpm, new_qpm, section, measure, beat, tick))
    tc = mido.MetaMessage('set_tempo', time=tick, tempo=mido.bpm2tempo(new_qpm))
    # N.B. the midi library's API incorrectly refers to bpm when
    # it actually means qpm:
    return tc

def apply_rubato(tracks, tempos):
    """Splice MIDI tempo change events into control track 0."""
    control = tracks[0]

    # Delete EndOfTrackEvent and anything to the right of it
    # (presumably there shouldn't be anything to the right but you
    # never know).
    for i in range(len(control)):
        event = control[i]
        if event.type == 'end_of_track':
            del control[i:]
            break

    event_index = 0
    while event_index < len(control):
        event = control[event_index]
        debug("%d: existing %s" % (event_index, event))

        # insert any new tempo changes before the current tick
        while True:
            if not tempos:
                break
            next_tempo = tempos[0]
            next_tempo_tick = next_tempo[0]
            if next_tempo_tick > event.time:
                break
            tc = new_tempo_event(*(tempos.pop(0)))
            control.insert(event_index, tc)
            event_index += 1

        # remove any pre-existing SetTempoEvents
        if event.type == 'set_tempo':
            debug("  - dropping SetTempoEvent")
            del control[event_index]
        else:
            event_index += 1

    final_tick = get_final_tick(tracks[1:])
    while tempos:
        next_tempo = tempos[0]
        next_tempo_tick = next_tempo[0]
        if next_tempo_tick > final_tick:
            break # no point appending tempos after we ran out of notes

        tc = new_tempo_event(*(tempos.pop(0)))
        control.append(tc)

    eot = mido.MetaMessage('end_of_track', time=control[-1].time)
    control.append(eot)

def get_final_tick(tracks):
    """The latest absolute tick of any event in ``tracks`` (0 if they hold none).
    Upstream started from None, which Python 3 cannot compare with an int."""
    final_tick = 0
    for track in tracks:
        for event in track:
            if event.time > final_tick:
                final_tick = event.time
    return final_tick

def timestamp_to_secs(timestamp):
    hours, mins, secs = timestamp.split(':')
    return (int(hours)*60 + int(mins))*60.0 + float(secs)

def secs_to_timestamp(secs):
    mins  = int(secs // 60)
    secs  = secs % 60
    hours = mins // 60
    mins  = mins % 60
    return "%d:%02d:%06.3f" % (hours, mins, secs)

def generate_adjusted_midi_file(src, dst, beatmap):
    midiFile = mido.MidiFile(src)
    progress("Read from %s" % src)

    make_time_abs(midiFile)
    beats = get_tempos_from_beatmap(beatmap, midiFile.ticks_per_beat)
    apply_rubato(midiFile.tracks, beats)
    make_time_rel(midiFile)

    midiFile.save(dst)
    progress("Wrote tempo-adjusted tracks to %s" % dst)

if __name__ == '__main__':
    main()
