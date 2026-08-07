"""The per-span emit tail (recipe_driven_realizer.md S4.6 / S7.3 / S7.7).

Accumulated `RawVoices` are spelled ONCE per span (both voices coordinated, A007), range-guarded
(L003), and passed through the falsifiable detectors (find_pair_parallels within-span; the
walking-bass stall guard). Detected faults are LOGGED and generation continues (D010/D012/D015:
a musical fault never aborts) -- the piece_checker gate is the whole-body backstop. The drone
holder is exempt from the walking-bass stall guard (a held pedal is a pedal by design, R015 amended).
"""
from __future__ import annotations

import logging
from dataclasses import replace
from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from figuration._emit import RawVoices, spell_and_emit
from figuration.figuration_checker import figuration_bass_rhythm_faults

_LOG = logging.getLogger(__name__)


def _keyed(notes: list[Note], spec: FigurationSpec) -> list[Note]:
    """Stamp each note with the KEY its degree is expressed in -- this span's `from_key`.

    Finding 0179: the emitter that MINTS a note sets `Note.local_key`; the speller reads it and
    never re-derives the key. Every other renderer in the tree does this at its own tail
    (`render_figuration`, the gait span, arioso, melody_core, the surface renderer, the cadence
    pipeline). The realizer did not, so a VM-rendered span carried `local_key=None` all the way to
    `output.spelling.spell_voice`, whose assert fired at ENGRAVE time -- after the notes were
    composed and range-guarded, so the failure looked like an output bug rather than a missing
    stamp. It is here, at the one shared emit tail, so every VM span is covered by construction and
    a new primitive cannot forget it.

    A note a primitive already keyed (a per-note tonicisation) is left as it set it, matching
    `render_figuration`'s contract exactly."""
    return [n if n.local_key is not None else replace(n, local_key=spec.from_key) for n in notes]


def emit_span(
    *, raw: RawVoices, harmonic_grid: HarmonicGrid, scoring: Scoring, spec: FigurationSpec,
    bar_length: Fraction, runner_voice: int, holder_voice: int, drone_holder: bool,
) -> list[Note]:
    """Spell + range-guard + detect (log) the accumulated span; return the spelled Notes."""
    notes = _keyed(spell_and_emit(raw=raw, harmonic_grid=harmonic_grid), spec)
    last_bar = spec.start_bar + spec.bars - 1
    assert_in_range(notes=notes, scoring=scoring, where=f"realizer span bars {spec.start_bar}-{last_bar}")
    runner = [n for n in notes if n.voice == runner_voice]
    holder = [n for n in notes if n.voice == holder_voice]
    for fault in find_pair_parallels(runner, holder, runner_voice, holder_voice):
        _LOG.warning("realizer within-span parallel at onset %s: %s", fault.onset, fault.detail)
    if not drone_holder:
        for message in figuration_bass_rhythm_faults(notes, spec, bar_length):
            _LOG.warning("realizer span stall (bars %s-%s): %s", spec.start_bar, last_bar, message)
    return notes
