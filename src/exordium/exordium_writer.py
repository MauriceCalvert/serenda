"""Write exordium listening demos and cell parade from a single generation.

Run from the serenda root:
    python tools/exordium/exordium_writer_cli_entry.py [--seed N] [--key C] [--tempo 100]

Generates once with fugue (stricter constraints), derives octave answer.

Produces in output/exordium/:
    <key>_<seed>.subject.yaml       -- reloadable subject pair with both answers
    invention_<key>_<seed>.mid/.note -- exordium demo (octave answer)
    fugue_<key>_<seed>.mid/.note   -- exordium demo (fifth answer)
    <key>_<seed>.cells.mid/.note     -- cell pair parade (top vertical pairs)

This module is a FACADE: the generation, octave/tessitura math, MIDI/.note writers,
and CLI orchestration live in ``exordium_*`` siblings and are re-imported below so
external callers resolve the public names from ``exordium.exordium_writer`` unchanged.
"""
import argparse
import logging
import random
from pathlib import Path

from common.constants import _ROOT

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
    _apply_played_length,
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
