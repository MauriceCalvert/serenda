"""Read timed MIDI notes for the browser preview."""

from collections import defaultdict, deque
from pathlib import Path

from mido import MidiFile

from composer_inputs import read_yaml, preview_instruments
from mix.consort import load_consort
from composer_artifacts import assembly_data
from composer_jobs import dashboard
from common.constants import KEYSWITCH_VELOCITY, RENDER_TARGET_LUFS
from common.note_parse import parse_note
from theory.metre import bar_length
from theory.tempo_seconds import seconds_of

def score_notes(path: Path) -> list[dict[str, int | float | str]]:
    """Convert written score rows to piano-roll JSON."""
    _, rows = parse_note(path)
    return [
        {"offset": float(row["offset"]), "midi": int(row["midi"]),
         "duration": float(row["duration"]), "track": int(row["track"]),
         "bar": int(row["bar"]), "beat": float(row["beat"]), "pitch": row["pitch"]}
        for row in rows
    ]


def playback_events(path: Path, *, humanised: bool) -> tuple[list[dict], dict]:
    pending: dict[tuple[int, int], deque[tuple[float, int]]] = defaultdict(deque)
    time = 0.0
    notes: list[dict] = []
    controls: dict[int, dict[int, list[tuple[float, int]]]] = defaultdict(lambda: defaultdict(list))
    for event in MidiFile(path):
        time += event.time
        if event.type == "control_change" and event.control in (1, 7):
            controls[event.channel][event.control].append((time, event.value))
        if event.type not in {"note_on", "note_off"}:
            continue
        key = event.channel, event.note
        if event.type == "note_on" and event.velocity:
            pending[key].append((time, event.velocity))
            continue
        if pending[key]:
            start, velocity = pending[key].popleft()
            if humanised and velocity == KEYSWITCH_VELOCITY:
                continue
            notes.append({"start": start, "length": time - start, "midi": event.note,
                          "track": event.channel, "velocity": velocity})
    return notes, controls


def _assembly_roll(folder: Path, work: dict) -> dict:
    midi = folder / work["midi"]
    notes, controls = playback_events(midi, humanised=work["humanised"])
    binding = {"voice_count": work["voice_count"], "layout": work["consort_layout"]}
    consort = work["consort"]
    mix = load_consort(consort, **binding)[1] if consort else None
    return {
        "assembly": True, "movements": work["movements"], "humanised": work["humanised"],
        "rendered": any(folder.glob("*.flac")), "errors": work["errors"],
        "seconds": MidiFile(midi).length, "render_lufs": RENDER_TARGET_LUFS,
        "midi_notes": notes, "notes": [
            {"offset": n["start"], "duration": n["length"], "midi": n["midi"], "track": n["track"]}
            for n in notes
        ],
        "controls": controls, "levels": mix.levels if mix else (0.0,) * work["voice_count"],
        "instruments": preview_instruments(consort=consort, **binding),
    }


def roll_data(folder: Path) -> dict | None:
    if work := assembly_data(folder):
        return _assembly_roll(folder, work)
    paths = sorted(folder.glob("*.note"))
    if not paths or not (folder / "batch_summary.txt").is_file():
        return None
    path = paths[0]
    brief = read_yaml(path.with_suffix(".brief"))
    tempo = brief.get("playback_tempo_bpm") or brief["tempo_bpm"]
    bars, errors = dashboard(folder)
    metre = tuple(brief["metre"])
    elapsed = seconds_of(duration=bars * bar_length(metre=metre), tempo_bpm=tempo)
    human_midi = path.with_suffix(".human.mid")
    humanised = human_midi.is_file()
    midi = human_midi if humanised else path.with_suffix(".mid")
    notes, controls = playback_events(midi, humanised=humanised)
    binding = {"voice_count": brief["voice_count"], "layout": brief.get("consort_layout")}
    consort = brief["consort"]
    mix = load_consort(consort, **binding)[1] if consort else None
    levels = mix.levels if mix else (0.0,) * brief["voice_count"]
    instruments = tuple(patch.name for patch in mix.mixes) if mix else preview_instruments(consort=None, **binding)
    return {"humanised": humanised, "rendered": path.with_suffix(".flac").is_file(), "notes": score_notes(path), "tempo_bpm": tempo, "total_bars": bars,
            "metre": metre, "seconds": float(elapsed), "errors": errors, "render_lufs": RENDER_TARGET_LUFS,
            "midi_notes": notes, "controls": controls, "levels": levels,
            "instruments": instruments}
