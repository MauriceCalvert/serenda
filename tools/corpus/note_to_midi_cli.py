"""CLI entry for ``corpus.tools.note_to_midi`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/note_to_midi.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import sys
from pathlib import Path

from corpus.tools.note_to_midi import convert_note_to_midi


def main() -> None:
    """Convert .note to MIDI format."""
    if len(sys.argv) < 2:
        print("Usage: python note_to_midi.py <note_file>")
        sys.exit(1)

    note_path = Path(sys.argv[1])
    if not note_path.exists():
        print(f"File not found: {note_path}")
        sys.exit(1)

    convert_note_to_midi(note_path=note_path)


if __name__ == "__main__":
    main()
