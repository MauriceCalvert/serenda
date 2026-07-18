"""Hand-authored SubjectPair YAML round-trip tool -- RETAINED, retired from the
composition path (finding 0171, Part 2).

The live composition path is 100% GeneratedSubjectPair: entry_planner.py plans over
the generator's product and states plainly that "the hand-authored SubjectPair
library is retired". This module -- together with its siblings
subject_library_yaml / subject_library_validation / subject_library_cs2 /
subject_library_consonance and the subject_writer_cli / subject_stats CLIs -- is
kept ONLY as an intentional load/validate/round-trip tool for authored subject
YAML. It is NOT dead code and NOT on the compose path. It is documented rather than
deleted because removing the subsystem (~15 files + tests) is an operator-scope
decision; see workflow/findings/0171 for the reasoning.
"""
import logging
from pathlib import Path

from common.domain import (
    CellStretchMap,
    EntryValidityMap,
    SubjectPair,
)

from subject_generator.subject_library_consonance import (
    CANONICAL_KEYS,
    consonance_set,
    inversion_check,
)
from subject_generator.subject_library_validation import validate_pair
from subject_generator.subject_library_yaml import _load_subject_pair_from_yaml

__all__ = [
    "SubjectLibrary",
    "consonance_set",
    "inversion_check",
    "validate_pair",
]


_logger: logging.Logger = logging.getLogger(__name__)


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
