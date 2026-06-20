import os
from typing import Dict, Tuple
import mido
from source.datalayer.db import open_database
from source.datalayer.instrument import Instrument
from source.datalayer.note import Note
from source.datalayer.piece import Piece
from source.datalayer.track import Track
from source.utility.barbeatfromoffset import bar_beat_from_offset
from source.utility.constants import MIDI_INSTRUMENTS
from source.utility.meter import infer_meter
from source.utility.quantise import quantise_note, MIN_DURATION, MAX_DURATION
from source.utility.utilities import clamp

class ReadMIDI:
    tempos: list[int]
    ppqn: int

    def read_midi(self, filepath: str, origin: str = "midi") -> Piece:
        filepath = filepath
        midi_file = mido.MidiFile(filepath)
        self.ppqn = midi_file.ticks_per_beat
        self.tempos = []
        time_qn = 0
        instrument_name = MIDI_INSTRUMENTS[0]  # Acoustic Grand Piano by default
        notes_to_insert = []
        tracks: list[Track] = []
        all_notes: list[Note] = []
        for i, track in enumerate(midi_file.tracks):
            time_ticks = 0
            active_notes: Dict[int, float] = {}
            track_notes: list[Tuple[float, float, int]] = []  # time, duration, midinote'
            for msg in track:
                time_ticks += msg.time
                time_qn = time_ticks / self.ppqn
                if isinstance(msg, mido.Message):
                    if msg.type == 'program_change':
                        if 0 <= msg.program < len(MIDI_INSTRUMENTS):
                            instrument_name = MIDI_INSTRUMENTS[msg.program]
                    elif msg.type in ['note_on', 'note_off']:
                        if hasattr(msg, 'channel') and msg.channel == 9:
                            continue  # percussion
                        self._handle_note_event(msg, time_qn, active_notes, track_notes)
                elif isinstance(msg, mido.MetaMessage):
                    self._handle_meta_message(msg, time_qn)
                else:
                    pass
            for note, start_time in active_notes.items():  # Cleanup hanging notes
                track_notes.append((start_time, time_qn - start_time, note))
            if len(track_notes) > 0:
                instrument = Instrument.get_by_name(instrument_name)
                track = Track(piece=None, number=i, name=None, instrument=instrument.ID)
                notes: list[Note] = []
                for start_time, duration, midi_note in track_notes:
                    start_whole: float = start_time / 4
                    duration_whole: float = duration / 4
                    note: Note = Note(
                        track=track.number,
                        midiNote=midi_note,
                        Offset=start_whole,
                        Duration=duration_whole,
                        rawOffset = start_whole,
                        rawDuration = duration_whole
                    )
                    notes.append(note)
                track.notes = notes
                tracks.append(track)    
                all_notes.extend(notes)
        piece: Piece = Piece()
        piece.set_notes(all_notes)
        num: int
        den: int
        num, den = infer_meter(piece.notes())
        for note in piece.notes():
            quantized_offset, quantized_duration = quantise_note(
                note.rawOffset, note.rawDuration, num, den
            )
            assert quantized_offset >= 0, f"Note {note.ID} has negative Offset: {quantized_offset}"
            note.Offset = quantized_offset
            note.Duration = clamp(quantized_duration, MIN_DURATION, MAX_DURATION)
            note.bar, note.beat = bar_beat_from_offset(num, den, note.Offset)
        tempo: int = self.calculate_tempo(piece.notes())
        return piece

    def calculate_tempo(self, notes: list[Note]) -> int:
        start = 0
        total = 0
        tempos = 0
        if len(self.tempos) < 1:
            result = 0
        elif len(self.tempos) == 1:
            result = int(self.tempos[0][1])
        else:
            for time, tempo in self.tempos:
                if 20 <= tempo <= 300:
                    alive = time - start
                    if alive > 0:
                        total += alive * tempo
                        tempos += 1
                    start = time
            result = int(total / ((notes[-1:][0].rawOffset + notes[-1:][0].rawDuration) * 4))
        if result < 20 or result > 300:
            result = 0
        return result

    def _handle_note_event(self, msg, time_qn, active_notes, track_notes):
        if msg.type == 'note_on' and msg.velocity > 0:
            active_notes[msg.note] = time_qn
        elif msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0):
            if msg.note in active_notes:
                start_time = active_notes.pop(msg.note)
                duration = time_qn - start_time
                assert duration >= 0,f"Illegal note duration {duration}"
                if duration == 0:
                    return
                track_notes.append((start_time, duration, msg.note))

    def _handle_meta_message(self, msg, time_qn):
        try:
            if msg.type == 'set_tempo':
                tempo = mido.tempo2bpm(msg.tempo)
                self.tempos.append((time_qn, tempo))
        except Exception:
            pass
