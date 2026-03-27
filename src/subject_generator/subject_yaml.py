"""Save and load GeneratedSubjectPair as .subject.yaml files."""

import logging
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import GeneratedSubjectPair, SubjectZones
from subject_generator.harmony import compute_pitch_levels


_logger: logging.Logger = logging.getLogger(__name__)


def _frac_list(values: list[Fraction]) -> list[str]:
    """Convert Fraction list to string list for YAML."""
    return [str(v) for v in values]


def _parse_frac_list(values: list[str]) -> list[Fraction]:
    """Parse string list back to Fraction list."""
    return [Fraction(v) for v in values]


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


def load_subject_yaml(
    path: Path,
) -> GeneratedSubjectPair:
    """Load a .subject.yaml and reconstruct a GeneratedSubjectPair.

    Returns pair with the fifth answer (fugue convention).
    Cell catalogue and cell tables are not restored -- rebuild from the pair.
    """
    with path.open("r", encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Expected mapping, got {type(data).__name__}"
    prov: dict = data["provenance"]
    subj: dict = data["subject"]
    zones_d: dict = data["zones"]
    fifth: dict = data["fifth_answer"]
    cs1: dict = data["cs1"]
    cs2_d: dict | None = data.get("cs2")
    subject_degrees: list[int] = subj["degrees"]
    subject_durations: list[Fraction] = _parse_frac_list(values=subj["durations"])
    subject_pitch_levels: list[int] = subj["pitch_levels"]
    cs1_degrees: list[int] = cs1["degrees"]
    cs1_durations: list[Fraction] = _parse_frac_list(values=cs1["durations"])
    cs1_pitch_levels: list[int] = cs1["pitch_levels"]
    fifth_degrees: list[int] = fifth["degrees"]
    fifth_durations: list[Fraction] = _parse_frac_list(values=fifth["durations"])
    fifth_type: str = fifth["answer_type"]
    zones: SubjectZones = SubjectZones(
        kopfmotiv_end=zones_d["kopfmotiv_end"],
        fortspinnung_end=zones_d["fortspinnung_end"],
        kadenz_end=zones_d["kadenz_end"],
        codetta_end=zones_d.get("codetta_end"),
    )
    stretto_raw = prov.get("stretto_offset")
    stretto_offset: Fraction | None = Fraction(stretto_raw) if stretto_raw is not None else None
    cs2_degrees: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    cs2_pitch_levels: list[int] | None = None
    cs2_transform: str | None = None
    if cs2_d is not None:
        cs2_degrees = cs2_d["degrees"]
        cs2_durations = _parse_frac_list(values=cs2_d["durations"])
        cs2_pitch_levels = cs2_d["pitch_levels"]
        cs2_transform = cs2_d.get("transform")
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=fifth_degrees,
        answer_durations=fifth_durations,
        answer_type=fifth_type,
        cs1_degrees=cs1_degrees,
        cs1_durations=cs1_durations,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        subject_pitch_levels=subject_pitch_levels,
        cs1_pitch_levels=cs1_pitch_levels,
        cs2_pitch_levels=cs2_pitch_levels,
        zones=zones,
        home_key=prov["home_key"],
        metre=tuple(prov["metre"]),
        stretto_offset=stretto_offset,
        cs1_transform=cs1["transform"],
        cs2_transform=cs2_transform,
        cell_catalogue=None,
        cell_tables=None,
    )
