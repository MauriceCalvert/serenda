"""The chord roll (perf-render P4) on the raw event list. Split out of ``exordium_writer``
(M008 size) and re-imported there, so ``_build_mid`` and the perf-render tests resolve it
unchanged. Byte-neutral for the keyboard corpus path (no dialects) and for every shipped mix
(none names a target that rolls).

The consort played-length pass (P3) that shared this module moved to
``exordium.exordium_played_length`` on 2026-09-29 (the Philharmonia cello landing, phase A), and
the roll became END-PRESERVING at the same time: it runs AFTER the played-length pass
(``exordium_shape``), and a rolled note starts later but releases when its chord does, so it never
makes an overlap the phrasing did not.
"""
from fractions import Fraction

from common.constants import MIDI_DATA_MAX
from common.note_event import NoteEvent as _Event
from humanisation.target import RenderTarget
from midi.subject_writer import _to_ticks, TICKS_PER_QUARTER, TICKS_PER_WHOLE

# Chord roll + voicing (perf-render P4). A block chord -- a vertical of at least
# this many notes attacking at one tick -- is spread by the target's
# chord_roll_ms per note (lowest-first for direction up) and its top note's
# velocity is lifted. A 2-note contrapuntal vertical stays unrolled, so a
# non-chordal keyboard genre is byte-identical through any target; and with
# target=None (the corpus path) the roll never runs at all. The target is the one
# every voice's dialect shares (`exordium_dialect.roll_dialect`); no shipped mix
# names a target that rolls, so since 2026-09-29 the roll runs in tests alone.
_BLOCK_CHORD_MIN_NOTES: int = 3
_TOP_OF_CHORD_VELOCITY_LIFT: int = 6
_MS_PER_MINUTE: int = 60_000


def _apply_chord_roll(
    events: list[_Event],
    target: RenderTarget | None,
    tempo_bpm: int,
) -> list[_Event]:
    """Spread block chords (perf-render P4): a vertical of at least
    `_BLOCK_CHORD_MIN_NOTES` notes attacking at one tick is staggered by the
    target's `chord_roll_ms` per note (lowest-first for direction up, highest
    first for down), and the top note's velocity is lifted. The roll keeps each
    note's END: a rolled note starts `delay` later and plays `delay` shorter, so the
    chord releases together and the roll adds no overlap; a note shorter than its
    delay is refused (the roll would leave nothing of it). `target=None`, a zero
    `chord_roll_ms`, or a texture with no block chords leaves the events
    untouched -- so the corpus path and every contrapuntal genre are
    byte-identical.

    Scope is deliberate: a vertical is grouped by onset tick ACROSS voices, so
    any simultaneity of 3+ attacks on a chord-roll target is treated as a chord
    to spread -- this is the harpsichord idiom (the player rolls the chord
    whatever its voice-leading origin). A consort opts out the right way, by
    seating voices whose targets carry no `chord_roll` (`chord_roll_ms` 0), so
    independent wind/string lines are never desynchronised. *target* is the one
    dialect every voice shares (`exordium_dialect.roll_dialect`, which refuses voices
    that disagree)."""
    if target is None or target.chord_roll_ms <= 0.0:
        return events
    roll_ticks: int = round(
        target.chord_roll_ms * TICKS_PER_QUARTER * tempo_bpm / _MS_PER_MINUTE)
    if roll_ticks <= 0:
        return events
    by_onset: dict[int, list[int]] = {}
    for i, ev in enumerate(events):
        by_onset.setdefault(_to_ticks(ev.onset), []).append(i)
    out: list[_Event] = list(events)
    for indices in by_onset.values():
        if len(indices) < _BLOCK_CHORD_MIN_NOTES:
            continue
        ordered: list[int] = sorted(
            indices, key=lambda i: events[i].pitch,
            reverse=not target.chord_roll_up)
        top_index: int = max(indices, key=lambda i: events[i].pitch)
        for rank, i in enumerate(ordered):
            ev: _Event = events[i]
            delay: Fraction = Fraction(rank * roll_ticks, TICKS_PER_WHOLE)
            velocity: int = (
                min(MIDI_DATA_MAX, ev.velocity + _TOP_OF_CHORD_VELOCITY_LIFT)
                if i == top_index else ev.velocity
            )
            assert delay < ev.duration, (
                f"chord roll: the note {ev.pitch} (channel {ev.channel}) of the {len(indices)}-note chord at "
                f"{ev.onset} lasts {ev.duration}, no longer than its roll delay {delay} (rank {rank} x "
                f"{roll_ticks} ticks at target {target.name!r}); rolled it would sound nothing. Shorten the "
                f"target's chord_roll_ms or keep such chords out of a rolling target")
            out[i] = _Event(
                onset=ev.onset + delay, duration=ev.duration - delay, pitch=ev.pitch,
                channel=ev.channel, velocity=velocity)
    return out
