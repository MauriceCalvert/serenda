"""Load a SubjectPair from its on-disk YAML representation.

Parses the compact YAML form written by ``subject_writer`` into a fully typed
``SubjectPair``, including the optional second countersubject (cs2) fields.
"""
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import SubjectPair


def _parse_fraction(s: str) -> Fraction:
    """Parse a string like '1/4' or '0/1' into a Fraction."""
    return Fraction(s)


def _load_subject_pair_from_yaml(path: Path) -> SubjectPair:
    """Load a SubjectPair from a YAML file."""
    with open(path, "r") as fh:
        data: dict = yaml.safe_load(fh)

    subject_degrees: list[int] = list(data["subject_degrees"])
    subject_durations: list[Fraction] = [
        _parse_fraction(s=s) for s in data["subject_durations"]
    ]
    cs_degrees: list[int] = list(data["cs_degrees"])
    cs_durations: list[Fraction] = [
        _parse_fraction(s=s) for s in data["cs_durations"]
    ]

    metre_raw: list[int] = data["metre"]
    bar_length: Fraction = Fraction(metre_raw[0], metre_raw[1])

    skeleton: list[tuple[Fraction, int]] = [
        (_parse_fraction(s=entry[0]), int(entry[1]))
        for entry in data["skeleton"]
    ]

    harmonic_annotation: list[str] = list(data["harmonic_annotation"])

    tonal_answer_mutations: list[tuple[int, int]] = [
        (int(entry[0]), int(entry[1]))
        for entry in data["tonal_answer_mutations"]
    ]

    stretto_offsets: list[tuple[Fraction, float]] = [
        (_parse_fraction(s=entry[0]), float(entry[1]))
        for entry in data.get("stretto_offsets", [])
    ]

    # cs2 fields
    cs2_degrees: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    cs2_inversion_interval: int | None = None
    cs2_skeleton: list[tuple[Fraction, int]] | None = None

    if "cs2_degrees" in data and data["cs2_degrees"] is not None:
        cs2_degrees = list(data["cs2_degrees"])
        cs2_durations = [
            _parse_fraction(s=s) for s in data["cs2_durations"]
        ]
        cs2_inversion_interval = int(data["cs2_inversion_interval"])
        cs2_skeleton = [
            (_parse_fraction(s=entry[0]), int(entry[1]))
            for entry in data["cs2_skeleton"]
        ]

    return SubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        bar_length=bar_length,
        inversion_interval=int(data["inversion_interval"]),
        skeleton=skeleton,
        harmonic_annotation=harmonic_annotation,
        tonal_answer_mutations=tonal_answer_mutations,
        answer_type=str(data["answer_type"]),
        stretto_offsets=stretto_offsets,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        cs2_inversion_interval=cs2_inversion_interval,
        cs2_skeleton=cs2_skeleton,
    )
