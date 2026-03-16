"""Layer 3: apply rhythmic archetypes to fill the beat grid with durations."""

import random
from fractions import Fraction

from src.domain import ResolvedBrief
from src.subject_generator.sg_constants import VALID_DURATIONS
from src.subject_generator.sg_metre import bar_length, nearest_valid_duration
from src.subject_generator.sg_zones import zone_durations


def apply_rhythmic_archetype(
    brief: ResolvedBrief,
    length_bars: int,
    zone_note_counts: dict[str, int],
    rng: random.Random,
) -> dict[str, list[Fraction]]:
    """Fill the beat grid with note durations for each zone per the rhythmic archetype."""
    archetype: str = brief.rhythmic_archetype
    zd: dict[str, Fraction] = zone_durations(brief=brief, length_bars=length_bars)
    bl: Fraction = bar_length(metre=brief.metre)
    result: dict[str, list[Fraction]] = {}

    for zone_name in ("kopfmotiv", "fortspinnung", "kadenz"):
        count: int = zone_note_counts.get(zone_name, 0)
        if count == 0:
            result[zone_name] = []
            continue

        dur: Fraction = zd[zone_name]
        durations: list[Fraction] = _fill_zone_rhythm(
            archetype=archetype,
            zone_name=zone_name,
            zone_duration=dur,
            note_count=count,
            bar_length=bl,
            rng=rng,
        )
        assert len(durations) == count, (
            f"Zone {zone_name}: produced {len(durations)} durations, "
            f"expected {count}"
        )
        result[zone_name] = durations

    codetta_count: int = zone_note_counts.get("codetta", 0)
    if codetta_count > 0:
        codetta_dur: Fraction = bl
        result["codetta"] = _fill_zone_rhythm(
            archetype="running",
            zone_name="codetta",
            zone_duration=codetta_dur,
            note_count=codetta_count,
            bar_length=bl,
            rng=rng,
        )

    for zone_name, durs in result.items():
        for i, d in enumerate(durs):
            assert d in VALID_DURATIONS, (
                f"Zone {zone_name}[{i}]: duration {d} not in VALID_DURATIONS. "
                f"Adjust the rhythmic archetype logic."
            )

    _assert_fortspinnung_boundary(result=result, bar_length=bl)
    return result


def _fill_zone_rhythm(
    archetype: str,
    zone_name: str,
    zone_duration: Fraction,
    note_count: int,
    bar_length: Fraction,
    rng: random.Random,
) -> list[Fraction]:
    """Produce *note_count* durations summing to *zone_duration*."""
    if note_count <= 0:
        return []

    if archetype == "running" or zone_name == "codetta":
        return _running_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    if archetype == "dotted":
        return _dotted_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    if archetype == "suspensive":
        if zone_name == "kadenz":
            return _running_rhythm(
                zone_duration=zone_duration,
                note_count=note_count,
            )
        return _suspensive_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
            bar_length=bar_length,
        )

    if archetype == "mixed":
        return _running_rhythm(
            zone_duration=zone_duration,
            note_count=note_count,
        )

    return _running_rhythm(
        zone_duration=zone_duration,
        note_count=note_count,
    )


def _running_rhythm(
    zone_duration: Fraction,
    note_count: int,
) -> list[Fraction]:
    """Equal-value rhythm: all notes same duration."""
    unit: Fraction = zone_duration / note_count
    unit = nearest_valid_duration(dur=unit)
    return [unit] * note_count


def _dotted_rhythm(
    zone_duration: Fraction,
    note_count: int,
) -> list[Fraction]:
    """Long-short pairs: dotted value + short value."""
    assert note_count % 2 == 0, (
        f"Dotted rhythm requires even note_count, got {note_count}"
    )
    pair_dur: Fraction = zone_duration / (note_count // 2)
    long_val: Fraction = nearest_valid_duration(dur=pair_dur * Fraction(3, 4))
    short_val: Fraction = nearest_valid_duration(dur=pair_dur * Fraction(1, 4))
    durations: list[Fraction] = []
    for _ in range(note_count // 2):
        durations.append(long_val)
        durations.append(short_val)
    return durations


def _suspensive_rhythm(
    zone_duration: Fraction,
    note_count: int,
    bar_length: Fraction,
) -> list[Fraction]:
    """Short-long pairs (quaver + dotted crotchet feel)."""
    assert note_count % 2 == 0, (
        f"Suspensive rhythm requires even note_count, got {note_count}"
    )
    pair_dur: Fraction = zone_duration / (note_count // 2)
    short_val: Fraction = nearest_valid_duration(dur=pair_dur * Fraction(1, 3))
    long_val: Fraction = nearest_valid_duration(dur=pair_dur * Fraction(2, 3))
    durations: list[Fraction] = []
    for _ in range(note_count // 2):
        durations.append(short_val)
        durations.append(long_val)
    return durations


def _assert_fortspinnung_boundary(
    result: dict[str, list[Fraction]],
    bar_length: Fraction,
) -> None:
    """Assert fortspinnung has at least one internal strong-beat onset (section 18)."""
    fort_durs: list[Fraction] = result.get("fortspinnung", [])
    if not fort_durs:
        return

    beat_unit: Fraction = bar_length / 4
    onset: Fraction = Fraction(0)
    strong_onsets: int = 0
    for d in fort_durs:
        beat_pos: Fraction = onset / beat_unit
        if beat_pos == int(beat_pos) and int(beat_pos) % 2 == 0:
            strong_onsets += 1
        onset += d

    total_fort: Fraction = sum(fort_durs)
    if total_fort >= bar_length and strong_onsets < 2:
        raise ValueError(
            "Fortspinnung too short for internal boundary requirement"
        )
