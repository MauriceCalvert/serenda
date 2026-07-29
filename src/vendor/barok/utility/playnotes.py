# lawcheck: vendored
"""Play a .note file with score display."""
import sys
from pathlib import Path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m source.utility.playnotes <file.note>")
        sys.exit(1)
    note_file: str = sys.argv[1]
    if not note_file.endswith(".note"):
        note_file += ".note"
    if not Path(note_file).exists():
        print(f"File not found: {note_file}")
        sys.exit(1)
    from vendor.barok.datalayer.piece import Piece
    from vendor.barok.utility.playscore import play_score
    piece: Piece = Piece.from_notes(note_file)
    title: str = Path(note_file).stem
    play_score(piece, scale=50, title=title)
