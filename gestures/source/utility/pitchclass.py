enharmonic_map = {
    'A#': 'Bb',
    'D#': 'Eb',
    'G#': 'Ab',
}
# Enharmonic equivalents for sharp and flat forms
pitch_class_map = {
    'C': {'sharp': 'C', 'flat': 'C', 'natural': 'C'},
    'C#': {'sharp': 'C#', 'flat': 'Db', 'natural': 'C#'},
    'Db': {'sharp': 'C#', 'flat': 'Db', 'natural': 'Db'},
    'D': {'sharp': 'D', 'flat': 'D', 'natural': 'D'},
    'D#': {'sharp': 'D#', 'flat': 'Eb', 'natural': 'D#'},
    'Eb': {'sharp': 'D#', 'flat': 'Eb', 'natural': 'Eb'},
    'E': {'sharp': 'E', 'flat': 'E', 'natural': 'E'},
    'F': {'sharp': 'F', 'flat': 'F', 'natural': 'F'},
    'F#': {'sharp': 'F#', 'flat': 'Gb', 'natural': 'F#'},
    'Gb': {'sharp': 'F#', 'flat': 'Gb', 'natural': 'Gb'},
    'G': {'sharp': 'G', 'flat': 'G', 'natural': 'G'},
    'G#': {'sharp': 'G#', 'flat': 'Ab', 'natural': 'G#'},
    'Ab': {'sharp': 'G#', 'flat': 'Ab', 'natural': 'Ab'},
    'A': {'sharp': 'A', 'flat': 'A', 'natural': 'A'},
    'A#': {'sharp': 'A#', 'flat': 'Bb', 'natural': 'A#'},
    'Bb': {'sharp': 'A#', 'flat': 'Bb', 'natural': 'Bb'},
    'B': {'sharp': 'B', 'flat': 'B', 'natural': 'B'},
    'Cb': {'sharp': 'B', 'flat': 'B', 'natural': 'B'},
}

def pitch_class(note: str, form: str) -> str:
    """
    Converts a given note to its corresponding pitch class in sharp, flat, or natural form.
    Args:
        note (str): The input note (e.g., 'A#', 'Bb', 'G').
        form (str): The desired form ('sharp', 'flat', 'natural').
    Returns:
        str: The note name in the desired form.
    """
    pitch: str = note[0].upper()
    if len(note) > 1:
        pitch = pitch + note[1].replace('-', 'b').lower()
    form: str = form.lower()
    if pitch not in pitch_class_map:
        raise ValueError(f"Invalid note '{note}'.")
    result: str = pitch_class_map[pitch][form]
    if form == 'natural':
        result = enharmonic_map.get(result, result)
    return result
