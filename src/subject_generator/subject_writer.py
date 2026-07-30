"""Write MIDI and .note listening demo files from GeneratedSubjectPair output.

Run from the serenda root:
    python tools/subject_generator/subject_writer_cli_entry.py [--affect Freude] [--genre invention]
                                   [--n 10] [--tempo 80] [--seed 0]
                                   [--out output/subjects]

Each subject is written as:
    <out>/<affect>_<key>_<seed:04d>.mid
    <out>/<affect>_<key>_<seed:04d>.note

Demo spans per file (one gap bar between each):
    1  Subject solo
    2  CS1 solo
    3  Subject + CS1
    4  CS2 solo / Subject + CS1 + CS2      (3-voice only)
    5  Inversion solo: the subject melodically inverted around its head
    6  Stretto parade: the subject against a delayed copy of itself at EVERY
       viable delay (tightest first), then against its melodic inversion;
       follower one octave below (subject_stretto viability, ported from
       andante/motifs/writers.py -- replaces the old single fixed-onset stretto)
    7  Fragments: Kopfmotiv played in descending diatonic sequence
    8  Clean vertical cell pairs

The .yaml carries the real stretto_offsets and inversion_stretto_offsets the
parade plays (both were formerly hardcoded empty).

Facade module (M008 size split): the generation logic now lives in sibling
modules -- subject_writer_shared (constants + primitive voice helpers),
subject_writer_events (_build_events), subject_writer_midi (write_mid/write_note),
subject_writer_yaml (write_yaml), subject_writer_stats (write_stats), and
subject_writer_cli (the process-pool task and main's steps). The public names are
re-imported below so external call sites resolve unchanged.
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
from subject_generator.subject_writer_cli import (
    build_seeds,
    run_generation,
    write_outputs,
    _generate_one,
)
from subject_generator.subject_writer_events import _build_events
from subject_generator.subject_writer_midi import write_mid, write_note
from subject_generator.subject_writer_shared import (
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
from subject_generator.subject_writer_stats import write_stats
from subject_generator.subject_writer_yaml import write_yaml

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
