"""Set inferred key / optimal transposition / polyphony metadata on a corpus DB.

Vendored from BarokV4 `source/main/setmetadata.py`. The analysis (Set_Meta_Data)
is copied verbatim; only the two seams that reach outside src/corpus/ are adapted,
for the same reason corpus_io.py documents:

  * DB open -- BarokV4 called `open_database('pc', name)`, which resolves via
    get_project_path into `barok/db/<name>.db` (outside serenda, and telemann
    isn't there anyway). We point DatabaseManager at the vendored copy under
    <repo>/corpus/ through pipeline.corpus_io.open_corpus instead.
  * logging -- BarokV4 used source.utility.elapsedlogger.get_logger, which pulls
    the `colorlog` pip package. The gestures pipeline never imports it and the
    charter forbids adding an external dependency, so we use the stdlib logging.
  * progress -- BarokV4 used source.utility.progress.Progress, which pulls
    `scipy` (via remaining.py) for an ETA. Same charter reason; dropped in favour
    of the per-piece print the analysis already emits.

The metadata this writes -- inferpitch/infermode, transpose/transposepitch/
transposemode, polyphony/polybar (and badkey on a source/inferred mismatch) --
is exactly what the mining pipeline reads: corpus_io.build_key/piece_key key
every piece off inferpitch/infermode. An extract that lacks it (build_baroque
copies only the source tMeta) mines with no key. Run this after build_baroque.

Before the key pass it runs tools.corpus_normalise on the DB (default a missing
tempo to 99, drop empty tracks) -- two data-quality fixes for build_baroque
extracts, kept in a governed module because this file is lawcheck-exempt.

    PYTHONPATH=. <barok-venv>/python tools/setmetadata.py telemann [vivaldi ...]
"""
# lawcheck: vendored -- Set_Meta_Data is copied verbatim from BarokV4
# source/main/setmetadata.py; only the DB-open/logging seams are adapted.
import argparse
import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

from vendor.barok.datalayer.db import DatabaseManager, get_db
from vendor.barok.datalayer.meta import Meta
from vendor.barok.datalayer.note import Note
from vendor.barok.datalayer.piece import Piece
from vendor.barok.datalayer.track import Track
from vendor.barok.utility.midinotename import midi_to_note
from vendor.barok.utility.pitchclass import pitch_class
from vendor.barok.utility.transposer import Transposer

from corpus.pipeline.corpus_io import open_corpus
from corpus.tools.corpus_normalise import normalise_corpus

db: DatabaseManager
logger = logging.getLogger("setmetadata")

_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "corpus"))


@dataclass
class Set_Meta_Data:
    """Class for Setting key signatures, optimal transpositions and polyphony"""
    piece: Piece
    tracks: Dict[str, Track]

    def __init__(self) -> None:
        """Initialize the Quantiser with notes from the given piece."""
        self.piece: Optional[Piece] = None
        self.comments: Optional[list[str]] = None
        self.notes: Optional[list[Note]] = None
        self.polyphony: int = 0

    def _set_meta_data(self, piece: Piece) -> None:
        try:
            db.savepoint('_set_meta_data')
            self._set_meta_data1(piece)
            db.commit_savepoint('_set_meta_data')
        except KeyboardInterrupt:
            db.unsavepoint('_set_meta_data')
            raise KeyboardInterrupt
        except Exception as e:
            db.unsavepoint('_set_meta_data')
            logger.error(f'Error processing {piece}: {e}')

    def _set_meta_data1(self, piece: Piece) -> None:
        self.piece = piece
        print(f'Setting key signatures for {piece.sourceFile}')
        self.notes = piece.notes()
        if len(self.notes) == 0:
            raise ValueError(f'No notes!')
        self.notes.sort(key=lambda note: note.rawOffset)
        ka_key = Transposer(self.notes)
        infer_pitch, infer_mode = ka_key.infer_key()
        infer_pitch = pitch_class(infer_pitch, 'sharp')
        meta_pitch = Meta.get_by_type(piece=self.piece.ID, type='keypitch')
        meta_mode = Meta.get_by_type(piece=self.piece.ID, type='keymode')
        if meta_pitch is None or meta_mode is None:
            logger.warning(f'Key signature missing, inferred {infer_pitch} {infer_mode}')
            self._add_replace_meta(type='keypitch', value=infer_pitch)
            self._add_replace_meta(type='keymode', value=infer_mode)
        else:
            piece_pitch = pitch_class(meta_pitch.value, 'sharp')
            piece_mode = meta_mode.value
            if piece_pitch != infer_pitch or piece_mode != infer_mode:
                msg = (f'Key signature mismatch: source {piece_pitch} {meta_mode.value} '
                       f'inferred {infer_pitch} {infer_mode} for {piece.ID} {piece.file}')
                logger.warning(msg)
                self._add_replace_meta(type='badkey', value=msg)
                # Use the inferred key when midi file is C Major, most often wrong
        self._add_replace_meta(type='inferpitch', value=infer_pitch)
        self._add_replace_meta(type='infermode', value=infer_mode)
        is_major = (infer_mode == 'major')
        optimal_transposition = ka_key.optimum_transposition()
        transpose_mode = 'major' if is_major else 'minor'
        transpose_pitch = midi_to_note(60 - optimal_transposition)
        self._add_replace_meta(type='transpose', value=optimal_transposition)
        self._add_replace_meta(type='transposepitch', value=transpose_pitch)
        self._add_replace_meta(type='transposemode', value=transpose_mode)
        polyphony, top_bar = self._analyze_polyphony()
        self._add_replace_meta('polyphony', polyphony)
        self._add_replace_meta('polybar', top_bar)
        self._update_database()

    def _add_replace_meta(self, type: str, value: Any):
        meta = Meta.get_by_type(piece=self.piece.ID, type=type)
        if meta is None:
            Meta.create(piece=self.piece.ID, type=type, value=value)
        elif meta.value != value:
            meta.update(value=value)

    def _analyze_polyphony(self) -> Tuple[int, int]:
        """
        Determines the maximum polyphony in the piece while handling overlapping notes,
        removing duplicates, and ensuring proper event handling.
        """
        short_note_threshold: float = 1 / 64  # Grace note threshold
        sustained_note_threshold: float = 0.25  # Cap for sustained note duration
        shortening_amount: float = 1 / 256  # Minor shortening for end times
        note_events: list[Tuple[float, int, Note]] = []
        unique_notes = set()
        # Ignore the last 10% of the piece
        bulk: int = int(len(self.notes) * 9 / 10)
        for note in self.notes[:bulk]:
            # Exclude short notes
            if note.Duration > short_note_threshold:
                key = (note.Offset, note.Duration)
                if key not in unique_notes:
                    unique_notes.add(key)
                    # Generate start and end events with shortened durations
                    adjusted_duration = min(note.Duration, sustained_note_threshold)
                    note_events.append((note.Offset, 1, note))  # Start event
                    note_events.append((note.Offset + adjusted_duration - shortening_amount, -1, note))  # End event
        note_events.sort(key=lambda x: (x[0], x[1] * -1))
        max_polyphony: int = 0
        current_polyphony: int = 0
        top_bar: int = 0
        for time, change, note in note_events:
            current_polyphony += change
            if current_polyphony > max_polyphony:
                max_polyphony = current_polyphony
                top_bar = note.bar
        return max_polyphony, top_bar

    def _update_database(self) -> None:
        """Update the database with quantized note information."""
        updates = []
        for note in self.notes:
            updates.extend([
                ('Offset', note.Offset, note.ID),
                ('Duration', note.Duration, note.ID),
                ('bar', note.bar, note.ID),
                ('beat', note.beat, note.ID)
            ])
        Note.bulk_update(updates)


def set_meta_data(name: str, corpus_dir: str = _CORPUS) -> None:
    global db
    assert name.lower() != "bach", (
        "bach.db is retired read-only for provenance (canonical_corpus_spec.md section 12): "
        "setmetadata rewrites bar/beat and corpus_normalise defaults tempo -- the exact "
        "silent writes that produced #0204. It is never written again; Bach analysis "
        "moves to canonical.db (src/corpus/tools/canonical). Name another composer."
    )
    db_path = os.path.join(corpus_dir, f"{name}.db")
    open_corpus(db_path)  # points DatabaseManager at <corpus_dir>/<name>.db
    db = get_db()
    normalise_corpus(db)  # default missing tempo + drop empty tracks (in place)
    pieces = Piece.select("SELECT * FROM tPiece")
    assert pieces is not None, f"no tPiece rows in {name}.db"
    num_pieces: int = len(pieces)
    print(f"Setting meta data for {num_pieces} pieces in {name}.db")
    processed: int = 0
    try:
        for piece in pieces:
            ks = Set_Meta_Data()
            ks._set_meta_data(piece)
            processed += 1
            db.commit()
    except KeyboardInterrupt:
        print('Keyboard interrupt!')
    db.commit(final=True)
    print(f"Done: {processed}/{num_pieces} pieces processed in {name}.db")


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Set inferred key / transposition / polyphony metadata on vendored corpus DB(s)."
    )
    parser.add_argument(
        'database', nargs='+',
        help="corpus DB name(s) under the corpus dir (e.g. telemann vivaldi)",
    )
    parser.add_argument('--corpus', default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    args = parser.parse_args()
    for name in args.database:
        set_meta_data(name, args.corpus)
