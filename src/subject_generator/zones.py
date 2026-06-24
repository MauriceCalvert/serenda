"""Zone boundary computation and zone-level helpers."""

from fractions import Fraction

from common.domain import ResolvedBrief, SubjectZones
from subject_generator.metre import bar_length, slots_per_bar

__all__ = ["chord_at_onset", "compute_zone_boundaries"]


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


def compute_zone_boundaries(
    km_notes: int,
    fort_notes: int,
    kad_notes: int,
    codetta_notes: int | None = None,
) -> SubjectZones:
    """Compute SubjectZones from per-zone note counts."""
    kopfmotiv_end: int = km_notes
    fortspinnung_end: int = kopfmotiv_end + fort_notes
    kadenz_end: int = fortspinnung_end + kad_notes
    codetta_end: int | None = (
        kadenz_end + codetta_notes if codetta_notes is not None else None
    )
    return SubjectZones(
        kopfmotiv_end=kopfmotiv_end,
        fortspinnung_end=fortspinnung_end,
        kadenz_end=kadenz_end,
        codetta_end=codetta_end,
    )
