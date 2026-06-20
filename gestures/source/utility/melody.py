"""Melody extraction using Integer Linear Programming."""
from dataclasses import dataclass
from typing import Dict, List, Tuple
from ortools.sat.python import cp_model
from source.datalayer.chord import Chord, chordify
from source.datalayer.db import open_database
from source.datalayer.note import Note
from source.datalayer.piece import Piece
from source.utility.barbeatfromoffset import bar_beat_from_offset
from source.utility.midinotename import midi_to_note_octave
from source.utility.progress import Progress
ACCOMPANIMENT_CEILING: int = 65
ACCOMPANIMENT_MAX_DURATION: float = 0.15
EPS_WN: float = 1e-6
MAX_INTERVAL_SEMITONES: int = 24
MIN_MELODY_MIDI: int = 55
OCTAVE_SEMITONES: int = 12
OFFSET_TOLERANCE: float = 1e-3

@dataclass(frozen=True)
class MelodyILPConfig:
    """Configuration for melody extraction ILP solver."""
    allow_overlap_wn: float = 0.0
    beat_weight: float = 0.25
    duration_weight: float = -5.0
    edge_limit_per_note: int = 8
    indegree_cap_per_note: int | None = 4
    interval_penalty: float = 0.5
    max_gap_wn: float = 1.0
    max_paths: int = 1
    max_switches_per_bar: int | None = None
    octave_jump_penalty: float = 10.0
    pitch_weight: float = 10000.0

class Melody:
    """Extract monophonic melody from polyphonic piece using ILP."""

    def __init__(
        self,
        piece: Piece,
        config: MelodyILPConfig = None,
        tempo: int = 120
    ) -> None:
        self.piece: Piece = piece
        self.config: MelodyILPConfig = config if config else MelodyILPConfig()
        self.tempo: int = tempo
        self.tempo_scale: int = 1
        self._validate_config()

    def _add_bar_switch_limit(
        self,
        model: cp_model.CpModel,
        y: Dict[Tuple[int, int], cp_model.IntVar],
        notes_sorted: List[Note],
        pitches: List[int],
        max_switches: int
    ) -> None:
        by_bar: Dict[int, List[Tuple[int, int]]] = {}
        for edge in y.keys():
            i: int = edge[0]
            j: int = edge[1]
            b: int = notes_sorted[j].bar if notes_sorted[j].bar is not None else -1
            by_bar.setdefault(b, []).append((i, j))
        for b, eds in by_bar.items():
            model.Add(sum(y[e] for e in eds if pitches[e[0]] != pitches[e[1]]) <= int(max_switches))

    def _add_connectivity_constraints(
        self,
        model: cp_model.CpModel,
        x: List[cp_model.IntVar],
        y: Dict[Tuple[int, int], cp_model.IntVar],
        indegree: Dict[int, List[Tuple[int, int]]],
        outdegree: Dict[int, List[Tuple[int, int]]],
        notes_sorted: List[Note]
    ) -> None:
        for k in range(len(notes_sorted)):
            in_edges: List[Tuple[int, int]] = indegree.get(k, [])
            out_edges: List[Tuple[int, int]] = outdegree.get(k, [])
            if in_edges and out_edges:
                model.Add(sum(y[e] for e in in_edges) >= x[k])
                model.Add(sum(y[e] for e in out_edges) >= x[k])

    def _add_edge_constraints(
        self,
        model: cp_model.CpModel,
        x: List[cp_model.IntVar],
        y: Dict[Tuple[int, int], cp_model.IntVar],
        notes_sorted: List[Note]
    ) -> Tuple[Dict[int, List[Tuple[int, int]]], Dict[int, List[Tuple[int, int]]]]:
        indegree: Dict[int, List[Tuple[int, int]]] = {}
        outdegree: Dict[int, List[Tuple[int, int]]] = {}
        for edge, var in y.items():
            i: int = edge[0]
            j: int = edge[1]
            model.Add(var <= x[i])
            model.Add(var <= x[j])
            if notes_sorted[j].Offset < notes_sorted[i].Offset + notes_sorted[i].Length - self.config.allow_overlap_wn - EPS_WN:
                model.Add(var == 0)
            indegree.setdefault(j, []).append((i, j))
            outdegree.setdefault(i, []).append((i, j))
        return indegree, outdegree

    def _add_indegree_cap(
        self,
        model: cp_model.CpModel,
        y: Dict[Tuple[int, int], cp_model.IntVar],
        indegree: Dict[int, List[Tuple[int, int]]],
        cap: int
    ) -> None:
        for j, lst in indegree.items():
            model.Add(sum(y[e] for e in lst) <= cap)

    def _add_temporal_exclusion(
        self,
        model: cp_model.CpModel,
        x: List[cp_model.IntVar],
        notes_sorted: List[Note]
    ) -> None:
        offset_groups: Dict[float, List[int]] = {}
        for i, n in enumerate(notes_sorted):
            offset_groups.setdefault(n.Offset, []).append(i)
        for offset, indices in offset_groups.items():
            if len(indices) > 1:
                model.Add(sum(x[i] for i in indices) <= 1)

    def _beat_strength(
        self,
        beat: float | None
    ) -> float:
        if beat is None:
            return 0.0
        b: float = beat % 1.0
        if abs(b - 0.0) < EPS_WN:
            return 1.0
        if abs(b - 0.5) < EPS_WN:
            return 0.6
        if abs(b - 0.25) < EPS_WN or abs(b - 0.75) < EPS_WN:
            return 0.4
        return 0.2

    def _build_objective(
        self,
        model: cp_model.CpModel,
        x: List[cp_model.IntVar],
        y: Dict[Tuple[int, int], cp_model.IntVar],
        node_scores: List[float],
        pitches: List[int]
    ) -> None:
        obj: int = sum(int(round(1000 * s)) * x[i] for i, s in enumerate(node_scores))
        for edge, var in y.items():
            i: int = edge[0]
            j: int = edge[1]
            interval: int = abs(pitches[j] - pitches[i])
            trans_score: float = -self.config.interval_penalty * float(interval)
            if interval > OCTAVE_SEMITONES:
                trans_score -= self.config.octave_jump_penalty
            obj += int(round(1000 * trans_score)) * var
        model.Maximize(obj)

    def _calculate_tempo_scale(self) -> int:
        import math
        if self.tempo <= 0:
            return 1
        target_tempo: int = 120
        ratio: float = target_tempo / float(self.tempo)
        if ratio >= 1.5 or ratio <= 0.67:
            return 2 ** round(math.log2(ratio))
        return 1

    def _candidate_edges(
        self,
        notes: List[Note]
    ) -> List[Tuple[int, int]]:
        import bisect
        starts: List[float] = [n.Offset for n in notes]
        order: List[int] = sorted(range(len(notes)), key=lambda i: starts[i])
        start_times: List[float] = [starts[i] for i in order]
        edges: List[Tuple[int, int]] = []
        for i, ni in enumerate(notes):
            end_i: float = ni.Offset + ni.Length
            lo: int = bisect.bisect_right(start_times, end_i - self.config.allow_overlap_wn - EPS_WN)
            candidates: List[Tuple[float, int]] = []
            p: int = lo
            while p < len(order):
                j: int = order[p]
                t_gap: float = starts[j] - end_i
                if t_gap > self.config.max_gap_wn + EPS_WN:
                    break
                if j != i and t_gap >= -self.config.allow_overlap_wn - EPS_WN:
                    interval: int = abs(notes[j].midiNote - ni.midiNote)
                    if interval <= MAX_INTERVAL_SEMITONES:
                        candidates.append((t_gap, j))
                p += 1
            candidates.sort(key=lambda x: (x[0], x[1]))
            for _, cand_j in candidates[:self.config.edge_limit_per_note]:
                edges.append((i, cand_j))
        return edges

    def _close_gaps(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        """Close gaps, preserving intentional rests but capping artificial gaps."""
        MAX_ARTIFICIAL_GAP: float = 0.25
        if not chosen:
            return chosen
        chosen.sort(key=lambda n: (n.Offset, -n.midiNote))
        original_offsets: List[float] = [n.Offset for n in chosen]
        new_offset: float = 0.0
        num, den = self.piece.time_signature
        for i, n in enumerate(chosen):
            n.Offset = new_offset
            n.bar, n.beat = bar_beat_from_offset(num,den,n.Offset)
            new_offset += n.Length
            # if i < len(chosen) - 1:
            #     original_gap: float = original_offsets[i + 1] - (original_offsets[i] + n.Length)
            #     artificial_gap: float = min(max(0.0, original_gap), MAX_ARTIFICIAL_GAP)
            #     new_offset += n.Length + artificial_gap
        return chosen

    def _compute_node_scores(
        self,
        pitches: List[int],
        durations: List[float],
        beats: List[float | None]
    ) -> List[float]:
        dur_n: List[float] = self._normalize([float(d) for d in durations])
        beat_n: List[float] = [float(self._beat_strength(b)) for b in beats]
        return [
            self.config.pitch_weight * float(p) + self.config.duration_weight * d + self.config.beat_weight * b
            for p, d, b in zip(pitches, dur_n, beat_n)
        ]

    def _keep_highest_per_offset(
        self,
        notes: List[Note]
    ) -> List[Note]:
        notes = sorted(notes, key=lambda n: (n.Offset, -n.midiNote))
        result: List[Note] = []
        for note in notes:
            is_accompaniment: bool = note.Length <= ACCOMPANIMENT_MAX_DURATION and note.midiNote < ACCOMPANIMENT_CEILING
            dominated: bool = False
            for prev in result:
                if abs(prev.Offset - note.Offset) < OFFSET_TOLERANCE:
                    dominated = True
                    break
                prev_end: float = prev.Offset + prev.Length
                if prev_end > note.Offset + EPS_WN and prev.midiNote > note.midiNote:
                    dominated = True
                    break
            if is_accompaniment and not dominated:
                continue
            if not dominated:
                result.append(note)
        return result

    def _normalize(
        self,
        values: List[float]
    ) -> List[float]:
        if not values:
            return []
        mn: float = min(values)
        mx: float = max(values)
        if mx - mn < EPS_WN:
            return [0.5] * len(values)
        return [(v - mn) / (mx - mn) for v in values]

    def _postprocess(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        for n in chosen:
            while n.midiNote < MIN_MELODY_MIDI:
                n.midiNote += OCTAVE_SEMITONES
        chosen = self._remove_duplicate_offsets(chosen)
        chosen = self._remove_bass_intrusions(chosen)
        chosen = self._remove_dissonances(chosen)
        chosen = self._remove_repetitions(chosen, 4)
        chosen = self._remove_duplicate_offsets(chosen)
        chosen = self._close_gaps(chosen)
        chosen = self._truncate_overlaps(chosen)
        chosen.sort(key=lambda n: (n.Offset, -n.midiNote, n.Length))
        return chosen

    def _prepare_notes(
        self,
        chords: List[Chord]
    ) -> List[Note]:
        lengthed_notes: list[Note] = [note for chord in chords for note in chord.notes]
        return sorted(lengthed_notes, key=lambda n: (n.Offset, -n.midiNote, n.Length))

    def _remove_bass_intrusions(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        BASS_INTRUSION_THRESHOLD: int = 6
        if len(chosen) < 3:
            return chosen
        to_remove: List[int] = []
        for i in range(1, len(chosen) - 1):
            prev_pitch: int = chosen[i - 1].midiNote
            curr_pitch: int = chosen[i].midiNote
            next_pitch: int = chosen[i + 1].midiNote
            if curr_pitch < prev_pitch - BASS_INTRUSION_THRESHOLD and curr_pitch < next_pitch - BASS_INTRUSION_THRESHOLD:
                to_remove.append(i)
        for i in reversed(to_remove):
            del chosen[i]
        return chosen

    def _remove_dissonances(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        DISSONANCE_THRESHOLD: float = 0.05
        to_remove: set[int] = set()
        for i in range(len(chosen) - 1):
            if i in to_remove:
                continue
            current_pitch: int = chosen[i].midiNote
            next_pitch: int = chosen[i + 1].midiNote
            if abs(next_pitch - current_pitch) == 1:
                if chosen[i + 1].Length < DISSONANCE_THRESHOLD:
                    to_remove.add(i + 1)
                elif chosen[i].Length < DISSONANCE_THRESHOLD:
                    to_remove.add(i)
        return [n for i, n in enumerate(chosen) if i not in to_remove]

    def _remove_duplicate_offsets(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        i: int = 0
        while i < len(chosen) - 1:
            if abs(chosen[i].Offset - chosen[i + 1].Offset) < OFFSET_TOLERANCE:
                del chosen[i + 1]
                continue
            i += 1
        return chosen

    def _remove_repetitions(
        self,
        chosen: List[Note],
        min_count: int
    ) -> List[Note]:
        to_remove: set[int] = set()
        i: int = 0
        while i < len(chosen):
            if i in to_remove or i + min_count > len(chosen):
                i += 1
                continue
            pitch: int = chosen[i].midiNote
            length: float = chosen[i].Length
            j: int = i + 1
            rep_len: int = 1
            while j < len(chosen):
                if chosen[j].midiNote != pitch or abs(chosen[j].Length - length) > EPS_WN:
                    break
                rep_len += 1
                j += 1
            if rep_len >= min_count:
                for k in range(i, i + rep_len):
                    to_remove.add(k)
                i = j
            else:
                i += 1
        return [n for i, n in enumerate(chosen) if i not in to_remove]

    def _remove_sequential_trills(
        self,
        chosen: List[Note],
        max_duration: float,
        min_count: int,
        max_interval: int
    ) -> List[Note]:
        to_remove: set[int] = set()
        i: int = 0
        while i < len(chosen):
            if i in to_remove or i + min_count > len(chosen):
                i += 1
                continue
            if chosen[i].Length > max_duration:
                i += 1
                continue
            if i + 1 >= len(chosen) or chosen[i + 1].Length > max_duration:
                i += 1
                continue
            p1: int = chosen[i].midiNote
            p2: int = chosen[i + 1].midiNote
            pitch_diff: int = abs(p2 - p1)
            if pitch_diff > max_interval or pitch_diff == 0:
                i += 1
                continue
            trill_pitches: set[int] = {p1, p2}
            j: int = i + 2
            trill_len: int = 2
            while j < len(chosen):
                if chosen[j].Length > max_duration:
                    break
                if chosen[j].midiNote not in trill_pitches:
                    break
                trill_len += 1
                j += 1
            if trill_len >= min_count:
                for k in range(i, i + trill_len):
                    to_remove.add(k)
                i = j
            else:
                i += 1
        return [n for i, n in enumerate(chosen) if i not in to_remove]

    def _remove_simultaneous_trill_pairs(
        self,
        chosen: List[Note],
        max_duration: float,
        min_count: int,
        max_interval: int
    ) -> List[Note]:
        offset_groups: List[Tuple[float, List[int]]] = []
        current_offset: float | None = None
        current_group: List[int] = []
        for i, note in enumerate(chosen):
            if current_offset is None or abs(note.Offset - current_offset) < OFFSET_TOLERANCE:
                if current_offset is None:
                    current_offset = note.Offset
                current_group.append(i)
            else:
                if current_group:
                    offset_groups.append((current_offset, current_group))
                current_offset = note.Offset
                current_group = [i]
        if current_group:
            offset_groups.append((current_offset, current_group))
        indices_to_remove: set[int] = set()
        for offset_idx, (offset, indices_at_offset) in enumerate(offset_groups):
            if len(indices_at_offset) < 2:
                continue
            for i in range(len(indices_at_offset)):
                for j in range(i + 1, len(indices_at_offset)):
                    idx_i: int = indices_at_offset[i]
                    idx_j: int = indices_at_offset[j]
                    if idx_i in indices_to_remove or idx_j in indices_to_remove:
                        continue
                    note_i: Note = chosen[idx_i]
                    note_j: Note = chosen[idx_j]
                    pitch_diff: int = abs(note_i.midiNote - note_j.midiNote)
                    if (pitch_diff == 0 or pitch_diff > max_interval or
                        note_i.Length > max_duration or
                        note_j.Length > max_duration):
                        continue
                    pair_pitches: set[int] = {note_i.midiNote, note_j.midiNote}
                    pair_count: int = 1
                    candidate_indices: List[Tuple[int, int]] = [(idx_i, idx_j)]
                    next_offset_idx: int = offset_idx + 1
                    while next_offset_idx < len(offset_groups):
                        next_offset: float = offset_groups[next_offset_idx][0]
                        next_indices: List[int] = offset_groups[next_offset_idx][1]
                        found_pair: bool = False
                        for ni in next_indices:
                            if ni in indices_to_remove:
                                continue
                            for nj in next_indices:
                                if nj in indices_to_remove or ni == nj:
                                    continue
                                nn_i: Note = chosen[ni]
                                nn_j: Note = chosen[nj]
                                next_pitches: set[int] = {nn_i.midiNote, nn_j.midiNote}
                                if (next_pitches == pair_pitches and
                                    nn_i.Length <= max_duration and
                                    nn_j.Length <= max_duration):
                                    candidate_indices.append((ni, nj))
                                    found_pair = True
                                    pair_count += 1
                                    break
                            if found_pair:
                                break
                        if not found_pair:
                            break
                        next_offset_idx += 1
                    if pair_count >= min_count:
                        for ci, cj in candidate_indices:
                            indices_to_remove.add(ci)
                            indices_to_remove.add(cj)
        if not indices_to_remove:
            return chosen
        return [n for i, n in enumerate(chosen) if i not in indices_to_remove]

    def _truncate_overlaps(
        self,
        chosen: List[Note]
    ) -> List[Note]:
        if len(chosen) < 2:
            return chosen
        for i in range(len(chosen) - 1):
            curr_end: float = chosen[i].Offset + chosen[i].Length
            next_start: float = chosen[i + 1].Offset
            if curr_end > next_start + EPS_WN:
                new_length: float = max(next_start - chosen[i].Offset, EPS_WN)
                chosen[i].Length = new_length
                chosen[i].Duration = new_length
        return chosen

    def _validate_config(self) -> None:
        assert self.config.allow_overlap_wn >= 0.0
        assert self.config.max_gap_wn >= 0.0
        assert self.config.edge_limit_per_note >= 1
        assert self.config.indegree_cap_per_note is None or self.config.indegree_cap_per_note >= 1
        assert self.config.max_paths >= 1

    def extract(self) -> List[Note]:
        """Extract monophonic melody from piece."""
        notes: list[Note] = self.piece.notes()
        if not notes:
            return []
        distinct_offsets: int = len(set(n.Offset for n in notes))
        if distinct_offsets > 0:
            avg_voices: float = len(notes) / distinct_offsets
            if avg_voices > 2.5:
                return []
        chords: List[Chord] = chordify(notes)
        notes_sorted: List[Note] = self._prepare_notes(chords)
        self.tempo_scale = self._calculate_tempo_scale()
        if self.tempo_scale != 1:
            for note in notes_sorted:
                note.Offset *= self.tempo_scale
                note.Duration *= self.tempo_scale
                note.Length *= self.tempo_scale
        notes_sorted = self._keep_highest_per_offset(notes_sorted)
        TRILL_MAX_DURATION: float = 0.0625
        TRILL_MIN_COUNT: int = 4
        TRILL_MAX_INTERVAL: int = 3
        notes_sorted = self._remove_simultaneous_trill_pairs(notes_sorted, TRILL_MAX_DURATION, TRILL_MIN_COUNT, TRILL_MAX_INTERVAL)
        notes_sorted = self._remove_duplicate_offsets(notes_sorted)
        notes_sorted = self._remove_sequential_trills(notes_sorted, TRILL_MAX_DURATION, TRILL_MIN_COUNT, TRILL_MAX_INTERVAL)
        notes_sorted = self._remove_repetitions(notes_sorted, 4)
        if not notes_sorted:
            return []
        pitches: List[int] = [n.midiNote for n in notes_sorted]
        durations: List[float] = [n.Length for n in notes_sorted]
        beats: List[float | None] = [n.beat for n in notes_sorted]
        node_scores: List[float] = self._compute_node_scores(pitches, durations, beats)
        edges: List[Tuple[int, int]] = self._candidate_edges(notes_sorted)
        model: cp_model.CpModel = cp_model.CpModel()
        x: List[cp_model.IntVar] = [model.NewBoolVar(f"x_{i}") for i in range(len(notes_sorted))]
        self._add_temporal_exclusion(model, x, notes_sorted)
        y: Dict[Tuple[int, int], cp_model.IntVar] = {
            (i, j): model.NewBoolVar(f"y_{i}_{j}") for (i, j) in edges
        }
        self._build_objective(model, x, y, node_scores, pitches)
        indegree: Dict[int, List[Tuple[int, int]]]
        outdegree: Dict[int, List[Tuple[int, int]]]
        indegree, outdegree = self._add_edge_constraints(model, x, y, notes_sorted)
        self._add_connectivity_constraints(model, x, y, indegree, outdegree, notes_sorted)
        if self.config.indegree_cap_per_note is not None:
            self._add_indegree_cap(model, y, indegree, self.config.indegree_cap_per_note)
        if self.config.max_switches_per_bar is not None:
            self._add_bar_switch_limit(model, y, notes_sorted, pitches, self.config.max_switches_per_bar)
        solver: cp_model.CpSolver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 60.0
        solver.parameters.num_search_workers = 16
        if len(y) == 0:
            raise ValueError("No edges")
        validation_str = model.Validate()
        if validation_str:
            raise ValueError(f"Model validation error: {validation_str}")
        res = solver.Solve(model)
        if res not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            print(f"Failed to find solution. Status: {solver.StatusName(res)}")
            return []
        chosen_idxs: List[int] = [i for i in range(len(notes_sorted)) if solver.Value(x[i]) == 1]
        chosen: List[Note] = [notes_sorted[i].clone() for i in chosen_idxs]
        chosen.sort(key=lambda n: (n.Offset, -n.midiNote, n.Length))
        return self._postprocess(chosen)

def extract_melody(
    piece: Piece,
    config: MelodyILPConfig = None,
    tempo: int = 120
) -> List[Note]:
    """Extract monophonic melody from polyphonic piece.
    Args:
        piece: Source piece
        config: ILP configuration (uses defaults if None)
        tempo: Tempo in BPM for scaling
    Returns:
        List of melody notes
    """
    melody = Melody(piece, config, tempo)
    return melody.extract()

def extract_melody_from_notes(
    notes: List[Note],
    config: MelodyILPConfig = None,
    tempo: int = 120
) -> list[Note]:
    """Extract monophonic melody from a list of notes.
    Simplified extraction for use when a Piece object is not available.
    Uses skyline algorithm with accompaniment filtering.
    Args:
        notes: Polyphonic note list
    Returns:
        Monophonic melody notes (highest voice)
    """
    if not notes:
        return []
    piece = Piece()
    piece.set_notes(notes)
    melody = Melody(piece, config, tempo)
    return melody.extract()

def main(platform: str, database: str, piece_id: int) -> None:
    """Test melody extraction on specific pieces."""
    from source.utility.midiwriter import MidiWriter
    open_database(platform, database)
    for piece_id in (379, 287, 106, 291, 321, 397, 139, 239):
        piece: Piece = Piece.get_by_id(piece_id)
        assert piece is not None, f"Piece {piece_id} not found"
        print(f"Processing {piece}")
        notes: list[Note] = piece.notes()
        print(f"Total notes: {len(notes)}")
        config: MelodyILPConfig = MelodyILPConfig(
            pitch_weight=100.0,
            duration_weight=-5.0,
            beat_weight=0.25,
            interval_penalty=0.5,
            octave_jump_penalty=10.0,
            max_gap_wn=0.5,
            allow_overlap_wn=0.0,
            max_switches_per_bar=None,
            edge_limit_per_note=6,
            indegree_cap_per_note=4,
            max_paths=1
        )
        melody_obj = Melody(piece, config)
        melody_notes: list[Note] = melody_obj.extract()
        print(f"Melody notes: {len(melody_notes)}")
        mw: MidiWriter = MidiWriter()
        output_file: str = f"_melody_{piece_id}_{piece.file}"
        mw.write_midi(output_file, melody_notes)
        mw.write_notes(f"_melody_{piece_id}_{piece.file}", melody_notes)
        mw.write_notes(f"_source_{piece_id}_{piece.file}", piece.notes())
        print(f"Written to {output_file}")

def find_bad(database: str) -> None:
    """Scan pieces for melody anomalies and write to bad.txt."""
    ZIGZAG_CLOSE_THRESHOLD: int = 7
    ZIGZAG_DIP_THRESHOLD: int = 5
    LEAP_THRESHOLD: int = 12
    open_database("pc", database)
    config: MelodyILPConfig = MelodyILPConfig(
        pitch_weight=100.0,
        duration_weight=-5.0,
        beat_weight=0.25,
        interval_penalty=0.5,
        octave_jump_penalty=10.0,
        max_gap_wn=0.5,
        allow_overlap_wn=0.0,
        max_switches_per_bar=None,
        edge_limit_per_note=6,
        indegree_cap_per_note=4,
        max_paths=1
    )
    results: List[str] = []
    query: str = "select id,sourcefile from vpiece where infermode='major' limit 10"
    pieces: list[Piece] = Piece.select(query)
    print(f"Loaded {len(pieces)} pieces from database")
    progress: Progress = Progress(len(pieces), "Loading polyphonic pieces")
    for j, piece in enumerate(pieces):
        notes: List[Note] = piece.notes()
        if not notes:
            continue
        melody_obj = Melody(piece, config)
        melody_notes: List[Note] = melody_obj.extract()
        if len(melody_notes) < 3:
            continue
        bad: int = 0
        for i in range(1, len(melody_notes) - 1):
            prev_pitch: int = melody_notes[i - 1].midiNote
            curr_pitch: int = melody_notes[i].midiNote
            next_pitch: int = melody_notes[i + 1].midiNote
            bar: int = melody_notes[i].bar if melody_notes[i].bar is not None else 0
            if curr_pitch < prev_pitch and curr_pitch < next_pitch:
                dip: int = min(prev_pitch - curr_pitch, next_pitch - curr_pitch)
                if abs(next_pitch - prev_pitch) <= ZIGZAG_CLOSE_THRESHOLD and dip >= ZIGZAG_DIP_THRESHOLD:
                    pp: str = midi_to_note_octave(prev_pitch)
                    cp: str = midi_to_note_octave(curr_pitch)
                    np: str = midi_to_note_octave(next_pitch)
                    results.append(f"{piece.ID},{piece.file},zigzag {pp}={prev_pitch} {cp}={curr_pitch} "
                                   f"{np}={next_pitch} at bar {bar}")
                    bad += 1
            interval_prev: int = abs(curr_pitch - prev_pitch)
            if interval_prev > LEAP_THRESHOLD:
                results.append(f"{piece.ID},{piece.file},leap>{LEAP_THRESHOLD} at bar {bar}")
                bad += 1
            if bad > 2:
                break
            if bad:
                from source.utility.midiwriter import MidiWriter
                mw: MidiWriter = MidiWriter()
                mw.write_midi(f"bad_{piece.ID:4d}_{piece.file}", melody_notes[:i + 20])
                mw.write_notes(f"bad_{piece.ID:4d}_{piece.file}", melody_notes[:i + 208])
        progress.update(j)
    progress.done()
    with open("bad.txt", "w", encoding="utf-8") as f:
        for line in results:
            f.write(line + "\n")
    print(f"Wrote {len(results)} anomalies to bad.txt")

if __name__ == "__main__":
    open_database("pc", "bach")
    query: str = ("select id,sourcefile from vpiece "
                  "where infermode='major' "
                  # "and sourcefile like '%Magdalena%'"
                  "order by avgquanterror limit 10")
    pieces: list[Piece] = Piece.select(query)
    print(f"Loaded {len(pieces)} pieces from database")
    progress: Progress = Progress(len(pieces), "Loading polyphonic pieces")
    for j, piece in enumerate(pieces):
        notes: List[Note] = piece.notes()
        if not notes:
            continue
        melody_obj = Melody(piece)
        melody_notes: List[Note] = melody_obj.extract()
        if melody_notes:
            from source.utility.midiwriter import MidiWriter
            mw: MidiWriter = MidiWriter()
            mw.write_midi(f"_{piece.ID:04d}_{piece.file}_original", notes)
            mw.write_midi(f"_{piece.ID:04d}_{piece.file}_melody", melody_notes)
            mw.write_notes(f"_{piece.ID:04d}_{piece.file}_original", notes[:200])
            mw.write_notes(f"_{piece.ID:04d}_{piece.file}_melody", melody_notes[:200])
        progress.update(j)
    progress.done()
