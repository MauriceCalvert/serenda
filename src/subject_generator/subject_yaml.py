"""Save and load GeneratedSubjectPair as .subject.yaml files."""

import logging
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import GeneratedSubjectPair
from subject_generator.harmony import compute_pitch_levels

__all__ = ["save_subject_yaml"]


_logger: logging.Logger = logging.getLogger(__name__)


def _frac_list(values: list[Fraction]) -> list[str]:
    """Convert Fraction list to string list for YAML."""
    return [str(v) for v in values]


def save_subject_yaml(
    pair: GeneratedSubjectPair,
    fifth_answer_degrees: list[int],
    fifth_answer_durations: list[Fraction],
    fifth_answer_type: str,
    seed: int,
    affect: str,
    archetype: str,
    inversion_distances: list[int],
    path: Path,
) -> None:
    """Write a GeneratedSubjectPair with both answers to a .subject.yaml file."""
    assert len(pair.subject_degrees) == len(pair.subject_durations)
    assert len(pair.cs1_degrees) == len(pair.cs1_durations)
    assert len(fifth_answer_degrees) == len(fifth_answer_durations)
    data: dict = {
        "provenance": {
            "seed": seed,
            "home_key": pair.home_key,
            "mode": "minor" if pair.home_key.endswith("m") else "major",
            "affect": affect,
            "archetype": archetype,
            "metre": list(pair.metre),
            "inversion_distances": inversion_distances,
            "stretto_offset": str(pair.stretto_offset) if pair.stretto_offset is not None else None,
        },
        "subject": {
            "degrees": list(pair.subject_degrees),
            "durations": _frac_list(values=pair.subject_durations),
            "pitch_levels": list(pair.subject_pitch_levels),
        },
        "zones": {
            "kopfmotiv_end": pair.zones.kopfmotiv_end,
            "fortspinnung_end": pair.zones.fortspinnung_end,
            "kadenz_end": pair.zones.kadenz_end,
            "codetta_end": pair.zones.codetta_end,
        },
        "octave_answer": {
            "degrees": list(pair.subject_degrees),
            "durations": _frac_list(values=pair.subject_durations),
            "answer_type": "octave",
        },
        "fifth_answer": {
            "degrees": list(fifth_answer_degrees),
            "durations": _frac_list(values=fifth_answer_durations),
            "answer_type": fifth_answer_type,
        },
        "cs1": {
            "degrees": list(pair.cs1_degrees),
            "durations": _frac_list(values=pair.cs1_durations),
            "pitch_levels": list(pair.cs1_pitch_levels),
            "transform": pair.cs1_transform,
        },
    }
    if pair.cs2_degrees is not None:
        assert pair.cs2_durations is not None
        assert pair.cs2_pitch_levels is not None
        data["cs2"] = {
            "degrees": list(pair.cs2_degrees),
            "durations": _frac_list(values=pair.cs2_durations),
            "pitch_levels": list(pair.cs2_pitch_levels),
            "transform": pair.cs2_transform,
        }
    else:
        data["cs2"] = None
    if pair.cell_tables is not None:
        data["cells"] = [
            {
                "degrees": list(cell.degrees),
                "durations": _frac_list(values=list(cell.durations)),
            }
            for cell in pair.cell_tables.cells
        ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        yaml.dump(
            data=data,
            stream=fh,
            default_flow_style=None,
            sort_keys=False,
            allow_unicode=False,
        )
    _logger.info("Saved subject YAML: %s", path)
