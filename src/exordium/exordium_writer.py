"""Write exordium listening demos and cell parade from a single generation.

Run from the serenda root:
    python tools/exordium_writer.py [--seed N] [--key C] [--tempo 100]

Generates once with fugue_2 (stricter constraints), derives octave answer.

Produces in output/exordium/:
    <key>_<seed>.subject.yaml       -- reloadable subject pair with both answers
    invention_<key>_<seed>.mid/.note -- exordium demo (octave answer)
    fugue_2_<key>_<seed>.mid/.note   -- exordium demo (fifth answer)
    <key>_<seed>.cells.mid/.note     -- cell pair parade (top vertical pairs)

This module is a FACADE: the generation, octave/tessitura math, MIDI/.note writers,
and CLI orchestration live in ``exordium_*`` siblings and are re-imported below so
external callers resolve the public names from ``exordium.exordium_writer`` unchanged.
"""
import argparse
import logging
import random
import sys
from pathlib import Path

from common.constants import _ROOT
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

# Public surface re-exported from the siblings (byte-for-byte API stability).
from common.note_event import NoteEvent as _Event
from exordium.exordium_octave import (
    SUBJECT_MIDI_CEILING,
    SUBJECT_MIDI_FLOOR,
    MIN_VOICE_SEPARATION_ST,
    _anchor_octave_in_band,
    _build_onsets,
    _count_crossings,
    _has_collision_with_events,
    _load_tessitura_ceiling,
    _octaves_in_band,
    _pick_voice_octave,
)
from exordium.exordium_safe_octave import _find_safe_octave
from exordium.exordium_events import (
    _build_exordium_events,
    _make_pair_for_genre,
)
from exordium.exordium_cell_parade import (
    CELL_PARADE_GAP,
    CELL_PARADE_MAX_PAIRS,
    _build_cell_parade_events,
)
from exordium.exordium_perf import (
    _apply_chord_roll,
    _apply_keyswitch_phrasing,
    _ks_velocity,
)
from exordium.exordium_ccrender import (
    _append_dynamic_cc,
    _append_keyswitch,
    _append_level_cc,
    _dynamic_cc_points,
    _level_cc_points,
)
from exordium.exordium_buildmid import (
    MidiWriter,
    NOTE_WRITER,
    NoteWriter,
    REAL_MID_WRITER,
    RealNoteWriter,
    _build_mid,
    _write_mid,
    _write_note,
)

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "exordium"


def main() -> None:
    """Generate once, write exordium demos for both genres, cell parade, and subject YAML."""
    # Lazy import: the CLI runner pulls in the brief resolver (and the CP-SAT
    # subject engine), which imports the composition_model registry -- a cycle if
    # taken at module load. main() is CLI-only, so importing here keeps the
    # library import path acyclic.
    from exordium.exordium_writer_cli import run_exordium
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Exordium listening demo writer",
    )
    parser.add_argument("--seed", type=int, default=None, help="Seed (default: random)")
    parser.add_argument("--key", type=str, default="C", help="Home key (default: C)")
    parser.add_argument("--tempo", type=int, default=100, help="Tempo BPM (default: 100)")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR, help="Output directory")
    args: argparse.Namespace = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")
    seed: int = args.seed if args.seed is not None else random.randint(0, 2**31 - 1)
    logger.info("Seed: %s", seed)
    run_exordium(out=args.out, key=args.key, seed=seed, tempo=args.tempo)


if __name__ == "__main__":
    main()
