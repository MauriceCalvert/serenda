import os
import xml.etree.ElementTree as ET
from collections import defaultdict
from typing import Optional
from source.datalayer.note import Note
from source.datalayer.piece import Piece
from source.utility.pitchclass import pitch_class
DIVISIONS_PER_QUARTER: int = 480
QUARTER_NOTES_PER_WHOLE: int = 4
MIDI_NOTES_PER_OCTAVE: int = 12

class MusicXmlWriter:

    def __init__(
            self,
            output_folder: str = '.',
            tempo: int = 120
    ) -> None:
        assert os.path.isdir(output_folder), f"Output folder {output_folder} does not exist"
        assert tempo > 0, f"Tempo must be positive, got {tempo}"
        self.output_folder: str = output_folder
        self.tempo: int = tempo

    def _add_attributes(
            self,
            measure: ET.Element,
            divisions: int,
            timenum: Optional[int],
            timeden: Optional[int],
            key: Optional[str],
            mode: Optional[str],
            use_bass_clef: bool = False
    ) -> None:
        assert divisions > 0, f"Divisions must be positive, got {divisions}"
        attributes: ET.Element = ET.SubElement(measure, 'attributes')
        divisions_elem: ET.Element = ET.SubElement(attributes, 'divisions')
        divisions_elem.text = str(divisions)
        if key is not None and mode is not None:
            assert mode in ['major', 'minor'], f"Mode must be 'major' or 'minor', got {mode}"
            key_elem: ET.Element = ET.SubElement(attributes, 'key')
            fifths_map: dict[str, int] = {
                'C': 0, 'G': 1, 'D': 2, 'A': 3, 'E': 4, 'B': 5, 'F#': 6, 'C#': 7,
                'F': -1, 'Bb': -2, 'Eb': -3, 'Ab': -4, 'Db': -5, 'Gb': -6, 'Cb': -7
            }
            fifths: int = fifths_map.get(key, 0)
            if mode == 'minor':
                fifths = (fifths - 3) % 12
                if fifths > 6:
                    fifths -= 12
            fifths_elem: ET.Element = ET.SubElement(key_elem, 'fifths')
            fifths_elem.text = str(fifths)
        if timenum is not None and timeden is not None:
            assert timenum > 0, f"Time signature numerator must be positive, got {timenum}"
            assert timeden > 0, f"Time signature denominator must be positive, got {timeden}"
            time: ET.Element = ET.SubElement(attributes, 'time')
            beats: ET.Element = ET.SubElement(time, 'beats')
            beats.text = str(timenum)
            beat_type: ET.Element = ET.SubElement(time, 'beat-type')
            beat_type.text = str(timeden)
        clef: ET.Element = ET.SubElement(attributes, 'clef')
        sign: ET.Element = ET.SubElement(clef, 'sign')
        sign.text = 'F' if use_bass_clef else 'G'
        line: ET.Element = ET.SubElement(clef, 'line')
        line.text = '4' if use_bass_clef else '2'

    def _add_direction(
            self,
            measure: ET.Element,
            tempo: int
    ) -> None:
        assert tempo > 0, f"Tempo must be positive, got {tempo}"
        direction: ET.Element = ET.SubElement(measure, 'direction')
        direction.set('placement', 'above')
        direction_type: ET.Element = ET.SubElement(direction, 'direction-type')
        metronome: ET.Element = ET.SubElement(direction_type, 'metronome')
        beat_unit: ET.Element = ET.SubElement(metronome, 'beat-unit')
        beat_unit.text = 'quarter'
        per_minute: ET.Element = ET.SubElement(metronome, 'per-minute')
        per_minute.text = str(tempo)
        sound: ET.Element = ET.SubElement(direction, 'sound')
        sound.set('tempo', str(tempo))

    def _add_whole_rest(
            self,
            measure: ET.Element,
            timenum: int,
            timeden: int
    ) -> None:
        measure_duration = int((timenum / timeden) * QUARTER_NOTES_PER_WHOLE * DIVISIONS_PER_QUARTER)
        note: ET.Element = ET.SubElement(measure, 'note')
        rest: ET.Element = ET.SubElement(note, 'rest')
        rest.set('measure', 'yes')
        duration: ET.Element = ET.SubElement(note, 'duration')
        duration.text = str(measure_duration)
        voice_elem: ET.Element = ET.SubElement(note, 'voice')
        voice_elem.text = '1'

    def _add_note(
            self,
            measure: ET.Element,
            midi_note: int,
            duration_divisions: int,
            is_chord_member: bool = False,
            lyric: Optional[str] = None,
            use_flats: bool = False
    ) -> None:
        assert 0 <= midi_note < 128, f"MIDI note must be in range 0-127, got {midi_note}"
        assert duration_divisions > 0, f"Duration must be positive, got {duration_divisions}"
        note: ET.Element = ET.SubElement(measure, 'note')
        if is_chord_member:
            ET.SubElement(note, 'chord')
        pitch: ET.Element = ET.SubElement(note, 'pitch')
        step: str
        alter: int
        step, alter = self._midi_to_pitch(midi_note, use_flats)
        step_elem: ET.Element = ET.SubElement(pitch, 'step')
        step_elem.text = step
        if alter != 0:
            alter_elem: ET.Element = ET.SubElement(pitch, 'alter')
            alter_elem.text = str(alter)
        octave: ET.Element = ET.SubElement(pitch, 'octave')
        octave.text = str((midi_note - 12) // 12)
        duration: ET.Element = ET.SubElement(note, 'duration')
        duration.text = str(duration_divisions)
        voice_elem: ET.Element = ET.SubElement(note, 'voice')
        voice_elem.text = '1'
        note_type: ET.Element = ET.SubElement(note, 'type')
        note_type.text = self._duration_to_type(duration_divisions)
        if lyric is not None and not is_chord_member:
            assert len(lyric) > 0, "Lyric text cannot be empty"
            lyric_elem: ET.Element = ET.SubElement(note, 'lyric')
            lyric_elem.set('number', '1')
            lyric_elem.set('justify', 'left')
            syllabic: ET.Element = ET.SubElement(lyric_elem, 'syllabic')
            syllabic.text = 'single'
            text_elem: ET.Element = ET.SubElement(lyric_elem, 'text')
            text_elem.text = lyric

    def _calculate_measure_duration(
            self,
            timenum: int,
            timeden: int
    ) -> float:
        assert timenum > 0, f"Time signature numerator must be positive, got {timenum}"
        assert timeden > 0, f"Time signature denominator must be positive, got {timeden}"
        return (timenum / timeden) * QUARTER_NOTES_PER_WHOLE / QUARTER_NOTES_PER_WHOLE

    def _duration_to_type(
            self,
            duration_divisions: int
    ) -> str:
        assert duration_divisions > 0, f"Duration must be positive, got {duration_divisions}"
        whole: int = DIVISIONS_PER_QUARTER * QUARTER_NOTES_PER_WHOLE
        if duration_divisions >= whole:
            return 'whole'
        elif duration_divisions >= whole // 2:
            return 'half'
        elif duration_divisions >= whole // 4:
            return 'quarter'
        elif duration_divisions >= whole // 8:
            return 'eighth'
        elif duration_divisions >= whole // 16:
            return '16th'
        elif duration_divisions >= whole // 32:
            return '32nd'
        else:
            return '64th'

    def _group_notes_by_measure(
            self,
            notes: list[Note],
            timenum: int,
            timeden: int,
            upbeat: float = 0.0
    ) -> dict[int, list[Note]]:
        assert timenum > 0, f"Time signature numerator must be positive, got {timenum}"
        assert timeden > 0, f"Time signature denominator must be positive, got {timeden}"
        assert upbeat >= 0, f"Upbeat must be non-negative, got {upbeat}"
        measure_duration: float = self._calculate_measure_duration(timenum, timeden)
        measures: dict[int, list[Note]] = defaultdict(list)
        n: Note
        for n in notes:
            if n.midiNote == 0:
                continue
            if upbeat > 0 and n.Offset < upbeat:
                measure_number: int = 0
            else:
                adjusted_offset: float = n.Offset - upbeat if upbeat > 0 else n.Offset
                measure_number = int(adjusted_offset / measure_duration) + 1
            measures[measure_number].append(n)
        return measures

    def _add_barline(
            self,
            measure: ET.Element,
            location: str,
            bar_style: str,
            repeat_direction: Optional[str] = None
    ) -> None:
        assert location in ['left', 'right'], f"Invalid barline location: {location}"
        barline: ET.Element = ET.SubElement(measure, 'barline', location=location)
        style: ET.Element = ET.SubElement(barline, 'bar-style')
        style.text = bar_style
        if repeat_direction is not None:
            assert repeat_direction in ['forward', 'backward'], f"Invalid repeat direction: {repeat_direction}"
            repeat: ET.Element = ET.SubElement(barline, 'repeat', direction=repeat_direction)

    def _midi_to_pitch(
            self,
            midi_note: int,
            use_flats: bool = False
    ) -> tuple[str, int]:
        assert 0 <= midi_note < 128, f"MIDI note must be in range 0-127, got {midi_note}"
        if use_flats:
            names: list[tuple[str, int]] = [
                ('C', 0), ('D', -1), ('D', 0), ('E', -1), ('E', 0), ('F', 0),
                ('G', -1), ('G', 0), ('A', -1), ('A', 0), ('B', -1), ('B', 0)
            ]
        else:
            names = [
                ('C', 0), ('C', 1), ('D', 0), ('D', 1), ('E', 0), ('F', 0),
                ('F', 1), ('G', 0), ('G', 1), ('A', 0), ('A', 1), ('B', 0)
            ]
        return names[midi_note % MIDI_NOTES_PER_OCTAVE]

    def write_midi_notes(
            self,
            file_name: str,
            notes: list[Note],
            timenum: Optional[int] = None,
            timeden: Optional[int] = None,
            key: Optional[str] = None,
            mode: Optional[str] = None,
            instrument_name: Optional[str] = None,
            midi_program: Optional[int] = None
    ) -> None:
        assert len(file_name) > 0, "File name cannot be empty"
        assert len(notes) > 0, "Notes list cannot be empty"
        if timenum is None:
            timenum = 4
        if timeden is None:
            timeden = 4
        if key is not None and mode is not None:
            key = pitch_class(key, 'natural')
        root: ET.Element = ET.Element('score-partwise', version='4.0')
        part_list: ET.Element = ET.SubElement(root, 'part-list')
        score_part: ET.Element = ET.SubElement(part_list, 'score-part', id='P1')
        part_name: ET.Element = ET.SubElement(score_part, 'part-name')
        part_name.text = instrument_name if instrument_name else 'Music'
        # Add MIDI instrument specification
        if midi_program is not None:
            score_instr: ET.Element = ET.SubElement(score_part, 'score-instrument', id='P1-I1')
            instr_name: ET.Element = ET.SubElement(score_instr, 'instrument-name')
            instr_name.text = instrument_name if instrument_name else 'Piano'
            midi_instr: ET.Element = ET.SubElement(score_part, 'midi-instrument', id='P1-I1')
            midi_channel: ET.Element = ET.SubElement(midi_instr, 'midi-channel')
            midi_channel.text = '1'
            midi_prog: ET.Element = ET.SubElement(midi_instr, 'midi-program')
            midi_prog.text = str(midi_program + 1)  # MusicXML uses 1-indexed
        part: ET.Element = ET.SubElement(root, 'part', id='P1')
        sorted_notes: list[Note] = sorted(notes, key=lambda n: (n.Offset, -n.midiNote))
        measures: dict[int, list[Note]] = self._group_notes_by_measure(sorted_notes, timenum, timeden)
        measure_num: int
        for measure_num in sorted(measures.keys()):
            measure: ET.Element = ET.SubElement(part, 'measure', number=str(measure_num))
            if measure_num == 1:
                self._add_attributes(measure, DIVISIONS_PER_QUARTER, timenum, timeden, key, mode)
                self._add_direction(measure, self.tempo)
            grouped_notes = sorted(measures[measure_num], key=lambda x: (x.Offset, -x.midiNote))
            prev_offset = None
            n: Note
            for n in grouped_notes:
                duration_divisions: int = int(n.Duration * QUARTER_NOTES_PER_WHOLE * DIVISIONS_PER_QUARTER)
                lyric: Optional[str] = n.lyric if hasattr(n, 'lyric') else None
                is_chord = prev_offset is not None and abs(n.Offset - prev_offset) < 0.001
                self._add_note(measure, n.midiNote, duration_divisions, is_chord, lyric)
                prev_offset = n.Offset
        tree: ET.ElementTree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        file_path: str = os.path.join(self.output_folder, f"{file_name}.musicxml")
        tree.write(file_path, encoding='utf-8', xml_declaration=True)

    def write_piece(
            self,
            piece: Piece,
            file_name: str,
            timenum: Optional[int] = None,
            timeden: Optional[int] = None,
            key: Optional[str] = None,
            mode: Optional[str] = None,
            upbeat: float = 0.0,
            sections: Optional[list[tuple[str, bool, float]]] = None
    ) -> None:
        assert len(file_name) > 0, "File name cannot be empty"
        all_notes: list[Note] = piece.notes()
        assert len(all_notes) > 0, "Piece has no notes"
        if timenum is None:
            timenum = 4
        if timeden is None:
            timeden = 4
        if sections is None:
            sections = []
        flat_keys_major: set[str] = {'F', 'Bb', 'Eb', 'Ab', 'Db', 'Gb', 'Cb'}
        flat_keys_minor: set[str] = {'D', 'G', 'C', 'F', 'Bb', 'Eb', 'Ab'}
        if mode == 'minor':
            use_flats: bool = key in flat_keys_minor if key else False
        else:
            use_flats = key in flat_keys_major if key else False
        if key is not None and mode is not None:
            key = pitch_class(key, 'natural')
        measure_duration: float = self._calculate_measure_duration(timenum, timeden)
        repeat_starts: set[int] = set()
        repeat_ends: set[int] = set()
        for i, (label, repeat, start_offset) in enumerate(sections):
            if repeat:
                if upbeat > 0 and start_offset < upbeat:
                    start_measure: int = 0
                else:
                    adjusted: float = start_offset - upbeat if upbeat > 0 else start_offset
                    start_measure = int(adjusted / measure_duration) + 1
                repeat_starts.add(start_measure)
                if i + 1 < len(sections):
                    next_offset: float = sections[i + 1][2]
                    if upbeat > 0:
                        next_adjusted: float = next_offset - upbeat
                        end_measure: int = int(next_adjusted / measure_duration)
                    else:
                        end_measure = int(next_offset / measure_duration)
                else:
                    max_offset: float = max(n.Offset for n in all_notes)
                    if upbeat > 0:
                        end_measure = int((max_offset - upbeat) / measure_duration) + 1
                    else:
                        end_measure = int(max_offset / measure_duration) + 1
                repeat_ends.add(end_measure)
        root: ET.Element = ET.Element('score-partwise', version='4.0')
        track_numbers: list[int] = sorted(set([n.track for n in all_notes]))
        part_list: ET.Element = ET.SubElement(root, 'part-list')
        track_idx: int
        for track_idx, _ in enumerate(track_numbers):
            score_part: ET.Element = ET.SubElement(part_list, 'score-part', id=f'P{track_idx + 1}')
            part_name: ET.Element = ET.SubElement(score_part, 'part-name')
            part_name.text = f'Part {track_idx + 1}'
        max_offset: float = max(n.Offset for n in all_notes)
        if upbeat > 0:
            max_measure: int = int((max_offset - upbeat) / measure_duration) + 1
            min_measure: int = 0
        else:
            max_measure = int(max_offset / measure_duration) + 1
            min_measure = 1
        track_num: int
        for track_idx, track_num in enumerate(track_numbers):
            part: ET.Element = ET.SubElement(root, 'part', id=f'P{track_idx + 1}')
            track_notes: list[Note] = [n for n in all_notes if n.track == track_num]
            sorted_notes: list[Note] = sorted(track_notes, key=lambda n: (n.Offset, n.midiNote))
            measures: dict[int, list[Note]] = self._group_notes_by_measure(sorted_notes, timenum, timeden, upbeat)
            measure_num: int
            for measure_num in range(min_measure, max_measure + 1):
                measure: ET.Element = ET.SubElement(part, 'measure', number=str(measure_num))
                if measure_num == min_measure:
                    use_bass_clef: bool = track_idx == 1
                    self._add_attributes(measure, DIVISIONS_PER_QUARTER, timenum, timeden, key, mode, use_bass_clef)
                    if track_idx == 0:
                        self._add_direction(measure, self.tempo)
                if measure_num in repeat_starts:
                    self._add_barline(measure, 'left', 'heavy-light', 'forward')
                if measure_num not in measures:
                    self._add_whole_rest(measure, timenum, timeden)
                else:
                    grouped_notes = sorted(measures[measure_num], key=lambda x: (x.Offset, -x.midiNote))
                    prev_offset = None
                    for n in grouped_notes:
                        duration_divisions: int = int(n.Duration * QUARTER_NOTES_PER_WHOLE * DIVISIONS_PER_QUARTER)
                        lyric: Optional[str] = n.lyric if hasattr(n, 'lyric') else None
                        is_chord = prev_offset is not None and abs(n.Offset - prev_offset) < 0.001
                        self._add_note(measure, n.midiNote, duration_divisions, is_chord, lyric, use_flats)
                        prev_offset = n.Offset
                if measure_num in repeat_ends:
                    self._add_barline(measure, 'right', 'light-heavy', 'backward')
        tree: ET.ElementTree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        file_path: str = os.path.join(self.output_folder, f"{file_name}.musicxml")
        tree.write(file_path, encoding='utf-8', xml_declaration=True)
