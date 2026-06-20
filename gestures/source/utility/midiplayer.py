import mido
# *MUST* pip install python-rtmidi
import time
import threading
from queue import Queue, Empty
from typing import Tuple, Dict, Set, Optional
from source.datalayer.dynamicquery import dynamic_query
from source.datalayer.db import get_db, open_database
from source.datalayer.meta import Meta
from source.datalayer.piece import Piece
from source.utility.constants import MIDI_INSTRUMENTS

class MidiPlayer:

    def __init__(
            self,
            piece: Piece,
            max_notes: int = 99999
    ) -> None:
        self.piece: Piece = piece
        self.max_notes: int = max_notes
        self.port: Optional[mido.ports.BaseOutput] = None
        self.event_queue: Queue[Tuple[int, int, int, int]] = Queue()
        self.current_time_ms: int = 0
        self.playing: bool = False
        self.sent_channels: Set[int] = set()
        self.instrument_map: Dict[int, Tuple[int, int]] = {}
        self.play_thread: Optional[threading.Thread] = None
        self._prepare_events()
        self._setup_midi_port()

    def play(self, wait: bool = True) -> None:
        if wait:
            self._play_worker()
        else:
            self.play_thread = threading.Thread(target=self._play_worker)
            self.play_thread.start()

    def stop(self) -> None:
        self.playing = False
        if self.play_thread and self.play_thread.is_alive():
            self.play_thread.join()

    def _get_valid_instrument(self, instrument: str) -> str:
        result: str = instrument
        if result not in MIDI_INSTRUMENTS:
            result = MIDI_INSTRUMENTS[0]
        return result

    def _play_worker(self) -> None:
        try:
            self.playing = True
            start_time = time.perf_counter()
            while not self.event_queue.empty() and self.playing:
                current_time = time.perf_counter()
                self.current_time_ms = int((current_time - start_time) * 1000)
                self._process_events()
                if not self.playing:
                    break
        except Exception as e:
            pass
        finally:
            time.sleep(0.5)
            if self.port:
                self.port.close()
            self.playing = False

    def _process_events(self) -> None:
        while True:
            try:
                event: Tuple[int, int, int, int] = self.event_queue.get_nowait()
                event_time_ms: int
                event_type: int
                track: int
                midi_note: int
                event_time_ms, event_type, track, midi_note = event
                if event_time_ms <= self.current_time_ms:
                    channel: int
                    program: int
                    channel, program = self.instrument_map[track]
                    if channel not in self.sent_channels:
                        assert self.port is not None
                        self.port.send(mido.Message('program_change', program=program, channel=channel))
                        self.sent_channels.add(channel)
                    if event_type == 1:
                        assert self.port is not None
                        self.port.send(mido.Message('note_on', note=midi_note, velocity=64, channel=channel))
                    else:
                        assert self.port is not None
                        self.port.send(mido.Message('note_off', note=midi_note, velocity=64, channel=channel))
                else:
                    self.event_queue.put(event)
                    break
            except Exception as e:
                raise

    def _prepare_events(self) -> None:
        tempo = 120
        tracks: set[int] = {0}
        channel_map: Dict[str, Tuple[int, int]] = {}
        piano = MIDI_INSTRUMENTS[0].lower()
        channel_map[piano] = (0, 0)
        self.instrument_map[0] = channel_map[piano]
        try:
            tempo_results = Meta.select(f"select value from tmeta where type='tempo' and piece={piece.ID}")
            tempo: int = tempo_results[0].value if tempo_results else 60
        except Exception as e:
            pass
        try:
            tracks.union([t.number for t in piece.tracks])
        except Exception as e:
            pass
        try:
            instruments = dynamic_query(f"SELECT DISTINCT t.ID, t.instrument FROM tTrack t "
                                        f"WHERE t.piece = {self.piece.ID}")
            self.instrument_map = {}
            next_channel: int = 0
            instrument_name_to_program: Dict[str, int] = {name.lower(): i for i, name in enumerate(MIDI_INSTRUMENTS)}
            for trackinstrument in instruments:
                track_id: int = trackinstrument.ID
                instrument_name: str = MIDI_INSTRUMENTS[trackinstrument.instrument]
                instrument_key: str = instrument_name.lower()
                program: int = instrument_name_to_program.get(instrument_key, 0)
                if instrument_key not in channel_map:
                    if next_channel == 16:
                        raise ValueError("Exceeded 16 MIDI channels")
                    channel_map[instrument_key] = (next_channel, program)
                    next_channel += 1
                self.instrument_map[track_id] = channel_map[instrument_key]
        except Exception as e:
            # print(f"Failed to setup performance: {e}")  # DEBUG
            pass
        notes = self.piece.notes()[:self.max_notes]
        note_events: list[Tuple[int, int, int, int]] = []
        time_per_whole_note_ms: float = 4 * (60000 / tempo)
        for note in notes:
            start_time_ms: int = int(note.Offset * time_per_whole_note_ms)
            end_time_ms: int = int(start_time_ms + (note.Duration * time_per_whole_note_ms))
            note_events.append((start_time_ms, 1, note.track, note.midiNote))
            note_events.append((end_time_ms, 0, note.track, note.midiNote))
        note_events.sort(key=lambda x: (x[0], x[1]))
        event: Tuple[int, int, int, int]
        for event in note_events:
            self.event_queue.put(event)

    def _setup_midi_port(self) -> None:
        try:
            output_names: list[str] = mido.get_output_names()
            # print(f"Available MIDI outputs: {output_names}")  # DEBUG
            port_name: Optional[str] = next((name for name in output_names if 'Microsoft GS Wavetable Synth' in name),
                                            None)
            if port_name is None:
                print("ERROR: Microsoft GS Wavetable Synth not found")  # DEBUG
                raise RuntimeError('Microsoft GS Wavetable Synth not found')
            self.port = mido.open_output(port_name)
            # print(f"Opened MIDI port: {port_name}")  # DEBUG
        except Exception as e:
            print(f"Failed to open MIDI port: {e}")  # DEBUG
            raise  # Re-raise instead of pass

def play(piece: Piece, wait: bool = True) -> MidiPlayer:
    player: MidiPlayer = MidiPlayer(piece)
    player.play(wait)
    return player

if __name__ == '__main__':
    open_database('pc', 'mozart')
    piece: Piece = Piece.get_by_id(9)
    player: MidiPlayer = play(piece, wait=False)
    time.sleep(3)
    player.stop()
