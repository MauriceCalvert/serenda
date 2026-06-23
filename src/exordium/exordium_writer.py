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
from fractions import Fraction
from itertools import accumulate
from pathlib import Path

import yaml

from common.constants import _ROOT, MIDI_PROGRAM_HARPSICHORD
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
from subject_generator.subject_yaml import save_subject_yaml
from subject_generator.cells import Cell
from subject_generator.generate import generate
from subject_generator.subject_writer import (
    _Event,
    _add_voice,
    _bar_length,
    _midi_name,
    _to_ticks,
    degrees_to_midi_with_octave,
    GENRES_DIR,
    AFFECTS_DIR,
    TICKS_PER_QUARTER,
    VOICE_VELOCITIES,
)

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
# tessitura stays affordable.
CEILING_EXCESS_LINEAR: float = 50.0
CEILING_EXCESS_QUADRATIC: float = 150.0

# Cell parade settings.
CELL_PARADE_MAX_PAIRS: int = 100
CELL_PARADE_GAP: Fraction = Fraction(1)  # one whole-note gap between clips


# ---------------------------------------------------------------------------
# Octave / tessitura helpers
# ---------------------------------------------------------------------------


def _pick_voice_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    default_octave: int,
) -> int:
    """Choose an opening octave that keeps a voice within sensible register."""
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
                continue
            midi: list[int] = degrees_to_midi_with_octave(
                degrees=degrees,
                pitch_levels=pitch_levels,
                home_key=home_key,
                opening_degree=opening_degree,
                opening_octave=oct,
            )
            if min(midi) >= SUBJECT_MIDI_FLOOR and max(midi) <= SUBJECT_MIDI_CEILING:
                return oct
    for offset in range(0, 4):
        oct = default_octave + offset
        if oct > 7:
            break
        midi = degrees_to_midi_with_octave(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=opening_degree,
            opening_octave=oct,
        )
        if min(midi) >= SUBJECT_MIDI_FLOOR:
            return oct
    return default_octave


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
) -> int:
    """Find an opening octave that avoids collisions with already-rendered events.

    When *voice_below* is True the candidate voice must stay strictly below
    *other_events* (L004).  Crossings are penalised at 500 per crossing note.
    """
    my_onsets: list[Fraction] = [start + o for o in _build_onsets(durations)]
    best_oct: int = default_octave
    best_penalty: float = float("inf")
    for offset in range(0, 4):
        for direction in (0, 1, -1):
            oct: int = default_octave + direction * offset
            if oct < 1 or oct > 7:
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
            ceiling_excess: int = max(0, max(my_midi) - SUBJECT_MIDI_CEILING)
            floor_deficit: int = max(0, SUBJECT_MIDI_FLOOR - min(my_midi))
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
                + 50.0 * floor_deficit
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


def _write_mid(
    events: list[_Event],
    metre: tuple[int, int],
    home_key: str,
    path: Path,
    tempo_bpm: int,
    programs: dict[int, int] | None = None,
) -> None:
    """Write MIDI file from a raw event list.

    `programs` maps a channel (= voice) to its General MIDI program, so a
    consort renders with each voice's own timbre (TV-3). A channel absent from
    the map — and the whole map when None (the keyboard genres and the exordium
    demos) — keeps the harpsichord, so those renders are unchanged."""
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
        for ev in events:
            if ev.channel != ch:
                continue
            abs_on: int = _to_ticks(ev.onset)
            abs_off: int = _to_ticks(ev.onset + ev.duration)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch, velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
            )))
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev: int = 0
        for abs_tick, _, msg in raw:
            delta: int = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    """Generate once, write exordium demos for both genres, cell parade, and subject YAML."""
    # Lazy import: the brief resolver pulls in the composition_model registry,
    # which imports this module's section renderer — a cycle if taken at module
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
    print(f"Seed: {seed}")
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
