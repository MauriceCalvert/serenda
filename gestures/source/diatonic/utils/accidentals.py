from source.datalayer.note import Note


def accidentals(notes: list[Note]) -> int:
    """Count accidentals (black keys) in note list."""
    return sum(not note.white for note in notes)