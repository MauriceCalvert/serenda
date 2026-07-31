"""Finding #0198: the policy-level duration constants are each declared ONCE.

Two properties, both falsifiable:

* IDENTITY -- every consumer reads the single declaration, so the modules share one
  object. Re-declaring the value in a consumer makes ``is`` fail there.
* UNIQUENESS -- no other module in the package declares the name. This is a source
  scan, so it fails the moment a fourth ``_SIXTEENTH = Fraction(1, 16)`` (or a second
  ``MIN_CELL_B_*``) reappears anywhere in the package, whether or not anything imports
  it. ``_declares`` carries its own reject fixtures below: a source that declares the
  name MUST be detected, and a source that merely mentions or reads it must NOT be --
  a scanner that cannot fail proves nothing.

The values themselves are pinned too: the hoist is a de-duplication, not an ear-driven
change, so 1/16 and 1/4 must survive it unaltered.
"""

import re
from fractions import Fraction
from pathlib import Path

from figuration.fortspinnung import answer, bass, bass_engines, grain, head_space, heads
from subject_generator import subject_cell_b, subject_checker_cells, subject_scorer_cells

_DECLARING_SOURCE: str = (
    "from fractions import Fraction\n"
    "\n"
    "_SIXTEENTH: Fraction = Fraction(1, 16)\n"
)
_CONSUMING_SOURCE: str = (
    "from figuration.fortspinnung.grain import SIXTEENTH\n"
    "\n"
    "def spin(span):\n"
    "    # one SIXTEENTH before the attack\n"
    "    return span / SIXTEENTH\n"
)


def _declares(*, source: str, name: str) -> bool:
    """True when *source* binds *name* (or its private twin) at module level."""
    return re.search(rf"^_?{name}\s*[:=]", source, re.MULTILINE) is not None


def _declaring_modules(*, package_dir: Path, name: str) -> list[str]:
    """The package's module filenames that bind *name* at module level, sorted."""
    return sorted(
        path.name for path in package_dir.glob("*.py")
        if _declares(source=path.read_text(encoding="utf-8"), name=name)
    )


def check_declaration_scanner_detects_a_declaration() -> None:
    """Reject fixture: the scanner MUST flag a module-level re-declaration."""
    assert _declares(source=_DECLARING_SOURCE, name="SIXTEENTH")


def check_declaration_scanner_ignores_a_consumer() -> None:
    """Reject fixture: importing, reading or naming it in a comment is not declaring."""
    assert not _declares(source=_CONSUMING_SOURCE, name="SIXTEENTH")


def check_sixteenth_declared_once_in_fortspinnung() -> None:
    """The package's grain lives in exactly one module (#0198 part 1)."""
    package_dir: Path = Path(grain.__file__).parent
    assert _declaring_modules(package_dir=package_dir, name="SIXTEENTH") == ["grain.py"]


def check_sixteenth_is_one_shared_object() -> None:
    """Every fortspinnung consumer reads the hoisted grain, not a private copy."""
    for module in (answer, bass, bass_engines, head_space, heads):
        assert module.SIXTEENTH is grain.SIXTEENTH, (
            f"{module.__name__} does not share the hoisted grain -- it re-declares it"
        )


def check_sixteenth_value_unchanged() -> None:
    """The hoist is a de-duplication: the grain is still a 16th."""
    assert grain.SIXTEENTH == Fraction(1, 16)


def check_min_cell_b_declared_once_in_subject_generator() -> None:
    """One cell-B minimum, one name: the old MIN_CELL_B_LENGTH twin is gone."""
    package_dir: Path = Path(subject_cell_b.__file__).parent
    assert _declaring_modules(
        package_dir=package_dir, name="MIN_CELL_B_DURATION",
    ) == ["subject_cell_b.py"]
    assert _declaring_modules(package_dir=package_dir, name="MIN_CELL_B_LENGTH") == []


def check_min_cell_b_is_one_shared_object() -> None:
    """The checker and the scorer gate cell B on the same threshold object."""
    for module in (subject_checker_cells, subject_scorer_cells):
        assert module.MIN_CELL_B_DURATION is subject_cell_b.MIN_CELL_B_DURATION, (
            f"{module.__name__} does not share the hoisted cell-B minimum"
        )


def check_min_cell_b_value_unchanged() -> None:
    """The weld is a de-duplication: the minimum is still one beat in 4/4."""
    assert subject_cell_b.MIN_CELL_B_DURATION == Fraction(1, 4)
