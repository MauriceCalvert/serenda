"""The per-span emit tail (recipe_driven_realizer.md S4.6 / S7.3 / S7.7).

Accumulated `RawVoices` are spelled ONCE per span (both voices coordinated, A007), range-guarded
(L003), and passed through the falsifiable detectors (find_pair_parallels within-span; the
walking-bass stall guard). Detected faults are LOGGED and generation continues (D010/D012/D015:
a musical fault never aborts) -- the piece_checker gate is the whole-body backstop. The stall guard
judges only the bars whose PLANNED holder walks (`holder_by_bar`, S1.0 C6): a drone bar is exempt (a
held pedal is a pedal by design, R015 amended), and so is a bar that sounds only the pedal pitch.
"""
from __future__ import annotations

import logging
from dataclasses import replace
from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from emission.emit import RawVoices, spell_and_emit
from emission.bass_rhythm import bass_rhythm_faults
from theory.grid_harmony import slot_at

_LOG = logging.getLogger(__name__)


def _keyed(
    notes: list[Note], spec: FigurationSpec, *,
    harmonic_grid: HarmonicGrid, bar_length: Fraction, holder_voice: int,
) -> list[Note]:
    """Stamp each note with the KEY its degree is expressed in -- finding 0179, whose crash is a
    degree read in one key while the key is stamped from another.

    The two voices of a VM span mint their degree in DIFFERENT keys, so one stamp does not fit both:

      * The RUNNER's degree is a diatonic POSITION in the span's frame
        (`realize_ladder.degree_of_pos` over `key_pos_midi(spec.from_key)`), so its key is
        `spec.from_key`.
      * The HOLDER voices (walk / follower / companion) mint their degree with
        `degree_in_key(pitch, ctx.slot.local_key)` -- the GRID SLOT's key at the bar, because a
        chord tone is diatonic in its chord's LOCAL key, not necessarily in the frame.

    While the two keys agree (no key-area seam inside the span) a single `from_key` stamp was
    correct, which is why this only surfaced once the journey moved the harmony through more keys.
    Where a seam falls inside a span (`slot.local_key != spec.from_key`) the old blanket `from_key`
    stamp put the holder's degree in the wrong key and the speller's consistency assert fired at
    ENGRAVE (0179, exactly). The holder is now stamped off the SAME slot its degree was read from --
    `slot_at(grid, bar_start)` -- so the degree and its key are one fact that cannot drift, exactly
    as the fortspinnung tower already stamps the per-onset slot key (0179
    resolution, "the same slot the emitter read, not a downstream re-derivation").

    A note a primitive already keyed (a per-note tonicisation) is left as it set it."""
    out: list[Note] = []
    for n in notes:
        if n.local_key is not None:
            out.append(n)
            continue
        if n.voice == holder_voice:
            bar_start: Fraction = (n.onset // bar_length) * bar_length
            key: str = slot_at(grid=harmonic_grid, onset=bar_start).local_key
        else:
            key = spec.from_key
        out.append(replace(n, local_key=key))
    return out


def emit_span(
    *, raw: RawVoices, harmonic_grid: HarmonicGrid, scoring: Scoring, spec: FigurationSpec,
    bar_length: Fraction, runner_voice: int, holder_voice: int, walk_bars: tuple[int, ...], pedal_pitch: int,
) -> list[Note]:
    """Spell + range-guard + detect (log) the accumulated span; return the spelled Notes."""
    notes = _keyed(
        spell_and_emit(raw=raw, harmonic_grid=harmonic_grid), spec,
        harmonic_grid=harmonic_grid, bar_length=bar_length, holder_voice=holder_voice)
    last_bar = spec.start_bar + spec.bars - 1
    assert_in_range(notes=notes, scoring=scoring, where=f"realizer span bars {spec.start_bar}-{last_bar}")
    runner = [n for n in notes if n.voice == runner_voice]
    holder = [n for n in notes if n.voice == holder_voice]
    for fault in find_pair_parallels(runner, holder, runner_voice, holder_voice):
        _LOG.warning("realizer within-span parallel at onset %s: %s", fault.onset, fault.detail)
    for message in bass_rhythm_faults(notes=notes, bars=walk_bars, bar_length=bar_length,
                                      holder_voice=holder_voice, pedal_pitch=pedal_pitch):
        _LOG.warning("realizer span stall (bars %s-%s): %s", spec.start_bar, last_bar, message)
    return notes
