# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The mirror-stretto entry device (bicinium_genre.md Device C), split out of entry_planner_lines
and entry_planner_build under the M008 size law.

Cohesive device code the two entry-planner modules call into: the certified mirror-stretto delays
and their viability gate, the follower LINE (the certified melodic inversion), the render-grid delay
seed for a mirror-stretto entry, and the deploy-without-degrade proposal list (a scheduled grail
device never falls back to a plain statement, S4.1)."""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, GRAIL_DEVICE_TREATMENTS, DeviceSchedule
from theory.harmony_degrees import melodic_inversion


def certified_inversion_stretto_delays(pair: GeneratedSubjectPair) -> list[Fraction]:
    """The pair's certified viable MIRROR-stretto delays, best first (highest quality, then widest
    overlap) -- the delays at which the subject strettos against its own melodic INVERSION. A grail
    library row carries these (`inversion_stretto_offsets`); empty for a pair that certifies no
    mirror stretto. Mirror of `certified_stretto_delays` reading the inversion list, so the deployed
    delay is one the DCP sweep proved a real, invertible-consonant mirror stretto."""
    return [
        off for off, _overlap, _quality
        in sorted(pair.inversion_stretto_offsets, key=lambda t: (-t[2], -t[1]))
    ]


def mirror_stretto_viable(pair: GeneratedSubjectPair) -> bool:
    """Whether the subject admits a mirror stretto: it certifies at least one viable delay against
    its own melodic inversion (`pair.inversion_stretto_offsets`). Only a grail subject does, so the
    duetto's `grail` intricacy rung guarantees the climax has one to deploy."""
    return bool(pair.inversion_stretto_offsets)


def mirror_stretto_follower_line(pair: GeneratedSubjectPair) -> tuple[list[int], list[int]]:
    """The (degrees, pitch_levels) the mirror-stretto FOLLOWER plays: the subject's certified
    melodic inversion -- the pitch-level transform the DCP sweep certified against
    (theory.harmony_degrees.melodic_inversion), NOT the degree-only geometric mirror the plain
    `inversion` treatment uses, which diverges for any leap of a fifth or wider. Its own inverted
    pitch levels seat it (octave-free, since the certified consonance is interval-CLASS)."""
    return melodic_inversion(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        opening_degree=pair.subject_degrees[0],
    )


def mirror_stretto_delay_candidates(pair: GeneratedSubjectPair) -> list[Fraction | None]:
    """The render-grid delay seed for a mirror-stretto entry: the certified inversion-stretto
    offsets (each a proven invertible-consonant mirror stretto, bicinium_genre.md Device C). A grail
    pair always carries at least one (the `grail` intricacy rung guarantees it)."""
    mirror: list[Fraction] = certified_inversion_stretto_delays(pair)
    assert mirror, (
        "mirror_stretto treatment selected without a certified mirror-stretto offset; "
        "the grail intricacy rung should have guaranteed one"
    )
    return list(mirror)


def is_scheduled_device(schedule: DeviceSchedule | None, treatment: str) -> bool:
    """Whether *treatment* is a SCHEDULED grail device on this brief (bicinium_genre.md S4.1): the
    duetto's self- or mirror-stretto, which must deploy without degrading. False for every invention
    entry (no schedule) -- so its fallback chain stays intact (byte-identical)."""
    return (
        schedule is not None
        and schedule.any_scheduled
        and treatment in GRAIL_DEVICE_TREATMENTS
    )


def device_proposals(treatment: str, scheduled_device: bool) -> list[str]:
    """The treatments to render for this entry: ALWAYS exactly the planned treatment, for every
    entry. There is NO fallback chain -- a statement never quietly becomes an inversion, a device
    never degrades to a statement (fallback is a sin; the #0023 statement/inversion fallback is
    RETIRED, operator ruling 2026-08-24). The planner owns its choice; a treatment that will not
    realise clean surfaces its fault for E010, never a substituted treatment. `scheduled_device`
    is retained only so the caller can word its residual-fault warning."""
    _ = scheduled_device
    return [treatment]
