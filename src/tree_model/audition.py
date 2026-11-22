"""Prepare anonymous, matched harpsichord renders for a listening trial."""
# lawcheck: M008 Listening validation utility with independent sampling and packaging stages.
from collections import defaultdict, deque
from functools import lru_cache
from io import BytesIO
from json import loads
from pathlib import Path
from secrets import SystemRandom
from zipfile import ZipFile

import mido
import numpy as np
import soundfile as sf

from .tree_values import canonical, require

_SAMPLE_RATE = 44100
_RELEASE = 0.045
_TAIL = 0.5
_TARGET_RMS = 0.075
_HEADROOM = 0.92
_SEMITONES = 12


def midi_attacks(path: Path) -> list[tuple[float, float, int]]:
    """Read exact MIDI gates and apply tempo before entering the audio clock."""
    mid = mido.MidiFile(path)
    active: dict[tuple[int, int], deque[float]] = defaultdict(deque)
    attacks = []
    at = 0.0
    for event in mid:
        at += event.time
        if event.type not in ("note_on", "note_off"):
            continue
        key = event.channel, event.note
        if event.type == "note_on" and event.velocity > 0:
            active[key].append(at)
        elif active[key]:
            start = active[key].popleft()
            if at > start:
                attacks.append((start, at, event.note))
    require(attacks and not any(active.values()), str(path), "missing attacks or unreleased MIDI notes", "audition")
    first = min(at for at, _, _ in attacks)
    return sorted((at - first, end - first, pitch) for at, end, pitch in attacks)


def sample_pitch(name: str) -> int:
    stem = Path(name).stem.split("_")
    text = stem[-2]
    offsets = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    octave = int(text[2:] if text[1] == "#" else text[1:])
    return (octave + 1) * _SEMITONES + offsets[text[0]] + ("#" in text)


class Harpsichord:
    def __init__(self, bank: ZipFile) -> None:
        self.bank = bank
        self.files = {sample_pitch(name): name for name in bank.namelist() if name.lower().endswith(".wav")}
        require(self.files, str(bank.filename), "no sampled pitches", "audition")

    @lru_cache(maxsize=128)
    def sample(self, pitch: int) -> np.ndarray:
        root = min(self.files, key=lambda value: (abs(pitch - value), value))
        samples, rate = sf.read(BytesIO(self.bank.read(self.files[root])), dtype="float32", always_2d=True)
        speed = 2 ** ((pitch - root) / _SEMITONES) * rate / _SAMPLE_RATE
        source = np.arange(len(samples))
        target = np.arange(0, len(samples) - 1, speed)
        channels = tuple(np.interp(target, source, samples[:, i]) for i in range(samples.shape[1]))
        result = np.asarray(channels, dtype=np.float32).T
        return result if result.shape[1] == 2 else np.repeat(result[:, :1], 2, axis=1)

    def render(self, attacks: list[tuple[float, float, int]], file: Path) -> None:
        end = max(release for _, release, _ in attacks)
        surface = np.zeros((round((end + _TAIL) * _SAMPLE_RATE), 2), dtype=np.float32)
        fade = round(_RELEASE * _SAMPLE_RATE)
        for start, release, pitch in attacks:
            offset = round(start * _SAMPLE_RATE)
            gate = round(release * _SAMPLE_RATE) - offset
            sample = self.sample(pitch)[:gate + fade].copy()
            release_length = len(sample) - gate
            if release_length > 0:
                sample[gate:] *= np.linspace(1, 0, fade, dtype=np.float32)[:release_length, None]
            surface[offset:offset + len(sample)] += sample
        rms = np.sqrt(np.mean(np.square(surface[:round(end * _SAMPLE_RATE)])))
        peak = np.max(np.abs(surface))
        require(rms > 0 and peak > 0, str(file), "silent audition render", "audition")
        surface *= min(_TARGET_RMS / rms, _HEADROOM / peak)
        sf.write(file, surface, _SAMPLE_RATE, subtype="PCM_16")


def prepare(input_file: Path, bank: Path, destination: Path) -> None:
    cohort = loads(input_file.read_text(encoding="utf-8"))
    require(isinstance(cohort, list) and len(cohort) >= 2, str(input_file), "audition cohort is empty")
    SystemRandom().shuffle(cohort)
    destination.mkdir(parents=True)
    anonymous = destination / "listen"
    anonymous.mkdir()
    solutions = {}
    with ZipFile(bank) as archive:
        instrument = Harpsichord(archive)
        for number, row in enumerate(cohort, 1):
            label = f"Track {number:02}"
            attacks = midi_attacks(Path(row["midi"]))
            instrument.render(attacks, anonymous / f"{label}.wav")
            solutions[label] = {key: value for key, value in row.items() if key != "midi"}
    (destination / "answer-key.json").write_text(canonical(solutions) + "\n", encoding="utf-8")
