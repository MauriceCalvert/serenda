"""Zone boundary computation and zone-level helpers."""

from fractions import Fraction

from src.domain import ResolvedBrief, SubjectZones
from src.subject_generator.sg_constants import DENSITY_BASE_DURATION
from src.subject_generator.sg_metre import bar_length, slots_per_bar


def zone_durations(
    brief: ResolvedBrief,
    length_bars: int,
) -> dict[str, Fraction]:
    """Compute total duration (whole-note units) per zone."""
    bl: Fraction = bar_length(metre=brief.metre)
    total: Fraction = bl * length_bars
    kopfmotiv_dur: Fraction = brief.kopfmotiv_length
    kadenz_dur: Fraction = bl
    fortspinnung_dur: Fraction = total - kopfmotiv_dur - kadenz_dur
    if fortspinnung_dur < Fraction(0):
        fortspinnung_dur = Fraction(0)
    return {
        "kopfmotiv": kopfmotiv_dur,
        "fortspinnung": fortspinnung_dur,
        "kadenz": kadenz_dur,
    }


def chord_at_onset(
    onset: Fraction,
    harmonic_slots: list[str],
    brief: ResolvedBrief,
) -> str:
    """Return the chord active at *onset* from the harmonic slot grid."""
    bl: Fraction = bar_length(metre=brief.metre)
    spb: int = slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    slot_dur: Fraction = bl / spb
    idx: int = min(int(onset / slot_dur), len(harmonic_slots) - 1)
    return harmonic_slots[idx]


def zone_note_counts(
    brief: ResolvedBrief,
    length_bars: int,
) -> dict[str, int]:
    """Compute notes per zone from rhythm_density and zone durations."""
    base_dur: Fraction = DENSITY_BASE_DURATION[brief.rhythm_density]
    zd: dict[str, Fraction] = zone_durations(
        brief=brief,
        length_bars=length_bars,
    )
    result: dict[str, int] = {}
    for zone, dur in zd.items():
        if dur <= Fraction(0):
            result[zone] = 0
        else:
            result[zone] = max(1, int(dur / base_dur))
    return result


def compute_zone_boundaries(
    brief: ResolvedBrief,
    length_bars: int,
) -> SubjectZones:
    """Compute SubjectZones from brief.kopfmotiv_length and length_bars."""
    bl: Fraction = bar_length(metre=brief.metre)
    spb: int = slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )
    total_slots: int = length_bars * spb

    kopfmotiv_bars: Fraction = brief.kopfmotiv_length / bl
    raw_kopfmotiv_slots: Fraction = kopfmotiv_bars * spb
    kopfmotiv_end: int = max(1, int(raw_kopfmotiv_slots))
    if raw_kopfmotiv_slots > kopfmotiv_end:
        kopfmotiv_end += 1

    kadenz_slots: int = spb
    kadenz_start: int = total_slots - kadenz_slots

    fortspinnung_end: int = max(kopfmotiv_end, kadenz_start)

    return SubjectZones(
        kopfmotiv_end=kopfmotiv_end,
        fortspinnung_end=fortspinnung_end,
        kadenz_end=total_slots,
        codetta_end=None,
    )
