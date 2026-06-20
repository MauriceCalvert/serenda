# Note names in an octave
KEY_NAMES_SHARP = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
KEY_NAMES_FLAT = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
KEY_NAMES = KEY_NAMES_SHARP  # backward compat
KEY_INDEX = ['A', 'A#', 'B', 'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#']

# Keys that use flats in their key signature
FLAT_KEYS_MAJOR = {'F', 'Bb', 'Eb', 'Ab', 'Db', 'Gb', 'Cb'}
FLAT_KEYS_MINOR = {'D', 'G', 'C', 'F', 'Bb', 'Eb', 'Ab'}


def uses_flats(key: str | None, mode: str | None) -> bool:
    """Determine if a key signature uses flats."""
    if key is None:
        return False
    if mode == 'minor':
        return key in FLAT_KEYS_MINOR
    return key in FLAT_KEYS_MAJOR


def midi_to_note_octave(midi_number: int, key: str | None = None, mode: str | None = None) -> str:
    """Convert MIDI number to note name with octave (e.g., 'C4', 'Bb3')."""
    octave: int = (midi_number // 12) - 1
    note_index: int = midi_number % 12
    names: list[str] = KEY_NAMES_FLAT if uses_flats(key, mode) else KEY_NAMES_SHARP
    note_name: str = names[note_index]
    return f"{note_name}{octave}"


def midi_to_note(midi_number: int, key: str | None = None, mode: str | None = None) -> str:
    """Convert MIDI number to note name without octave (e.g., 'C', 'Bb')."""
    note_index: int = midi_number % 12
    names: list[str] = KEY_NAMES_FLAT if uses_flats(key, mode) else KEY_NAMES_SHARP
    note_name: str = names[note_index]
    return f"{note_name}"


def midi_to_octave(midi_number: int) -> int:
    """Get octave number from MIDI number."""
    octave: int = (midi_number // 12) - 1
    return octave


def note_name_to_midi(note_name: str) -> int:
    """Convert note name with octave to MIDI number (e.g., 'C4' -> 60)."""
    if len(note_name) >= 2 and note_name[1] in '#b':
        note: str = note_name[:2]
        octave: int = int(note_name[2:])
    else:
        note = note_name[:-1]
        octave = int(note_name[-1])
    if note in KEY_NAMES_SHARP:
        note_index: int = KEY_NAMES_SHARP.index(note)
    elif note in KEY_NAMES_FLAT:
        note_index = KEY_NAMES_FLAT.index(note)
    else:
        raise ValueError(f"Unknown note: {note}")
    midi_number: int = (octave + 1) * 12 + note_index
    return midi_number


def midi_to_index(midi_number: int) -> int:
    """Get index in KEY_INDEX array."""
    note_index: int = midi_number % 12
    note_name: str = KEY_NAMES_SHARP[note_index]
    index: int = KEY_INDEX.index(note_name)
    return index
