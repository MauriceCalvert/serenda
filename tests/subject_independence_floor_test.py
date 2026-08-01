"""The spec's independence rejection is READ, not merely declared (#0199).

`subject_scorer.md` says a candidate is rejected when its `cell_independence` is at or below
`MIN_INDEPENDENCE_THRESHOLD`. The constant was defined and consumed by nothing -- one of three
in that finding -- so the spec and the code disagreed in silence, which is the state the
finding forbids ("do not do neither").

WHERE it is enforced is the whole classification, and the finding got it wrong. It reasoned
that enforcing the threshold "would refuse 2 of 60 subjects, and the generator would draw
different ones. That is a generation change and needs the ear." That assumes the scorer gates
generation. It does not: **nothing under `src/` imports `subject_scorer`**, and its only
callers are two `tools/` scripts that generate subjects and then MEASURE them. So the
rejection is a diagnostic verdict and cannot move a composed note --
`check_the_scorer_is_not_in_the_composition_path` pins exactly that, because it is the claim
the classification rests on.

Pure: scores in, a verdict out.
"""
from __future__ import annotations

import ast
from pathlib import Path

from common.domain import SubjectScore
from subject_generator.subject_scorer import MIN_INDEPENDENCE_THRESHOLD, is_rejected

_SRC: Path = Path(__file__).resolve().parent.parent / "src"


def _scored(independence: float) -> SubjectScore:
    """A score differing from its neighbours ONLY in the component under test."""
    return SubjectScore(
        inversion_consonance=1.0, tonal_answer_compat=1.0,
        cell_independence=independence, melodic_quality=1.0,
        cell_sequenceability=1.0, overall=1.0, genre_type="fugue")


def check_a_subject_with_no_usable_secondary_cell_is_rejected() -> None:
    """THE REJECT FIXTURE. `score_cell_independence` returns exactly 0.0 on four early paths
    -- no secondary cell, a cell B under MIN_CELL_B_DURATION, an incomparable interval
    profile, and the guard below them -- and the 2026-08-01 sweep found two subjects of sixty
    scoring it (ricercar seed 4, fantaisie_canon seed 12). Those are what the spec refuses."""
    assert is_rejected(result=_scored(0.0))


def check_the_threshold_is_inclusive_as_the_spec_states() -> None:
    """The spec's wording is `<=`, not `<`. A candidate exactly ON the floor is rejected, and
    getting that boundary wrong would silently admit the marginal case the floor is for."""
    assert is_rejected(result=_scored(MIN_INDEPENDENCE_THRESHOLD))
    assert not is_rejected(result=_scored(MIN_INDEPENDENCE_THRESHOLD + 0.01))


def check_an_independent_subject_is_accepted() -> None:
    """The complement, without which the check above would pass on a function that always
    says yes. 53 of the 60 sweep subjects scored 1.0 and 5 scored 0.7."""
    for independence in (0.7, 1.0):
        assert not is_rejected(result=_scored(independence))


def check_the_scorer_is_not_in_the_composition_path() -> None:
    """The claim this finding's classification rests on, asserted rather than believed.

    If any module under `src/` ever imports `subject_scorer`, the rejection stops being a
    diagnostic and starts choosing which subjects exist -- which IS a generation change and
    needs the operator's ear. This check is what would catch that happening by accident.
    """
    importers: list[str] = []
    for path in sorted(_SRC.rglob("*.py")):
        if path.name == "subject_scorer.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            if any(n == "subject_generator.subject_scorer" for n in names):
                importers.append(str(path))
    assert not importers, (
        f"subject_scorer is now imported by {importers}, so its independence rejection can "
        f"decide which subjects are generated. That is a generation change and needs an "
        f"audition -- see #0199, which classified the rejection as inert on exactly this "
        f"ground.")
