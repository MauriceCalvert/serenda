import os
from collections import defaultdict
from itertools import groupby
from typing import List, Optional
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
from source.datalayer.db import get_db
from source.datalayer.meta import Meta
from source.datalayer.instrument import Instrument
from source.datalayer.note import Note
from source.datalayer.piece import Piece
from source.datalayer.track import Track
from source.utility.pitchclass import pitch_class

class MidiWriter:
    """
    Class to create a MIDI file from a piece using mido and Barok data layer.
    """

    def __init__(
            self,
            output_folder: str = '.',
            tempo: int = 120
    ) -> None:
        """
        Initializes the WriteMido class.
        Args:
            output_folder (str): The folder where the MIDI file will be saved.
        """
        self.output_folder: str = output_folder
        self.tempo: int = tempo

    def write_piece(self,
                    piece: Piece,
                    file_name: str,
                    timenum: Optional[int] = None,
                    timeden: Optional[int] = None,
                    key: Optional[str] = None,
                    mode: Optional[str] = None):
        # Write an in-memory piece
        midi_file = MidiFile()
        # Always create meta track for tempo (and optionally time sig, key sig)
        meta_track = MidiTrack()
        midi_file.tracks.append(meta_track)
        # Add tempo
        self.add_tempo(meta_track, self.tempo)
        if timenum and timeden:
            self.add_timesig(meta_track, timenum, timeden)
        if key and mode:
            key = pitch_class(key, 'natural')
            self.add_keysig(meta_track, key, mode)
        for track_num in set([n.track for n in piece.notes()]):
            midi_track = MidiTrack()
            midi_file.tracks.append(midi_track)
            # self._write_notes(midi_track, [n for n in piece.notes if n.track == track_num])
            self._add_notes_to_track(midi_track, [n for n in piece.notes() if n.track == track_num])
        # Save the MIDI file
        midi_file_path = os.path.join(self.output_folder, f"{file_name}.midi")
        self._save(midi_file, midi_file_path)

    def write_notes(
            self,
            file_name: str,
            notes: list[Note],
    ) -> None:
        """
        Writes the note CSV file
        """
        file_name = file_name.removesuffix(".mid")
        with open(f"{file_name}.note", "w", encoding="utf-8") as f:
            f.write(f"{Note.csv_header()}\n")
            for n in notes:
                f.write(f"{n.csv}\n")

    def write_midi(
            self,
            file_name: str,
            notes: list[Note],
            timenum: Optional[int] = None,
            timeden: Optional[int] = None,
            key: Optional[str] = None,
            mode: Optional[str] = None,
            instrument: Optional[int] = None) -> None:
        # Create format 1 MIDI file with separate meta and instrument tracks
        midi_file = MidiFile(type=1)
        # Track 0: metadata only
        meta_track = MidiTrack()
        midi_file.tracks.append(meta_track)
        tempo_meta = MetaMessage('set_tempo', tempo=mido.bpm2tempo(self.tempo))
        meta_track.append(tempo_meta)
        if timenum and timeden:
            self.add_timesig(meta_track, timenum, timeden)
        if key and mode:
            key = pitch_class(key, 'natural')
            self.add_keysig(meta_track, key, mode)
        meta_track.append(MetaMessage('end_of_track', time=0))
        # Create separate tracks for each track number in notes
        track_names: list[str] = ['Soprano', 'Bass', 'Alto', 'Tenor']
        for track_num in sorted(set(n.track for n in notes)):
            note_track = MidiTrack()
            midi_file.tracks.append(note_track)
            track_name: str = track_names[track_num] if track_num < len(track_names) else f'Track {track_num}'
            note_track.append(MetaMessage('track_name', name=track_name, time=0))
            if instrument is not None:
                note_track.append(Message('program_change', channel=track_num, program=instrument, time=0))
            track_notes: list[Note] = [n for n in notes if n.track == track_num]
            self._add_notes_to_track(note_track, track_notes, channel=track_num)
            note_track.append(MetaMessage('end_of_track', time=0))
        if not(file_name.endswith(".mid") or file_name.endswith(".midi")):
            file_name += ".midi"
        self._save(midi_file, file_name)

    def _add_meta_messages(self, meta_track: MidiTrack, piece: Piece) -> None:
        """
        Adds tempo, key signature, and time signature meta messages to the track.
        Args:
            meta_track (MidiTrack): The MIDI track for meta messages.
            piece (Piece): The Piece object containing the information.
        """
        # Add tempo meta message
        tempo = Meta.get_by_type(piece=piece.ID, type='tempo')
        if tempo:
            self.add_tempo(meta_track, tempo.value)
        # Add key signature meta message
        pitch = Meta.get_by_type(piece=piece.ID, type='keypitch')
        if pitch:
            pitch = pitch.value
            mode = Meta.get_by_type(piece=piece.ID, type='keymode')
            if mode:
                self.add_keysig(meta_track, pitch, mode.value)
        # Add time signature meta message
        timenum = Meta.get_by_type(piece=piece.ID, type='timenum')
        if timenum:
            timeden = Meta.get_by_type(piece=piece.ID, type='timeden')
            if timeden:
                self.add_timesig(meta_track, timenum.value, timeden.value)

    def add_keysig(self, meta_track: MidiTrack, pitch: str, mode: str):
        if mode == 'minor':
            pitch += 'm'  # Append 'm' for minor keys
        key_meta = MetaMessage(
            'key_signature',
            key=pitch
        )
        meta_track.append(key_meta)

    def add_tempo(self, meta_track: MidiTrack, tempo: int):
        tempo_meta = MetaMessage('set_tempo', tempo=mido.bpm2tempo(tempo))
        meta_track.append(tempo_meta)

    def add_timesig(self, meta_track: MidiTrack, num: int, den: int):
        time_signature_meta = MetaMessage(
            'time_signature',
            numerator=num,
            denominator=den
        )
        meta_track.append(time_signature_meta)

    def _add_tracks_and_notes(self, midi_file: MidiFile, piece: Piece) -> None:
        """
        Adds tracks and notes to the MIDI file for the given piece.
        Args:
            midi_file (MidiFile): The MIDI file to which tracks and notes will be added.
            piece (Piece): The Piece object containing the information.
        """
        # Fetch all tracks for the piece
        tracks = Track.get_for_piece(piece.ID)
        for track in tracks:
            midi_track = MidiTrack()
            midi_file.tracks.append(midi_track)
            instrument = Instrument.get_by_id(track.instrument)
            if not instrument:
                instrument = Instrument.get_by_id(1)
            # Set the program (instrument) change for this track
            midi_track.append(Message('program_change', program=instrument.midiNumber))
            # Add notes to the track
            self._add_notes_to_track(midi_track, track.notes)
            pass

    def _add_notes_to_track(self, midi_track: MidiTrack, notes: list[Note], channel: int = 0) -> None:
        """
        Adds notes to a specific MIDI track.
        Args:
            midi_track (MidiTrack): The MIDI track to which notes will be added.
            notes (list[Note]): Notes where Duration is in whole notes (1.0 = whole note)
            channel (int): MIDI channel for the notes (0-15)
        """
        for i, note in enumerate(notes):
            assert note.Offset >= 0, f"Note {i} has negative Offset: {note.Offset}"
            assert note.Duration > 0, f"Note {i} has non-positive Duration: {note.Duration}"
        events = []
        ticks_per_beat: int = 480  # 480 ticks per quarter note (standard)
        for note in notes:
            # Convert whole notes directly to quarter notes, then to ticks
            # note.Offset and note.Duration are in whole notes
            quarter_notes_offset: float = note.Offset * 4.0  # 1 whole note = 4 quarter notes
            quarter_notes_duration: float = note.Duration * 4.0
            # Convert quarter notes to MIDI ticks
            start_time_ticks: int = int(quarter_notes_offset * ticks_per_beat)
            duration_ticks: int = int(quarter_notes_duration * ticks_per_beat)
            # Create note-on and note-off events
            events.append((start_time_ticks, 'note_on', note.midiNote))
            events.append((start_time_ticks + duration_ticks, 'note_off', note.midiNote))
        # Sort events by time, note_off before note_on for simultaneous events
        events.sort(key=lambda x: (x[0], 0 if x[1] == 'note_off' else 1))
        # Convert absolute times to delta times and add to track
        last_event_time: int = 0
        for event_time, event_type, midi_note in events:
            delta_time: int = event_time - last_event_time
            assert delta_time >= 0, (
                f"Negative delta_time {delta_time} at event_time={event_time}, "
                f"last={last_event_time}, type={event_type}, note={midi_note}"
            )
            if event_type == 'note_on':
                midi_track.append(Message('note_on', channel=channel, note=midi_note, velocity=64, time=delta_time))
            elif event_type == 'note_off':
                midi_track.append(Message('note_off', channel=channel, note=midi_note, velocity=64, time=delta_time))
            last_event_time = event_time

    def _save(self, midi_file: MidiFile, midi_file_path: str):
        midi_file.save(midi_file_path)
