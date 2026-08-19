"""Write MIDI / .note / .yaml / stats from a ``GeneratedSubjectPair`` -- the serialisation
facade for the subject-writer infrastructure.

Relocated from ``subject_generator`` to ``src/midi/`` (retirement Phase 3): this is
load-bearing shared output infra (the render/`exordium`/`driver` paths draw its constants and
helpers), not part of the retired subject generator. The old subject-writer DEMO CLI (the
listening-sample generator with its kopfmotiv-fragment and cell-pair spans) was retired with the
kopfmotiv engine (Phase 5).

Facade module (M008 size split): the logic lives in sibling modules -- ``subject_writer_shared``
(constants + primitive voice helpers), ``subject_writer_events`` (``_build_events``),
``subject_writer_midi`` (``write_mid`` / ``write_note``), ``subject_writer_yaml`` (``write_yaml``),
``subject_writer_stats`` (``write_stats``). The public names are re-imported below so external
call sites resolve unchanged.
"""
import argparse
import logging
from pathlib import Path

from common.constants import _ROOT

__all__ = [
    "AFFECTS_DIR",
    "GENRES_DIR",
    "TICKS_PER_QUARTER",
    "VOICE_VELOCITIES",
]


# The pure degree->MIDI helper has a single home in theory.harmony (#0088,
# A007/L017; hoisted in component_refactor_plan.md Phase 1). midi_name + the
# NOTE_NAMES table joined it; the NoteEvent output type and bar_length live in
# common/theory infra too -- the output writers + test fakes share them, so this
# engine module no longer defines them (aliased to the old private names so every
# call site stays byte-identical).
from common.note_event import NoteEvent as _Event, midi_name as _midi_name
from midi.subject_writer_events import _build_events
from midi.subject_writer_midi import write_mid, write_note
from midi.subject_writer_shared import (
    _add_voice,
    _to_ticks,
    AFFECTS_DIR,
    CS1_OCTAVE_OFFSET,
    CS2_OCTAVE_OFFSET,
    FRAGMENT_SHIFTS,
    GAP_BARS,
    GENRES_DIR,
    OUTPUT_DIR,
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    VOICE_VELOCITIES,
)
from midi.subject_writer_stats import write_stats
from midi.subject_writer_yaml import write_yaml

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
