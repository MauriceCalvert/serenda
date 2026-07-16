"""Pulsing chordal accompaniment for the arioso idiom (arioso_prelude.md S4.3).

The three lower voices (melody is voice 0) strike the bar's chord as a triad on each
half-note pulse, held to the next pulse -- the BWV853 chordal-pulse fabric. The chord
is read from the HarmonicGrid at the bar onset (so it tracks the circle-of-fifths
modulation and the seam tonicisations).

Within a bar every pulse re-strikes the SAME pitches (oblique motion against the moving
melody -- parallel-safe), so parallels can only arise across a bar boundary. There the
loop picks the first candidate voicing (arioso_voicing.candidate_voicings, most-preferred
first) that introduces NO parallel perfect with the melody or another voice, using the
find_pair_parallels L017 authority AT SOURCE (D010 generators-prevent). If no candidate is
perfectly clean the most-preferred is kept (the checker remains the final word).
Pure/deterministic (A005): a function of the realised melody, the grid and the frame.
"""

from common.domain import Note
from checker.piece_checker_parallels import find_pair_parallels
from figuration._skeleton import PosMidi, key_pos_midi
from figuration.arioso_voicing import candidate_voicings, chord_tone_degrees
from figuration.gait_renderer import _strong_beat_offsets
from figuration.melody_core.melody_fill import RawNote
from figuration.melody_core.melody_skeleton import MelodyFrame
from theory.grid_harmony import slot_at

_MEL_VOICE: int = 0
_ACC_VOICES: tuple[int, int, int] = (1, 2, 3)   # upper inner, lower inner, bass (L004)
_ACC_PAIRS: tuple[tuple[int, int], ...] = (
    (0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3),
)
_NO_MELODY_CEIL: int = 200


def _mel_min_in_bar(*, mel_raw: list[RawNote], bar_start, bar_end) -> int:
    """The lowest melody MIDI sounding in [bar_start, bar_end) -- the ceiling the
    accompaniment stays below to remain subordinate."""
    lows: list[int] = [r.midi for r in mel_raw if bar_start <= r.onset < bar_end]
    return min(lows) if lows else _NO_MELODY_CEIL


def _bar_notes(
    *, voicing: tuple[int, int, int], pulses: list, bar_end, pos_midi: PosMidi,
) -> dict[int, list[Note]]:
    """The candidate's struck notes per accompaniment voice (natural-midi Notes)."""
    ends = pulses[1:] + [bar_end]
    out: dict[int, list[Note]] = {v: [] for v in _ACC_VOICES}
    for onset, end in zip(pulses, ends):
        for v, p in zip(_ACC_VOICES, voicing):
            out[v].append(Note(
                pitch=pos_midi(p), onset=onset, duration=end - onset, voice=v,
                degree=(p % 7) + 1,
            ))
    return out


def _introduces_parallel(
    *, mel_notes: list[Note], committed: dict[int, list[Note]],
    cand: dict[int, list[Note]], bar_start,
) -> bool:
    """True if any voice pair parallels at an onset in THIS bar (a NEW parallel)."""
    voiced: dict[int, list[Note]] = {v: committed[v] + cand[v] for v in _ACC_VOICES}
    for va, vb in _ACC_PAIRS:
        a: list[Note] = mel_notes if va == _MEL_VOICE else voiced[va]
        for f in find_pair_parallels(a, voiced[vb], va, vb):
            if f.onset >= bar_start:
                return True
    return False


def pulse_accompaniment(
    *, mel_raw: list[RawNote], span, frame: MelodyFrame, harmonic_grid,
    ranges: dict[int, tuple[int, int]],
) -> dict[int, list[RawNote]]:
    """The three lower voices as a parallel-clean triad struck on each half-note pulse."""
    mel_notes: list[Note] = [
        Note(pitch=r.midi, onset=r.onset, duration=r.duration, voice=_MEL_VOICE,
             degree=r.degree)
        for r in mel_raw
    ]
    committed: dict[int, list[Note]] = {v: [] for v in _ACC_VOICES}
    out: dict[int, list[RawNote]] = {v: [] for v in _ACC_VOICES}
    prev_midi: tuple[int, int, int] | None = None
    for i in range(span.bars):
        bar_start = (span.start_bar - 1 + i) * frame.bar_length
        bar_end = bar_start + frame.bar_length
        local_key: str = frame.local_keys[i]
        pos_midi: PosMidi = key_pos_midi(local_key)
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        degrees: list[int] = chord_tone_degrees(slot=slot, local_key=local_key)
        mel_min: int = _mel_min_in_bar(mel_raw=mel_raw, bar_start=bar_start, bar_end=bar_end)
        pulses = [bar_start + o for o in _strong_beat_offsets(frame.bar_length, frame.metre)]
        cands = candidate_voicings(
            slot=slot, local_key=local_key, degrees=degrees, mel_min=mel_min,
            ranges=ranges, pos_midi=pos_midi, prev_midi=prev_midi,
        )
        # The candidates are ordered by voice-leading cost, so the FIRST one the
        # parallel veto confirms clean is the smoothest legal voicing -- proper
        # contrary/oblique voice-leading, never a thinned/degraded fallback.
        voicing: tuple[int, int, int] = next(
            (c for c in cands if not _introduces_parallel(
                mel_notes=mel_notes, committed=committed,
                cand=_bar_notes(voicing=c, pulses=pulses, bar_end=bar_end, pos_midi=pos_midi),
                bar_start=bar_start,
            )),
            cands[0],
        )
        notes = _bar_notes(voicing=voicing, pulses=pulses, bar_end=bar_end, pos_midi=pos_midi)
        prev_midi = tuple(pos_midi(p) for p in voicing)
        for v in _ACC_VOICES:
            committed[v].extend(notes[v])
            out[v].extend(
                RawNote(onset=n.onset, duration=n.duration, midi=n.pitch, degree=n.degree)
                for n in notes[v]
            )
    return out
