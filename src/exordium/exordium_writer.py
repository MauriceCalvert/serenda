"""Write exordium listening demos and cell parade from a single generation.

Run from the serenda root:
    python tools/exordium_writer.py [--seed N] [--key C] [--tempo 100]

Generates once with fugue_2 (stricter constraints), derives octave answer.

Produces in output/exordium/:
    <key>_<seed>.subject.yaml       -- reloadable subject pair with both answers
    invention_<key>_<seed>.mid/.note -- exordium demo (octave answer)
    fugue_2_<key>_<seed>.mid/.note   -- exordium demo (fifth answer)
    <key>_<seed>.cells.mid/.note     -- cell pair parade (top vertical pairs)
"""
import argparse
import dataclasses
import logging
import random
import sys
import typing
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

import yaml

from common.constants import _ROOT, MIDI_DATA_MAX, MIDI_PROGRAM_HARPSICHORD
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import mido

from common.domain import (
    CellTables,
    ExordiumEvent,
    ExordiumRecipe,
    GeneratedSubjectPair,
    ResolvedBrief,
)
from exordium.exordium_recipe import load_recipe, resolve_recipe
from theory.subject_yaml import save_subject_yaml
from subject_generator.cells import Cell
from humanisation.curve import ControlCurve
from humanisation.target import RenderTarget, VoiceCurves
from mix.ensemble import DuckTreatment
from mix.instrument_mix import InstrumentMix
from mix.resolve import LevelRide, MixPlan
from subject_generator.subject_writer import (
    _add_voice,
    _to_ticks,
    GENRES_DIR,
    AFFECTS_DIR,
    TICKS_PER_QUARTER,
    TICKS_PER_WHOLE,
    VOICE_VELOCITIES,
)
from common.note_event import NoteEvent as _Event, midi_name as _midi_name
from theory.harmony import degrees_to_midi_with_octave
from theory.metre import bar_length as _bar_length

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "exordium"

# Minimum vertical separation between simultaneous voices (semitones).
MIN_VOICE_SEPARATION_ST: int = 3


def _load_tessitura_ceiling() -> int:
    """The planning ceiling from the instrument data (#0018, L017).

    The driver hardwires the harpsichord (v1_plan ruling 2); the
    right hand's tessitura_high is the single source of truth for
    the exordium's register budget."""
    path: Path = _ROOT / "data" / "instruments" / "harpsichord.yaml"
    assert path.exists(), f"Instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    actuators: dict[str, dict] = {a["name"]: a for a in data["actuators"]}
    rh: dict = actuators["right_hand"]
    assert "tessitura_high" in rh, (
        "harpsichord.yaml right_hand needs tessitura_high (#0018); "
        "the exordium register budget reads it"
    )
    return int(rh["tessitura_high"])


# Target MIDI range for all voices. The ceiling is the instrument's
# tessitura (C6 per OD-4), NOT its last key.
SUBJECT_MIDI_FLOOR: int = 53   # F3
SUBJECT_MIDI_CEILING: int = _load_tessitura_ceiling()

# Ceiling-excess pricing in _find_safe_octave: superlinear, so a large
# breach (the #0008 class 1 escape, e.g. G6 = +7) costs more than the
# collision it dodges (1000), while a 1-2 semitone visit above the
# tessitura stays affordable. The floor is priced linearly (FLOOR_DEFICIT_*)
# because the keyboard frame floor is a SOFT register preference, not a hard
# bound -- the left hand legitimately lives below it. A consort voice, whose
# band IS its hard instrument compass, instead passes band_is_hard=True so an
# out-of-band octave is excluded outright (R014: range never relaxed), rather
# than merely priced (#0079).
CEILING_EXCESS_LINEAR: float = 50.0
CEILING_EXCESS_QUADRATIC: float = 150.0
FLOOR_DEFICIT_LINEAR: float = 50.0

# Cell parade settings.
CELL_PARADE_MAX_PAIRS: int = 100
CELL_PARADE_GAP: Fraction = Fraction(1)  # one whole-note gap between clips

# CC11 (expression) baseline for a sustained target that carries an expression
# trim: a fixed level near the top so the dynamic CC (e.g. CC1) shapes the bloom
# on top of it, not against it (spec 3.1). Used only by the target-agnostic
# CC/keyswitch path of `_write_mid`; the keyboard byte-identity path never
# reaches it.
_EXPRESSION_TRIM_VALUE: int = 100

# Chord roll + voicing (perf-render P4). A block chord -- a vertical of at least
# this many notes attacking at one tick -- is spread by the target's
# chord_roll_ms per note (lowest-first for direction up) and its top note's
# velocity is lifted. A 2-note contrapuntal vertical stays unrolled, so a
# non-chordal keyboard genre is byte-identical through any target; and with
# target=None (the corpus path) the roll never runs at all.
_BLOCK_CHORD_MIN_NOTES: int = 3
_TOP_OF_CHORD_VELOCITY_LIFT: int = 6
_MS_PER_MINUTE: int = 60_000

# A keyswitch note carries no audible velocity of its own (it only selects a
# sample); the spec fixes it at 1 so it is never mistaken for a played note.
_KEYSWITCH_VELOCITY: int = 1

# Keyswitch-target note phrasing (perf-render P3, design 4 "overlap and keyswitch
# must agree"). A sampled library in a Mono/legato mode glides between any two
# notes that touch or overlap, and re-attacks only across a clear gap. So for a
# keyswitch target the note length is set from its label, as a fraction of the
# gap to the next onset in the same voice: a `legato` note keeps the most length
# (connected but re-attacks); `staccato` the least (short and crisp). A LEAD voice
# plays its instrument's fills crisp; a DUCKed voice cushions under it (more
# legato, gentler staccato, attack trimmed) so a shared downbeat reads as lead +
# accompaniment, not equal attacks. Applied only for keyswitch targets, so
# velocity/duration (keyboard) renders are byte-identical.
#
# Every number here was a `_KS_*` constant tuned by hand on 2026-06-26; it is now
# DATA (render_mix spec): the LEAD fills/boost/rest-threshold live in the
# instrument mix (`data/humanisation/mix/<instrument>.yaml`), the DUCK treatment
# (trim + override fills) in the ensemble (`data/ensembles/<name>.yaml`), and which
# voice leads when comes from the `MixPlan` the resolver hands the writer (a static
# voice-0 lead at M1/M2, the lead timeline at M3). The writer reads the mix; it no
# longer owns the values.


# ---------------------------------------------------------------------------
# Octave / tessitura helpers
# ---------------------------------------------------------------------------


def _pick_voice_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    default_octave: int,
    floor: int = SUBJECT_MIDI_FLOOR,
    ceiling: int = SUBJECT_MIDI_CEILING,
) -> int:
    """Choose an opening octave that keeps a voice within its register band.

    *floor* / *ceiling* are the voice's compass band. They default to the
    keyboard-wide tessitura band (the single harpsichord body); a consort
    voice rides its OWN instrument, so the caller passes that instrument's
    planning band (#0079, A006: reach the instrument through the scoring
    model). Voice-agnostic (D011): the band is the only register input, so
    no soprano/bass branching is needed."""
    assert floor < ceiling, (
        f"_pick_voice_octave: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )

    def line_at(octave: int) -> list[int]:
        return degrees_to_midi_with_octave(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=opening_degree,
            opening_octave=octave,
        )

    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            midi: list[int] = line_at(octave=oct)
            if min(midi) >= floor and max(midi) <= ceiling:
                return oct
    # No octave seats the whole line in band (the line is wider than the
    # compass, or it straddles an edge at the octave grid). Choose the
    # least-breach octave (#0079): the former fallback checked only the floor
    # and so could park a wide line above the ceiling. Ties to the octave
    # nearest the default, then the lower octave (deterministic, A005).
    candidates: list[tuple[int, int, int]] = []  # (excess, |oct-default|, oct)
    for oct in range(1, 8):
        line: list[int] = line_at(octave=oct)
        excess: int = sum(
            max(0, floor - p) + max(0, p - ceiling) for p in line
        )
        candidates.append((excess, abs(oct - default_octave), oct))
    return min(candidates)[2]


def _anchor_octave_in_band(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    preferred_octave: int,
    floor: int,
    ceiling: int,
) -> int:
    """The opening octave that seats a voice's line inside its compass band
    [*floor*, *ceiling*], preferring *preferred_octave* (the keyboard's
    octave-per-voice stack) when it already fits.

    #0079 (D010 prevent, A006, D011): a consort voice rides its own
    instrument, so the exposition's blind octave stack
    ``first - (voice - first)`` drops lower voices below their floor. This
    seats each voice in ITS instrument's band at the moment the octave is
    chosen -- never a downstream transpose (D008). When the preferred octave
    fits the band it wins (so a keyboard whose stack already lands in
    compass is byte-identical); otherwise the octave whose line has the
    least total out-of-band excess wins, ties broken toward the preferred
    octave then the lower octave (deterministic, A005). The band is the
    only register input (D011: no voice-name branching)."""
    assert floor < ceiling, (
        f"_anchor_octave_in_band: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )

    def line_for(octave: int) -> list[int]:
        return degrees_to_midi_with_octave(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=degrees[0],
            opening_octave=octave,
        )

    candidates: list[tuple[int, int, int]] = []  # (excess, |oct-pref|, oct)
    for octave in range(1, 8):
        line: list[int] = line_for(octave=octave)
        excess: int = sum(
            max(0, floor - p) + max(0, p - ceiling) for p in line
        )
        candidates.append((excess, abs(octave - preferred_octave), octave))
    best_excess, _dist, best_oct = min(candidates)
    return best_oct


def _octaves_in_band(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    floor: int,
    ceiling: int,
) -> set[int]:
    """The opening octaves whose whole line lies within [*floor*, *ceiling*].
    Used by the hard-band collision dodge (#0079): the set of octaves that
    keep a consort voice on its instrument."""
    in_band: set[int] = set()
    for octave in range(1, 8):
        line: list[int] = degrees_to_midi_with_octave(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=degrees[0],
            opening_octave=octave,
        )
        if all(floor <= p <= ceiling for p in line):
            in_band.add(octave)
    return in_band


def _build_onsets(durations: list[Fraction]) -> list[Fraction]:
    """Return cumulative onset positions from a list of durations."""
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(pos)
        pos += dur
    return onsets


def _find_safe_octave(
    degrees: list[int],
    pitch_levels: list[int],
    durations: list[Fraction],
    other_events: list[_Event],
    home_key: str,
    default_octave: int,
    start: Fraction = Fraction(0),
    voice_below: bool = False,
    floor: int = SUBJECT_MIDI_FLOOR,
    ceiling: int = SUBJECT_MIDI_CEILING,
    band_is_hard: bool = False,
) -> int:
    """Find an opening octave that avoids collisions with already-rendered events.

    When *voice_below* is True the candidate voice must stay strictly below
    *other_events* (L004).  Crossings are penalised at 500 per crossing note.

    *floor* / *ceiling* are the candidate voice's compass band, defaulting to
    the keyboard-wide tessitura band. When *band_is_hard* (a consort voice
    rides its own instrument, so the band IS its hard compass, #0079/R014),
    any octave whose line leaves [floor, ceiling] is excluded outright as
    long as some octave keeps the line in band -- the collision dodge may
    never drive a consort line off its instrument. The keyboard frame floor
    is a SOFT preference (the left hand lives below it), so the keyboard
    leaves band_is_hard False and the historic soft pricing stands --
    byte-identical. Voice-agnostic (D011)."""
    assert floor < ceiling, (
        f"_find_safe_octave: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )
    my_onsets: list[Fraction] = [start + o for o in _build_onsets(durations)]
    in_band_octaves: set[int] = (
        _octaves_in_band(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            floor=floor, ceiling=ceiling,
        )
        if band_is_hard else set()
    )
    # Default to an in-band octave when the band is hard and one exists, so a
    # default_octave that itself leaves the compass is never the fallback
    # (R014). Nearest to the requested default, ties to the lower octave.
    best_oct: int = default_octave
    if band_is_hard and in_band_octaves and default_octave not in in_band_octaves:
        best_oct = min(in_band_octaves, key=lambda o: (abs(o - default_octave), o))
    best_penalty: float = float("inf")
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            if band_is_hard and in_band_octaves and oct not in in_band_octaves:
                # R014: a consort voice's compass is hard. When an in-band
                # octave exists, never let the collision dodge pick one that
                # leaves the instrument (#0079).
                continue
            my_midi: list[int] = degrees_to_midi_with_octave(
                degrees=degrees,
                pitch_levels=pitch_levels,
                home_key=home_key,
                opening_degree=degrees[0],
                opening_octave=oct,
            )
            collision: bool = _has_collision_with_events(
                my_midi=my_midi,
                my_onsets=my_onsets,
                my_durations=durations,
                other_events=other_events,
            )
            crossing: int = 0
            if voice_below:
                crossing = _count_crossings(
                    my_midi=my_midi,
                    my_onsets=my_onsets,
                    my_durations=durations,
                    other_events=other_events,
                )
            ceiling_excess: int = max(0, max(my_midi) - ceiling)
            floor_deficit: int = max(0, floor - min(my_midi))
            # Mean vertical gap to the other voice beyond two octaves is
            # penalised: the old weights happily parked the answer 3-4
            # octaves below the subject to dodge a 3-semitone collision.
            gaps: list[int] = []
            for i, m_on in enumerate(my_onsets):
                for ev in other_events:
                    if ev.onset <= m_on < ev.onset + ev.duration:
                        gaps.append(abs(my_midi[i] - ev.pitch))
                        break
            mean_gap: float = sum(gaps) / len(gaps) if gaps else 0.0
            gap_excess: float = max(0.0, mean_gap - 24.0)
            penalty: float = (
                1000.0 * int(collision)
                + 500.0 * crossing
                + CEILING_EXCESS_LINEAR * ceiling_excess
                + CEILING_EXCESS_QUADRATIC * ceiling_excess * ceiling_excess
                + FLOOR_DEFICIT_LINEAR * floor_deficit
                + 100.0 * gap_excess
            )
            if penalty < best_penalty:
                best_penalty = penalty
                best_oct = oct
            if penalty == 0.0:
                return oct
    return best_oct


def _has_collision_with_events(
    my_midi: list[int],
    my_onsets: list[Fraction],
    my_durations: list[Fraction],
    other_events: list[_Event],
) -> bool:
    """Return True if any note is closer than MIN_VOICE_SEPARATION_ST to another sounding note."""
    for i, m_on in enumerate(my_onsets):
        for ev in other_events:
            ev_end: Fraction = ev.onset + ev.duration
            if ev.onset <= m_on < ev_end:
                if abs(my_midi[i] - ev.pitch) < MIN_VOICE_SEPARATION_ST:
                    return True
    return False


def _count_crossings(
    my_midi: list[int],
    my_onsets: list[Fraction],
    my_durations: list[Fraction],
    other_events: list[_Event],
) -> int:
    """Count notes where this (lower) voice crosses above the other (upper) voice.

    A crossing occurs when this voice's pitch >= any simultaneously sounding
    pitch in other_events.  L004: voice crossing is allowed only if intentional.
    """
    count: int = 0
    for i, m_on in enumerate(my_onsets):
        m_end: Fraction = m_on + my_durations[i]
        for ev in other_events:
            ev_end: Fraction = ev.onset + ev.duration
            if ev.onset < m_end and m_on < ev_end:
                if my_midi[i] >= ev.pitch:
                    count += 1
                    break
    return count


# ---------------------------------------------------------------------------
# Pair construction helpers
# ---------------------------------------------------------------------------


def _make_pair_for_genre(
    base_pair: GeneratedSubjectPair,
    answer_degrees: list[int],
    answer_durations: list[Fraction],
    answer_type: str,
) -> GeneratedSubjectPair:
    """Create a copy of base_pair with a different answer for genre-specific demos."""
    return dataclasses.replace(
        base_pair,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
    )


# ---------------------------------------------------------------------------
# Exordium event building
# ---------------------------------------------------------------------------


def _build_exordium_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for one exordium demo using the recipe interpreter."""
    recipe: ExordiumRecipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe,
        pair=pair,
        brief=brief,
    )
    key: str = pair.home_key
    events: list[_Event] = []
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list[_Event]] = {}
    for rev in resolved:
        if rev.material == "silent":
            continue
        if rev.voice not in voice_octaves:
            if not voice_octaves:
                default_oct: int = brief.opening_octave
                oct: int = _pick_voice_octave(
                    degrees=rev.degrees,
                    pitch_levels=rev.pitch_levels,
                    home_key=key,
                    opening_degree=rev.degrees[0],
                    default_octave=default_oct,
                )
            else:
                first_voice: int = min(voice_octaves.keys())
                oct = voice_octaves[first_voice] - (rev.voice - first_voice)
        else:
            oct = voice_octaves[rev.voice]
        other_events: list[_Event] = []
        for v, ev_list in voice_events.items():
            if v != rev.voice:
                other_events.extend(ev_list)
        rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
        overlapping: list[_Event] = [
            e for e in other_events
            if e.onset < rev_end and rev.onset < e.onset + e.duration
        ]
        if overlapping:
            oct = _find_safe_octave(
                degrees=rev.degrees,
                pitch_levels=rev.pitch_levels,
                durations=rev.durations,
                other_events=overlapping,
                home_key=key,
                default_octave=oct,
                start=rev.onset,
            )
        voice_octaves[rev.voice] = oct
        pre_len: int = len(events)
        _add_voice(
            events=events,
            degrees=rev.degrees,
            durations=rev.durations,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            opening_octave=oct,
            start=rev.onset,
            channel=rev.voice,
            velocity=VOICE_VELOCITIES[rev.voice],
        )
        voice_events.setdefault(rev.voice, []).extend(events[pre_len:])
    return events


# ---------------------------------------------------------------------------
# Cell pair parade
# ---------------------------------------------------------------------------


def _build_cell_parade_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for the cell pair parade: top N vertical pairs as two-voice clips."""
    assert pair.cell_tables is not None, "cell_tables required for cell parade"
    tables: CellTables = pair.cell_tables  # type: ignore[assignment]
    assert len(tables.vertical) > 0, "No vertical pairs in cell tables"
    key: str = pair.home_key
    events: list[_Event] = []
    scored: list[tuple[int, int, int, int, Fraction]] = []
    for (ci, cj), elist in tables.vertical.items():
        if tables.cells[ci].intervals == tables.cells[cj].intervals:
            continue
        total_clean: int = sum(len(e.clean_offsets) for e in elist)
        best_trans: int = 0
        best_off: Fraction = Fraction(0)
        best_count: int = 0
        zero: Fraction = Fraction(0)
        # Prefer entries that include offset 0 (simultaneous entry).
        # Among those, pick the one with the most clean offsets.
        # Fall back to stretto only if no entry has offset 0.
        for e in elist:
            has_zero: bool = zero in e.clean_offsets
            prev_has_zero: bool = best_off == zero and best_count > 0
            better: bool = (
                (has_zero and not prev_has_zero)
                or (has_zero == prev_has_zero and len(e.clean_offsets) > best_count)
            )
            if better:
                best_count = len(e.clean_offsets)
                best_trans = e.transposition
                best_off = zero if has_zero else sorted(e.clean_offsets)[0]
        scored.append((ci, cj, total_clean, best_trans, best_off))
    scored.sort(key=lambda x: x[2], reverse=True)
    pos: Fraction = Fraction(0)
    rendered: int = 0
    used_cells: set[int] = set()
    for ci, cj, _, best_trans, best_offset in scored:
        if rendered >= CELL_PARADE_MAX_PAIRS:
            break
        if ci in used_cells or cj in used_cells:
            continue
        cell_a: Cell = tables.cells[ci]
        cell_b: Cell = tables.cells[cj]
        a_pls: list[int] = [0] + list(accumulate(cell_a.intervals))
        b_intervals: tuple[int, ...] = cell_b.intervals
        b_degrees: list[int] = [((d - 1 + best_trans) % 7) + 1 for d in cell_b.degrees]
        b_pls: list[int] = [0] + list(accumulate(b_intervals))
        pre_a: int = len(events)
        e0: Fraction = _add_voice(
            events=events,
            degrees=list(cell_a.degrees),
            durations=list(cell_a.durations),
            pitch_levels=a_pls,
            home_key=key,
            opening_degree=cell_a.degrees[0],
            opening_octave=brief.opening_octave,
            start=pos,
            channel=0,
            velocity=84,
        )
        voice_a_events: list[_Event] = events[pre_a:]
        b_default_oct: int = brief.opening_octave - 1
        b_oct: int = _find_safe_octave(
            degrees=b_degrees,
            pitch_levels=b_pls,
            durations=list(cell_b.durations),
            other_events=voice_a_events,
            home_key=key,
            default_octave=b_default_oct,
            start=pos + best_offset,
            voice_below=True,
        )
        e1: Fraction = _add_voice(
            events=events,
            degrees=b_degrees,
            durations=list(cell_b.durations),
            pitch_levels=b_pls,
            home_key=key,
            opening_degree=b_degrees[0],
            opening_octave=b_oct,
            start=pos + best_offset,
            channel=1,
            velocity=72,
        )
        pos = max(e0, e1) + CELL_PARADE_GAP
        used_cells.add(ci)
        used_cells.add(cj)
        rendered += 1
        logger.info(
            "Cell parade: pair [%d, %d] trans=%d offset=%s",
            ci, cj, best_trans, best_offset,
        )
    all_ids: set[int] = set(range(len(tables.cells)))
    unpaired: set[int] = all_ids - used_cells
    if unpaired:
        logger.warning(
            "Cell parade: %d/%d cells unpaired: %s",
            len(unpaired), len(tables.cells), sorted(unpaired),
        )
    return events


# ---------------------------------------------------------------------------
# MIDI / .note writers
# ---------------------------------------------------------------------------


def _apply_chord_roll(
    events: list[_Event],
    target: RenderTarget | None,
    tempo_bpm: int,
) -> list[_Event]:
    """Spread block chords (perf-render P4): a vertical of at least
    `_BLOCK_CHORD_MIN_NOTES` notes attacking at one tick is staggered by the
    target's `chord_roll_ms` per note (lowest-first for direction up, highest
    first for down), and the top note's velocity is lifted. `target=None`, a zero
    `chord_roll_ms`, or a texture with no block chords leaves the events
    untouched -- so the corpus path and every contrapuntal genre are
    byte-identical.

    Scope is deliberate: a vertical is grouped by onset tick ACROSS voices, so
    any simultaneity of 3+ attacks on a chord-roll target is treated as a chord
    to spread -- this is the harpsichord idiom (the player rolls the chord
    whatever its voice-leading origin). A consort opts out the right way, by
    having no `chord_roll` in its descriptor (`chord_roll_ms` 0), so independent
    wind/string lines are never desynchronised."""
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
            out[i] = _Event(
                onset=ev.onset + delay, duration=ev.duration, pitch=ev.pitch,
                channel=ev.channel, velocity=velocity)
    return out


def _ks_velocity(
    velocity: int,
    label: str | None,
    is_lead: bool,
    instrument: InstrumentMix,
    duck: DuckTreatment,
) -> int:
    """The note-on velocity for a keyswitch note (spec section 4.4, the ownership
    rule): a LEAD note lifts by the instrument's per-label boost (a staccato bite);
    a DUCKed note trims by the ensemble's `velocity_trim` (attack bite only -- its
    loudness still rides the dynamic CC). Neither does the other's job."""
    if not is_lead:
        return max(1, velocity - duck.velocity_trim)
    return min(MIDI_DATA_MAX, velocity + instrument.boost_for(label))


def _apply_keyswitch_phrasing(
    events: list[_Event],
    target: RenderTarget | None,
    curves: dict[int, VoiceCurves] | None,
    mix: MixPlan | None,
) -> list[_Event]:
    """Set note lengths from their articulation label for a keyswitch target
    (perf-render P3, design 4 "overlap and keyswitch must agree"). A sampled
    library in Mono/legato mode glides between notes that touch or overlap and
    re-attacks only across a clear gap, so a uniform near-full length smears the
    whole line into one slur. The played length is a fraction (`fill`) of the gap
    to the next onset: a LEAD voice reads its instrument's per-label fill; a DUCKed
    voice the ensemble's cushioning override (spec section 5.1). A note already
    followed by a real rest keeps its natural attack. Untouched entirely for a
    non-keyswitch target, no labels, or no `mix` (the keyboard velocity/duration
    path stays byte-identical, and a keyswitch render with no ensemble keeps its
    note lengths -- only the keyswitch ARMING fires)."""
    if target is None or target.artic_mode != "keyswitch" or curves is None:
        return events
    if mix is None:
        return events
    out: list[_Event] = list(events)
    by_chan: dict[int, list[int]] = {}
    for i, ev in enumerate(events):
        by_chan.setdefault(ev.channel, []).append(i)
    for ch, indices in by_chan.items():
        voice_curves: VoiceCurves | None = curves.get(ch)
        if voice_curves is None or not voice_curves.articulation:
            continue
        instrument: InstrumentMix | None = mix.instrument_for(ch)
        if instrument is None:
            continue   # this voice has no mix entry: leave its lengths
        labels: dict[int, str] = voice_curves.articulation
        ordered: list[int] = sorted(indices, key=lambda i: events[i].onset)
        for pos, i in enumerate(ordered):
            if pos + 1 >= len(ordered):
                continue   # last note in the voice keeps its length
            ev: _Event = events[i]
            nxt: _Event = events[ordered[pos + 1]]
            inter: Fraction = nxt.onset - ev.onset
            if inter <= 0:
                continue   # simultaneous onset (a chord member): leave it
            gap_after: Fraction = nxt.onset - (ev.onset + ev.duration)
            if gap_after > inter * instrument.rest_threshold:
                continue   # a real rest follows; keep the natural re-attack
            label: str | None = labels.get(_to_ticks(ev.onset))
            is_lead: bool = mix.is_lead(ch, ev.onset)
            fill: Fraction = (
                instrument.fill_for(label) if is_lead
                else mix.duck.fill_for(label, instrument))
            out[i] = _Event(
                onset=ev.onset, duration=inter * fill, pitch=ev.pitch,
                channel=ev.channel,
                velocity=_ks_velocity(
                    ev.velocity, label, is_lead, instrument, mix.duck))
    return out


def _dynamic_cc_points(
    chan_events: list[_Event],
    curve: ControlCurve,
    resolution: int,
) -> list[tuple[int, int]]:
    """Densify `curve` to (tick, value 0..127) CC points within each note's
    sounding span at `resolution` points per whole-note, de-duplicating
    consecutive identical values so the stream stays breakpoints, not CC spam
    (perf-render spec 3.3). The point at each note's onset comes first, so
    (sorted before the note_on) the voice's level is set as the note attacks."""
    step: Fraction = Fraction(1, resolution)
    points: list[tuple[int, int]] = []
    last_value: int | None = None
    for ev in sorted(chan_events, key=lambda e: e.onset):
        end: Fraction = ev.onset + ev.duration
        first_k: int = ev.onset // step + 1   # first grid index past the onset
        last_k: int = end // step             # last grid index within the span
        grid: list[Fraction] = [ev.onset]
        grid.extend(j * step for j in range(first_k, last_k + 1))
        for whole in grid:
            raw_value: float = curve.sample(whole) * MIDI_DATA_MAX
            value: int = max(0, min(MIDI_DATA_MAX, round(raw_value)))
            if value != last_value:
                points.append((_to_ticks(whole), value))
                last_value = value
    return points


def _append_keyswitch(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    onset_tick: int,
    label: str | None,
    target: RenderTarget,
) -> None:
    """Arm the note's articulation keyswitch a tick before its onset (spec
    3.2): an out-of-range note_on/note_off pair, velocity 1, on the same
    channel. An unmapped label (e.g. a gm soundfont's empty map) is a silent
    no-op -- an unsupported feature does nothing, it does not throw."""
    if label is None:
        return
    ks_note: int | None = target.keyswitch.get(label)
    if ks_note is None:
        return
    ks_on: int = max(0, onset_tick - 1)
    raw.append((ks_on, 0, mido.Message(
        "note_on", channel=ch, note=ks_note, velocity=_KEYSWITCH_VELOCITY, time=0,
    )))
    raw.append((onset_tick, 0, mido.Message(
        "note_off", channel=ch, note=ks_note, velocity=0, time=0,
    )))


def _append_dynamic_cc(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    chan_events: list[_Event],
    curve: ControlCurve,
    target: RenderTarget,
) -> None:
    """Emit the target's dynamic CC stream from the voice's `dynamic` curve,
    plus a fixed expression trim when the target carries an expression CC
    (perf-render spec 3.1). The note_on velocity is still written by the
    caller; loudness now rides the CC."""
    assert target.dynamic_cc is not None, (
        f"render target {target.name!r}: cc-mode dynamic emission needs a "
        f"dynamic_cc (validation should have caught this)"
    )
    if target.expression_cc is not None and chan_events:
        first_tick: int = _to_ticks(
            min(chan_events, key=lambda e: e.onset).onset)
        raw.append((first_tick, 0, mido.Message(
            "control_change", channel=ch, control=target.expression_cc,
            value=_EXPRESSION_TRIM_VALUE, time=0,
        )))
    for tick, value in _dynamic_cc_points(
        chan_events=chan_events, curve=curve,
        resolution=target.cc_resolution_per_whole,
    ):
        raw.append((tick, 0, mido.Message(
            "control_change", channel=ch, control=target.dynamic_cc,
            value=value, time=0,
        )))


# MIDI CC 7 = channel volume: the mix-LEVEL ride (the duck), orthogonal to the
# dynamic CC (the player's shaping) and multiplied at the engine (render_mix spec
# section 5.2). The REAPER host realises the same ride as an exact track <VOLENV>
# (M4); CC7 is the target-agnostic MIDI realisation.
_LEVEL_CC: int = 7


def _level_cc_points(
    ride: "LevelRide", total: Fraction, resolution: int,
) -> list[tuple[int, int]]:
    """Densify a dB level ride to (tick, CC7 value 0..127) points over [0, total]
    (spec section 5.2): ``value = round(127 * 10**(level_db/20))``, clamped. Sampled
    at the CC grid UNION the ride's own breakpoints (so the ramp corners are exact,
    not missed between grid points), de-duplicating consecutive equal values so the
    stream stays breakpoints, not CC spam."""
    step: Fraction = Fraction(1, resolution)
    onsets: set[Fraction] = set()
    k: int = 0
    while k * step <= total:
        onsets.add(k * step)
        k += 1
    onsets.update(o for o, _db in ride.points if Fraction(0) <= o <= total)
    points: list[tuple[int, int]] = []
    last_value: int | None = None
    for onset in sorted(onsets):
        gain: float = 10.0 ** (ride.sample_db(onset) / 20.0)
        value: int = max(0, min(MIDI_DATA_MAX, round(MIDI_DATA_MAX * gain)))
        if value != last_value:
            points.append((_to_ticks(onset), value))
            last_value = value
    return points


def _append_level_cc(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    ride: "LevelRide",
    total: Fraction,
    resolution: int,
) -> None:
    """Emit the voice's mix-level ride as a CC7 stream (spec section 5.2). The duck
    OWNS balance here (section 4.4): CC7 is the whole loudness relief, written
    separately from the dynamic CC (which the resolver never touches)."""
    for tick, value in _level_cc_points(ride=ride, total=total, resolution=resolution):
        raw.append((tick, 0, mido.Message(
            "control_change", channel=ch, control=_LEVEL_CC, value=value, time=0,
        )))


def _build_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    tempo_bpm: int,
    programs: dict[int, int] | None = None,
    target: RenderTarget | None = None,
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
) -> "mido.MidiFile":
    """Build the MIDI file object from a raw event list -- the `.mid` render
    minus the disk write, split out (byte-neutral) so a test can capture the
    object in memory without disk I/O.

    `programs` maps a channel (= voice) to its General MIDI program, so a
    consort renders with each voice's own timbre (TV-3). A channel absent from
    the map -- and the whole map when None (the keyboard genres and the exordium
    demos) -- keeps the harpsichord, so those renders are unchanged.

    `target` + `curves` add the target-agnostic performance channel
    (perf-render spec 3). When a `cc`-mode target is supplied with a per-voice
    `dynamic` ControlCurve, the curve is densified to the target's dynamic CC;
    when a `keyswitch`-mode target is supplied with per-voice articulation
    labels, each labelled note arms its keyswitch a tick before onset. `mix` (a
    render-mix `MixPlan`) sets each keyswitch note's played LENGTH and velocity
    from its voice's instrument articulation and its lead/duck role (render_mix
    spec section 5.1); absent, the note lengths are left as composed. **Absent
    -- or a `velocity`-mode target, or no curve for the voice -- the bytes are
    identical to today**: the keyboard corpus path supplies neither, so the
    emit branches are skipped and the note ordering is unchanged (kind_order
    program=-1, cc/ks/note_off=0, note_on=1; the cc/ks kind 0 only ever appears
    when a target asks for it). Chord roll (perf-render P4) likewise only fires
    for a target whose chord_roll_ms is positive and only on block chords, so the
    corpus and every contrapuntal genre keep their onsets."""
    events = _apply_chord_roll(events=events, target=target, tempo_bpm=tempo_bpm)
    events = _apply_keyswitch_phrasing(
        events=events, target=target, curves=curves, mix=mix)
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature",
        numerator=metre[0],
        denominator=metre[1],
        time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "key_signature",
        key=home_key,
        time=0,
    ))
    mid.tracks.append(tempo_track)
    channels: list[int] = sorted({e.channel for e in events})
    # The piece end (whole notes) -- the span the mix-level ride densifies over.
    piece_end: Fraction = (
        max((e.onset + e.duration for e in events), default=Fraction(0)))
    for ch in channels:
        raw: list[tuple[int, int, mido.Message]] = []
        raw.append((0, -1, mido.Message(
            "program_change", channel=ch,
            program=(
                programs.get(ch, MIDI_PROGRAM_HARPSICHORD)
                if programs is not None else MIDI_PROGRAM_HARPSICHORD
            ),
            time=0,
        )))
        chan_events: list[_Event] = [e for e in events if e.channel == ch]
        voice_curves: VoiceCurves | None = (
            curves.get(ch) if curves is not None else None
        )
        emit_cc: bool = (
            target is not None
            and target.dynamic_mode == "cc"
            and voice_curves is not None
            and voice_curves.dynamic is not None
        )
        emit_ks: bool = (
            target is not None
            and target.artic_mode == "keyswitch"
            and voice_curves is not None
            and bool(voice_curves.articulation)
        )
        for ev in chan_events:
            abs_on: int = _to_ticks(ev.onset)
            abs_off: int = _to_ticks(ev.onset + ev.duration)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch, velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
            )))
            if emit_ks:
                assert voice_curves is not None  # narrowed by emit_ks
                _append_keyswitch(
                    raw=raw, ch=ch, onset_tick=abs_on,
                    label=voice_curves.articulation.get(abs_on),
                    target=target,
                )
        if emit_cc:
            assert voice_curves is not None and voice_curves.dynamic is not None
            _append_dynamic_cc(
                raw=raw, ch=ch, chan_events=chan_events,
                curve=voice_curves.dynamic, target=target,
            )
        # The mix-level ride (the duck) as CC7, when the resolver built one for
        # this voice (M3). Empty at M1/M2 -- no ride -> no CC7 -> byte-identical.
        if target is not None and mix is not None and ch in mix.level_rides:
            _append_level_cc(
                raw=raw, ch=ch, ride=mix.level_rides[ch],
                total=piece_end, resolution=target.cc_resolution_per_whole,
            )
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev: int = 0
        for abs_tick, _, msg in raw:
            delta: int = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)
    return mid


def _write_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int,
    programs: dict[int, int] | None = None,
    target: RenderTarget | None = None,
    curves: dict[int, VoiceCurves] | None = None,
    mix: MixPlan | None = None,
) -> None:
    """Write the `.mid` render to disk: build the MidiFile (`_build_mid`) then
    save it. The build/save split lets a test capture the MidiFile in memory
    (`BufferMidiWriter`) without disk I/O; the assembled object and the saved
    bytes are unchanged (byte-neutral)."""
    mid = _build_mid(
        events=events, metre=metre, home_key=home_key, tempo_bpm=tempo_bpm,
        programs=programs, target=target, curves=curves, mix=mix,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


class MidiWriter(typing.Protocol):
    """The `.mid` render sink (Phase 2 shell port, kind 4 / A008). Injected as a
    parameter defaulting to `REAL_MID_WRITER`; the driver wires it at the edge,
    a test passes a `BufferMidiWriter`. This port sits PAST the engraving
    byte-guard -- the engraved `.note` is the separate `NoteWriter` sink and is
    not touched here -- so humanisation's sanctioned render-time non-determinism
    (the A005 exception) lives downstream of this boundary. The signature
    mirrors `_write_mid` exactly (the optional performance-channel args are
    plain keyword defaults, no `*` separator)."""

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
    ) -> None: ...


class _RealMidiWriter:
    """The production `MidiWriter`: delegates to `_write_mid` (build + save), so
    the produced `.mid` bytes are unchanged. A stateless singleton
    (`REAL_MID_WRITER`), mirroring `NULL_TRACER` / `NOTE_WRITER`."""

    def write_mid(
        self,
        events: list[_Event],
        metre: tuple[int, int],
        home_key: str,
        path: Path,
        tempo_bpm: int,
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
    ) -> None:
        _write_mid(
            events=events, metre=metre, home_key=home_key, path=path,
            tempo_bpm=tempo_bpm, programs=programs, target=target,
            curves=curves, mix=mix,
        )


# The shared real writer the driver defaults to (stateless: safe to share).
REAL_MID_WRITER: _RealMidiWriter = _RealMidiWriter()


def _write_note(
    events: list[_Event],
    metre: tuple[int, int],
    path: Path,
) -> None:
    """Write .note CSV file from a raw event list."""
    bar: Fraction = _bar_length(metre=metre)
    beat_dur: Fraction = Fraction(1, metre[1])
    rows: list[_Event] = sorted(events, key=lambda e: (e.onset, -e.pitch))
    lines: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
    for ev in rows:
        bar_num: int = int(ev.onset / bar) + 1
        beat_in_bar: float = float((ev.onset % bar) / beat_dur) + 1.0
        lines.append(
            f"{float(ev.onset):.4f},{ev.pitch},{float(ev.duration):.4f},{ev.channel},"
            f"{bar_num},{beat_in_bar:.2f},{_midi_name(ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")


class NoteWriter(typing.Protocol):
    """The .note engraving sink (Phase 2 shell port, kind 4 / A008). Injected as
    a parameter defaulting to `NOTE_WRITER` (the real writer); `driver.compose`
    wires it at the edge, a test passes a `BufferNoteWriter`. Drawn ON the
    pure-core / shell line: serialising events to a `.note` file is a
    process-edge effect. The byte-identity guard becomes a CONTRACT test on the
    real impl -- same events + metre -> the same `.note` bytes."""

    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path,
    ) -> None: ...


class RealNoteWriter:
    """The production `NoteWriter`: delegates to the module-level `_write_note`,
    so the emitted bytes are byte-identical to today. A stateless singleton
    (`NOTE_WRITER`), mirroring the `NULL_TRACER` pattern in tracer.py."""

    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path,
    ) -> None:
        _write_note(events=events, metre=metre, path=path)


# The shared real writer the driver defaults to (stateless: safe to share).
NOTE_WRITER: RealNoteWriter = RealNoteWriter()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Generate once, write exordium demos for both genres, cell parade, and subject YAML."""
    # Lazy import: the brief resolver pulls in the composition_model registry,
    # which imports this module's section renderer -- a cycle if taken at module
    # load. main() is CLI-only, so importing here keeps the library path acyclic.
    from brief.brief_resolver import resolve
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
    args.out.mkdir(parents=True, exist_ok=True)
    SHARED_OVERRIDES: dict = {
        "affect": "Freude",
        "subject_length_bars": 2,
        "scope": "medium",
        "stretto": "expected",
        "harmonic_rhythm": "bar",
        "codetta": "optional",
        "opening_degree": 1,
        "opening_octave": 4,
        "exordium": "standard_exposition",
    }
    # ---------------------------------------------------------------
    # Generate once with fugue_2 (stricter: stretto=required,
    # answer_interval=5). This produces the fifth answer and a CS
    # validated against a fifth-answer stretto check.
    # ---------------------------------------------------------------
    fugue_brief_dict: dict = {
        "genre": "fugue_2",
        "seed": seed,
        "home_key": args.key,
        **SHARED_OVERRIDES,
    }
    fugue_brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=fugue_brief_dict,
    )
    # Lazy import (main() is a CLI/demo entry only): keep the CP-SAT subject
    # engine off the output-writers module-load path, so importing the .note/.mid
    # writers does not drag in subject_generator. Mirrors main()'s existing lazy
    # `from brief.brief_resolver import resolve`.
    from subject_generator.generate import generate
    pair: GeneratedSubjectPair = generate(brief=fugue_brief)
    # The pair now has a fifth answer. Stash it.
    fifth_answer_degrees: list[int] = list(pair.answer_degrees)
    fifth_answer_durations: list[Fraction] = list(pair.answer_durations)
    fifth_answer_type: str = pair.answer_type
    # Derive octave answer (trivial: same degrees, same durations).
    octave_pair: GeneratedSubjectPair = _make_pair_for_genre(
        base_pair=pair,
        answer_degrees=list(pair.subject_degrees),
        answer_durations=list(pair.subject_durations),
        answer_type="octave",
    )
    # ---------------------------------------------------------------
    # Write subject YAML
    # ---------------------------------------------------------------
    yaml_path: Path = args.out / f"{args.key}_{seed}.subject.yaml"
    save_subject_yaml(
        pair=pair,
        fifth_answer_degrees=fifth_answer_degrees,
        fifth_answer_durations=fifth_answer_durations,
        fifth_answer_type=fifth_answer_type,
        seed=seed,
        affect=fugue_brief.affect,
        archetype=fugue_brief.archetype,
        inversion_distances=fugue_brief.inversion_distances,
        path=yaml_path,
    )
    # ---------------------------------------------------------------
    # Write exordium demos per genre
    # ---------------------------------------------------------------
    genre_pairs: list[tuple[str, GeneratedSubjectPair, ResolvedBrief]] = []
    # Invention: octave answer
    inv_brief_dict: dict = {
        "genre": "invention",
        "seed": seed,
        "home_key": args.key,
        **SHARED_OVERRIDES,
    }
    inv_brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=inv_brief_dict,
    )
    genre_pairs.append(("invention", octave_pair, inv_brief))
    # Fugue: fifth answer (pair as generated)
    genre_pairs.append(("fugue_2", pair, fugue_brief))
    for genre, gpair, gbrief in genre_pairs:
        logger.info("=== Genre: %s ===", genre)
        events: list[_Event] = _build_exordium_events(
            pair=gpair,
            brief=gbrief,
        )
        stem: str = f"{genre}_{args.key}_{seed}"
        mid_path: Path = args.out / f"{stem}.mid"
        note_path: Path = args.out / f"{stem}.note"
        _write_mid(
            events=events,
            metre=gpair.metre,
            home_key=gpair.home_key,
            path=mid_path,
            tempo_bpm=args.tempo,
        )
        _write_note(
            events=events,
            metre=gpair.metre,
            path=note_path,
        )
        logger.info(
            "Written: %s, %s (subject=%s, answer=%s, answer_type=%s)",
            mid_path.name,
            note_path.name,
            gpair.subject_degrees,
            gpair.answer_degrees,
            gpair.answer_type,
        )
    # ---------------------------------------------------------------
    # Write cell pair parade
    # ---------------------------------------------------------------
    if pair.cell_tables is not None:
        cell_events: list[_Event] = _build_cell_parade_events(
            pair=pair,
            brief=fugue_brief,
        )
        if cell_events:
            cell_stem: str = f"{args.key}_{seed}.cells"
            _write_mid(
                events=cell_events,
                metre=pair.metre,
                home_key=pair.home_key,
                path=args.out / f"{cell_stem}.mid",
                tempo_bpm=args.tempo,
            )
            _write_note(
                events=cell_events,
                metre=pair.metre,
                path=args.out / f"{cell_stem}.note",
            )
            logger.info("Written cell parade: %s.mid/.note", cell_stem)
        else:
            logger.warning("No cell pairs to render")
    else:
        logger.warning("No cell tables on pair, skipping cell parade")
    logger.info("Done. Files in %s", args.out)


if __name__ == "__main__":
    main()
