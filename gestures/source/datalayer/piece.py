from ctypes import HRESULT
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import Optional, Tuple, List
from source.datalayer.basemodel import BaseModel
from source.datalayer.chord import chordify
from source.datalayer.meta import Meta
from source.datalayer.note import Note
from source.datalayer.track import Track
from source.utility.barbeatfromoffset import bar_beat_from_offset
from source.utility.constants import MIDI_LOWEST, MIDI_HIGHEST
from source.utility.meter import infer_meter, is_suspect_time_signature
from source.utility.quantise import quantise_duration, quantise_offset, quantise_note, MIN_DURATION, MAX_DURATION
from source.utility.utilities import clamp

@dataclass
class Piece(BaseModel):
    """
    Represents a piece of polyphonic music
    """
    sourceFile: str
    origin: Optional[str] = None
    path: Optional[str] = None
    file: Optional[str] = None
    composer: Optional[int] = None
    instrument: Optional[int] = None
    transposed: int = 0  # used by transpositions()
    table_name = 'tPiece'
    fields = ('sourceFile', 'origin', 'path', 'file', 'composer')
    chunk: int = -1  # used by vocabulary and trainer.build_datasets
    _melody: Optional[list[Note]] = None
    _inferred_time_signature: Optional[Tuple[int, int]] = None

    def __init__(
        self,
        sourceFile: str = None,
        origin: Optional[str] = None,
        path: Optional[str] = None,
        file: Optional[str] = None,
        composer: Optional[int] = None,
        ID: Optional[int] = None
    ):
        super().__init__(sourceFile=sourceFile, origin=origin, path=path, file=file, composer=composer, ID=ID)
        if sourceFile is not None:
            if not isinstance(sourceFile, (str, PurePath)):
                raise ValueError(f"Invalid sourceFile type: {type(sourceFile)}. Must be str or PurePath.")
        self.set_file_path()
        self._notes: list[Note] = []
        self._tracks: list[Track] = []
        self._metas: list[Meta] = []

    def __repr__(self):
        note_text: str = f" {len(self._notes)} notes" if self._notes else "[No notes yet]"
        return f'{self.ID} {self.sourceFile}{note_text}'

    def __str__(self):
        return self.__repr__()

    def _get_meta(self, type: str):
        if self._metas:
            ml: list[Meta] = [m for m in self._metas if m.type == type]
            if len(ml) > 0:
                return ml[0]
        result = Meta.get_by_type(self.ID, type)
        if result:
            self._metas.append(result)
        return result

    def _load_raw_notes(self) -> List[Note]:
        """Load notes without normalisation for meter inference."""
        try:
            sql = f"""
                SELECT n.*
                  FROM tnote n
                       INNER JOIN
                       ttrack t ON n.track = t.ID
                 WHERE t.piece = {self.ID}
                 AND midiNote >= {MIDI_LOWEST}
                 AND midiNote <= {MIDI_HIGHEST}
                 ORDER BY rawoffset, -midinote, rawduration;
            """
            notes: List[Note] = Note.select(sql)
            for note in notes:
                note.Offset = note.rawOffset
                note.Duration = note.rawDuration
            return notes
        except Exception:
            return []

    def add(self):
        """
        Add this Piece to the database
        """
        assert self._ID is None, "Can't add existing piece"
        assert self._tracks is not None, "Add failed, no tracks"
        super().add()
        notes: list[Note] = []
        for track in self._tracks:
            track.piece = self.ID
            track.add()
            for note in track._notes:
                note.track = track.ID
                note.add()
            notes += track._notes
        self.set_notes(notes)
        for meta in self._metas:
            meta.piece = self.ID
            meta.add()
        pass

    def append(self, notes: list[Note]):
        """
        Add notes to existing piece
        """
        offset: float = 0
        previous: Note
        if self._notes:
            previous = self._notes[-1]
            offset: float = previous.Offset + max(previous.Duration, previous.Length)
        else:
            previous = notes[0]
        for note in notes:
            note.Offset = note.Offset + offset
            note.bar, note.beat = bar_beat_from_offset(4, 4, note.Offset)
            self._notes.append(note)

    def clone(self):
        """
        Make a deep clone of the piece
        """
        result: Piece = Piece(self.sourceFile, self.origin, self.path, self.file, self.composer)
        result.ID = self.ID
        tracks: dict[int, Track] = {}
        for track in self.tracks:
            result._tracks.append(track.clone())
            tracks[track.ID] = track
        notes: list[Note] = []
        for note in self.notes():
            cloned: Note = note.clone()
            notes.append(cloned)
            tracks[note.track]._notes.append(cloned)
        result._notes = notes
        return result

    @property
    def composer_name(self) -> str:
        meta: Meta = self._get_meta("composer")
        if meta is None:
            return "Unknown"
        else:
            return meta.value

    def fix_anacrusis(self):
        anacrusis: float = self.notes()[0].Offset
        if anacrusis == 0.0:
            return
        for n in self.notes():
            n.Offset -= anacrusis
            n.rawOffset -= anacrusis

    @staticmethod
    def from_notes(note_file: str) -> "Piece":
        lines: list[str] = Path(note_file).read_text().splitlines()
        fields: list[str] = []
        notes: list[Note] = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts: list[str] = line.split(",")
            if not fields:
                fields = parts
                continue
            row: dict[str, str] = {fields[i]: parts[i] for i in range(len(fields))}
            offset: float = float(row["offset"])
            duration: float = float(row["duration"])
            midi: int = int(row["midi"])
            length: float = float(row["length"]) if row.get("length") else None
            bar: int = int(row["bar"]) if row.get("bar") else None
            beat: float = float(row["beat"]) if row.get("beat") else None
            lyric: str = row.get("lyric") or None
            note: Note = Note(
                midiNote=midi,
                Offset=offset,
                Duration=duration,
                bar=bar,
                beat=beat
            )
            note.Length = length
            note.lyric = lyric
            notes.append(note)
        result: Piece = Piece()
        result.set_notes(notes)
        return result

    @classmethod
    def get_by_source_file(cls, source_file: str, origin: str = 'midi') -> Optional['Piece']:
        sf: str = source_file.replace("'", "''")
        rg: str = origin.replace("'", "''")
        query: str = f"SELECT * FROM {cls.table_name} WHERE sourceFile = '{sf}' AND origin = '{rg}'"
        result = cls.select(query)
        if len(result) == 0:
            return None
        return result[0]

    @property
    def highest(self) -> Note:
        return max(self.notes(), key=lambda note: note.midiNote, default=None)

    @property
    def infer_signature(self) -> Optional[Tuple[str, str]]:
        key = self._get_meta("inferpitch")
        mode = self._get_meta("infermode")
        return (key.value, mode.value) if key and mode else None

    @property
    def key_signature(self) -> Optional[Tuple[str, str]]:
        key = self._get_meta("keypitch")
        mode = self._get_meta("keymode")
        return (key.value, mode.value) if key and mode else None

    @property
    def longest(self) -> Note:
        return max(self.notes(), key=lambda note: note.Duration, default=None)

    def melody(self) -> list[Note]:
        result: list[Note] = self._melody
        if result is None:
            from source.utility.melody import extract_melody
            result: list[Note] = extract_melody(self)
        return result

    def normalise(self):
        """
        Set auxiliary note fields: Bar, Beat and Length (done by chordify)
        """
        notes = sorted(self._notes, key=lambda x: (x.Offset, -x.midiNote, x.Duration))
        # make absolutely sure the midi values are unique at a given offset
        prev_note: Note = None
        num, den = self.time_signature
        result: list[Note] = []
        for note in notes:
            if prev_note:
                if note.midiNote == prev_note.midiNote and note.Offset == prev_note.Offset:
                    continue
                note.Semitones = note.midiNote - prev_note.midiNote
            note.bar, note.beat = bar_beat_from_offset(num, den, note.Offset)
            result.append(note)
            prev_note = note
        result[0].Semitones = 0
        chordify(result)
        self._notes = result

    def notes(self) -> list[Note]:
        """
        Load a piece's notes from the database.
        Quantise durations and offsets, in whole notes.
        Normalise to set auxiliary fields.
        """
        if not self._notes:
            self._notes = []
            try:
                sql = f"""
                    SELECT n.*
                      FROM tnote n
                           INNER JOIN
                           ttrack t ON n.track = t.ID
                     WHERE t.piece = {self.ID}
                     AND midiNote >= {MIDI_LOWEST}            
                     AND midiNote <= {MIDI_HIGHEST}
                     ORDER BY rawoffset, -midinote, rawduration;            
                """
                notes: list[Note] = Note.select(sql)
                num, den = self.time_signature
                shift: float = notes[0].rawOffset
                for note in notes:
                    raw_offset: float = note.rawOffset - shift
                    quantized_offset, quantized_duration = quantise_note(
                        raw_offset, note.rawDuration, num, den
                    )
                    assert quantized_offset >= 0, f"Note {note.ID} has negative Offset: {quantized_offset}"
                    note.Offset = quantized_offset
                    note.Duration = clamp(quantized_duration, MIN_DURATION, MAX_DURATION)
                self._notes = notes
                self.normalise()
            except Exception as e:
                print(f"In {self.file} notes failed {e}")
        return self._notes

    def set_file_path(self):
        # Ensure cross-platform compatibility
        p = Path(str(self.sourceFile))  # Convert PurePath or str to Path
        self.file = p.name
        self.path = str(p.parent)

    def set_notes(self, notes: list[Note]) -> None:
        """
        Replace the piece's notes with a new set of notes.
        """
        if not isinstance(notes, list) or not all(isinstance(note, Note) for note in notes):
            raise ValueError("Notes must be a list of Note instances.")
        track_numbers = sorted(set(n.track for n in notes))
        self._tracks = [Track(number=tn, instrument=0) for tn in track_numbers]
        result: list[Note] = []
        for n in sorted(notes, key=lambda x: (x.Offset, -x.midiNote, x.Duration)):
            note: Note = n.clone()
            result.append(note)
        self._notes = result
        self._melody = None
        self.normalise()

    @property
    def shortest(self) -> Note:
        return min(self.notes(), key=lambda note: note.Duration, default=None)

    @property
    def time_signature(self) -> Tuple[int, int]:
        """Return time signature, inferring from notes if MIDI metadata is suspect."""
        if self._ID is None:
            self._inferred_time_signature = (4,4)
        if self._inferred_time_signature is not None:
            return self._inferred_time_signature
        num: int = 0
        den: int = 0
        try:
            num = int(self._get_meta("timenum").value)
            den = int(self._get_meta("timeden").value)
        except Exception as e:
            if str(e) == 'DatabaseManager has not been initialized. Call `open_database` first.':
                raise
        if is_suspect_time_signature(num, den):
            notes = self._notes if self._notes else self._load_raw_notes()
            if notes:
                self._inferred_time_signature = infer_meter(notes)
                # id: int = 0 if self._ID is None else self._ID
                # file: str = "" if self.file is None else self.file
                # print(f"Piece {id} {file} has silly time signature {num}:{den}. "
                #       f"Inferred time signature: {self._inferred_time_signature}")
                return self._inferred_time_signature
        return (num, den)

    @property
    def tracks(self) -> list[Track]:
        if not self._tracks:
            sql = f"SELECT * from ttrack WHERE piece = {self.ID}"
            tracks: list[Track] = Track.select(sql)
            self._tracks = tracks
        return self._tracks
