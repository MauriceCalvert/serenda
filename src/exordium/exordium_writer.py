"""The exordium MIDI / .note writer facade.

This module is a FACADE: the octave/tessitura math, the performance passes and the
MIDI/.note writers live in ``exordium_*`` siblings and are re-imported below, so the driver
modules, chromatic.panel_render and the test fakes resolve the public names from
``exordium.exordium_writer`` unchanged.

It once also fronted a listening-demo CLI (``exordium_writer_cli.py`` with
``tools/exordium/exordium_writer_cli_entry.py``: one subject generation written out as an
invention demo and a fugue demo). That CLI was deleted with the kopfmotiv engine at 128812bf.
Its event builders (``exordium_events._build_exordium_events`` / ``_make_pair_for_genre``) and
the ``tools/exordium/exordium_all_keys.py`` sweep that ran it followed on 2026-09-15 (#0375).
"""
import logging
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
    _has_collision_with_events,
    _load_tessitura_ceiling,
    _octaves_in_band,
    _exposition_octaves,
)
from exordium.exordium_safe_octave import _find_safe_octave
from exordium.exordium_perf import _apply_chord_roll
from exordium.exordium_played_length import _apply_played_length, _role_velocity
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
