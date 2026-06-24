import logging
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import (
    CellStretchMap,
    EntryValidityMap,
    SubjectPair,
)

__all__ = [
    "SubjectLibrary",
    "consonance_set",
    "inversion_check",
    "validate_pair",
]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

VALID_INVERSION_INTERVALS: frozenset[int] = frozenset({7, 9, 11})
VALID_ANSWER_TYPES: frozenset[str] = frozenset({"tonal", "real"})
DEGREE_MIN: int = 1
DEGREE_MAX: int = 7

CANONICAL_KEYS: list[str] = [
    "C", "G", "D", "A", "E", "F",
    "Am", "Em", "Bm", "Dm", "Gm",
]

# Consonance tables per inversion distance (diatonic interval mod 7).
_CONSONANCE_TABLE: dict[int, frozenset[int]] = {
    7:  frozenset({0, 2, 4, 5}),
    9:  frozenset({0, 2, 4, 5}),
    11: frozenset({0, 2, 4}),
}


# ---------------------------------------------------------------------------
# Public functions
# ---------------------------------------------------------------------------

def consonance_set(inversion_interval: int) -> frozenset[int]:
    """Return the set of valid vertical intervals (mod 7) for *inversion_interval*."""
    assert inversion_interval in _CONSONANCE_TABLE, (
        f"inversion_interval must be one of {sorted(_CONSONANCE_TABLE)}; "
        f"got {inversion_interval}"
    )
    return _CONSONANCE_TABLE[inversion_interval]


def inversion_check(vertical: int, inversion_distance: int) -> bool:
    """Return True if both *vertical* and its inversion are consonant."""
    cset: frozenset[int] = consonance_set(inversion_interval=inversion_distance)
    return (vertical % 7 in cset) and ((inversion_distance - vertical) % 7 in cset)


def validate_pair(pair: SubjectPair) -> None:
    """Validate a SubjectPair, raising ValueError on first failure."""
    # 1. inversion_interval
    if pair.inversion_interval not in VALID_INVERSION_INTERVALS:
        raise ValueError(
            f"inversion_interval must be in {sorted(VALID_INVERSION_INTERVALS)}; "
            f"got {pair.inversion_interval}"
        )

    # 2. answer_type
    if pair.answer_type not in VALID_ANSWER_TYPES:
        raise ValueError(
            f"answer_type must be one of {sorted(VALID_ANSWER_TYPES)}; "
            f"got {pair.answer_type!r}"
        )

    # 3. subject lengths match
    if len(pair.subject_degrees) != len(pair.subject_durations):
        raise ValueError(
            f"subject_degrees length ({len(pair.subject_degrees)}) != "
            f"subject_durations length ({len(pair.subject_durations)})"
        )

    # 4. cs lengths match
    if len(pair.cs_degrees) != len(pair.cs_durations):
        raise ValueError(
            f"cs_degrees length ({len(pair.cs_degrees)}) != "
            f"cs_durations length ({len(pair.cs_durations)})"
        )

    # 5. degrees in range
    for i, d in enumerate(pair.subject_degrees):
        if not (DEGREE_MIN <= d <= DEGREE_MAX):
            raise ValueError(
                f"subject_degrees[{i}] = {d} out of range [{DEGREE_MIN}, {DEGREE_MAX}]"
            )
    for i, d in enumerate(pair.cs_degrees):
        if not (DEGREE_MIN <= d <= DEGREE_MAX):
            raise ValueError(
                f"cs_degrees[{i}] = {d} out of range [{DEGREE_MIN}, {DEGREE_MAX}]"
            )

    # 6. subject durations sum to whole bars
    subj_total: Fraction = sum(pair.subject_durations, Fraction(0))
    bar_count_frac: Fraction = subj_total / pair.bar_length
    if bar_count_frac != int(bar_count_frac):
        raise ValueError(
            f"subject durations sum ({subj_total}) is not a multiple of "
            f"bar_length ({pair.bar_length})"
        )

    # 7. cs durations sum equals subject durations sum
    cs_total: Fraction = sum(pair.cs_durations, Fraction(0))
    if cs_total != subj_total:
        raise ValueError(
            f"cs durations sum ({cs_total}) != subject durations sum ({subj_total})"
        )

    # 8. skeleton consonance
    cset: frozenset[int] = consonance_set(
        inversion_interval=pair.inversion_interval,
    )
    for idx, (beat_offset, vertical) in enumerate(pair.skeleton):
        if vertical % 7 not in cset:
            raise ValueError(
                f"skeleton[{idx}] vertical {vertical} (mod 7 = {vertical % 7}) "
                f"not in consonance_set({pair.inversion_interval}) = {cset}"
            )

    # 9. skeleton inversion consonance
    for idx, (beat_offset, vertical) in enumerate(pair.skeleton):
        flipped: int = (pair.inversion_interval - vertical) % 7
        if flipped not in cset:
            raise ValueError(
                f"skeleton[{idx}] inverted vertical "
                f"({pair.inversion_interval} - {vertical}) % 7 = {flipped} "
                f"not in consonance_set({pair.inversion_interval}) = {cset}"
            )

    # 10. harmonic_annotation length
    bar_count: int = int(bar_count_frac)
    if len(pair.harmonic_annotation) != bar_count:
        raise ValueError(
            f"harmonic_annotation has {len(pair.harmonic_annotation)} entries; "
            f"expected {bar_count} (one per bar)"
        )

    # 11. tonal_answer_mutations indices in bounds
    for idx, (note_idx, delta) in enumerate(pair.tonal_answer_mutations):
        if not (0 <= note_idx < len(pair.subject_degrees)):
            raise ValueError(
                f"tonal_answer_mutations[{idx}] note_index {note_idx} "
                f"out of bounds [0, {len(pair.subject_degrees)})"
            )

    # 12. stretto_offsets quality in [0.0, 1.0]
    for idx, (offset, quality) in enumerate(pair.stretto_offsets):
        if not (0.0 <= quality <= 1.0):
            raise ValueError(
                f"stretto_offsets[{idx}] quality {quality} not in [0.0, 1.0]"
            )

    # 13. stretto_offsets beat offset > 0 and < total subject duration
    for idx, (offset, quality) in enumerate(pair.stretto_offsets):
        if offset <= Fraction(0):
            raise ValueError(
                f"stretto_offsets[{idx}] offset {offset} must be > 0"
            )
        if offset >= subj_total:
            raise ValueError(
                f"stretto_offsets[{idx}] offset {offset} must be < "
                f"total subject duration ({subj_total})"
            )

    # 14. cs2 fields all None or all non-None
    cs2_fields = [
        pair.cs2_degrees,
        pair.cs2_durations,
        pair.cs2_inversion_interval,
        pair.cs2_skeleton,
    ]
    cs2_none_count: int = sum(1 for f in cs2_fields if f is None)
    if cs2_none_count not in (0, len(cs2_fields)):
        raise ValueError(
            f"cs2 fields must be all None or all non-None; "
            f"{cs2_none_count} of {len(cs2_fields)} are None"
        )

    # 15. cs2 validation when present
    if pair.cs2_degrees is not None:
        assert pair.cs2_durations is not None
        assert pair.cs2_inversion_interval is not None
        assert pair.cs2_skeleton is not None

        if pair.cs2_inversion_interval not in VALID_INVERSION_INTERVALS:
            raise ValueError(
                f"cs2_inversion_interval must be in "
                f"{sorted(VALID_INVERSION_INTERVALS)}; "
                f"got {pair.cs2_inversion_interval}"
            )
        if len(pair.cs2_degrees) != len(pair.cs2_durations):
            raise ValueError(
                f"cs2_degrees length ({len(pair.cs2_degrees)}) != "
                f"cs2_durations length ({len(pair.cs2_durations)})"
            )
        for i, d in enumerate(pair.cs2_degrees):
            if not (DEGREE_MIN <= d <= DEGREE_MAX):
                raise ValueError(
                    f"cs2_degrees[{i}] = {d} out of range "
                    f"[{DEGREE_MIN}, {DEGREE_MAX}]"
                )
        cs2_total: Fraction = sum(pair.cs2_durations, Fraction(0))
        if cs2_total != subj_total:
            raise ValueError(
                f"cs2 durations sum ({cs2_total}) != "
                f"subject durations sum ({subj_total})"
            )
        cs2_cset: frozenset[int] = consonance_set(
            inversion_interval=pair.cs2_inversion_interval,
        )
        for idx, (beat_offset, vertical) in enumerate(pair.cs2_skeleton):
            if vertical % 7 not in cs2_cset:
                raise ValueError(
                    f"cs2_skeleton[{idx}] vertical {vertical} (mod 7 = "
                    f"{vertical % 7}) not in "
                    f"consonance_set({pair.cs2_inversion_interval}) = {cs2_cset}"
                )
            flipped_cs2: int = (pair.cs2_inversion_interval - vertical) % 7
            if flipped_cs2 not in cs2_cset:
                raise ValueError(
                    f"cs2_skeleton[{idx}] inverted vertical "
                    f"({pair.cs2_inversion_interval} - {vertical}) % 7 = "
                    f"{flipped_cs2} not in "
                    f"consonance_set({pair.cs2_inversion_interval}) = {cs2_cset}"
                )


# ---------------------------------------------------------------------------
# YAML loading helpers
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# SubjectLibrary
# ---------------------------------------------------------------------------

class SubjectLibrary:
    """Stores validated SubjectPair objects by name."""

    def __init__(self) -> None:
        self._pairs: dict[str, SubjectPair] = {}
        self._validity: dict[str, EntryValidityMap] = {}
        self._cell_stretch: dict[str, CellStretchMap] = {}

    @staticmethod
    def load(path: Path) -> "SubjectLibrary":
        """Load all *.yaml from *path*, validate, and return a populated library."""
        assert path.exists(), f"Subject directory does not exist: {path}"
        assert path.is_dir(), f"Subject path is not a directory: {path}"

        # Import checker here to avoid circular imports at module level.
        from subject_generator.subject_checker import check_pair, compute_cell_stretch_map

        lib = SubjectLibrary()
        yaml_files: list[Path] = sorted(path.glob("*.yaml"))
        for yaml_path in yaml_files:
            name: str = yaml_path.stem
            pair: SubjectPair = _load_subject_pair_from_yaml(path=yaml_path)
            validate_pair(pair=pair)
            validity: EntryValidityMap = check_pair(
                pair=pair,
                keys=CANONICAL_KEYS,
            )
            cell_map: CellStretchMap = compute_cell_stretch_map(pair=pair)
            lib._pairs[name] = pair
            lib._validity[name] = validity
            lib._cell_stretch[name] = cell_map
            _logger.info("Loaded subject %s from %s", name, yaml_path)
        return lib

    def all_names(self) -> list[str]:
        """Return sorted list of all loaded subject names."""
        return sorted(self._pairs.keys())

    def get(self, name: str) -> SubjectPair:
        """Return the named SubjectPair. Raises KeyError if not found."""
        if name not in self._pairs:
            raise KeyError(f"Subject {name!r} not found in library")
        return self._pairs[name]

    def get_validity(self, name: str) -> EntryValidityMap:
        """Return the EntryValidityMap for *name*. Raises KeyError if not found."""
        if name not in self._validity:
            raise KeyError(
                f"Validity map for {name!r} not found in library"
            )
        return self._validity[name]

    def get_cell_stretch_map(self, name: str) -> CellStretchMap:
        """Return the CellStretchMap for *name*. Raises KeyError if not found."""
        if name not in self._cell_stretch:
            raise KeyError(
                f"CellStretchMap for {name!r} not found in library"
            )
        return self._cell_stretch[name]
