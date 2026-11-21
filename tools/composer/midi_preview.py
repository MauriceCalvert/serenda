"""Read timed MIDI notes for the browser preview."""

from collections import defaultdict, deque
from pathlib import Path
from sys import path as module_path

from mido import MidiFile

from composer_inputs import ROOT, read_yaml
from composer_jobs import dashboard
from theory.metre import bar_length
from theory.tempo_seconds import seconds_of

module_path.insert(0, str(ROOT / "tools" / "lab"))
from lab_core import parse_note_file


def playback_notes(path: Path) -> list[dict]:
    pending: dict[tuple[int, int], deque[float]] = defaultdict(deque)
    time = 0.0
    notes: list[dict] = []
    for event in MidiFile(path):
        time += event.time
        if event.type not in {"note_on", "note_off"}:
            continue
        key = event.channel, event.note
        if event.type == "note_on" and event.velocity:
            pending[key].append(time)
            continue
        if pending[key]:
            start = pending[key].popleft()
            notes.append({"start": start, "length": time - start, "midi": event.note, "track": event.channel})
    return notes



def roll_data(folder: Path) -> dict | None:
    paths = sorted(folder.glob("*.note"))
    if not paths or not (folder / "batch_summary.txt").is_file():
        return None
    path = paths[0]
    brief = read_yaml(path.with_suffix(".brief"))
    tempo = brief.get("playback_tempo_bpm") or brief["tempo_bpm"]
    bars, errors = dashboard(folder)
    metre = tuple(brief["metre"])
    elapsed = seconds_of(duration=bars * bar_length(metre=metre), tempo_bpm=tempo)
    return {"notes": parse_note_file(path), "tempo_bpm": tempo, "total_bars": bars,
            "metre": metre, "seconds": float(elapsed), "errors": errors,
            "midi_notes": playback_notes(path.with_suffix(".mid"))}
