"""Parallel-perfect forbidden-pairs helper split out of ``solver_seam`` (M008).

WHY THIS MODULE EXISTS
----------------------
``solver_seam`` is the leaf seam shared by ``solver`` and ``cs_contributions``.
Its M008 budget (module <= 80 logical statements) is spent on the input
dataclasses, the ``ModelContribution`` protocol, the ``BuildState`` scratch and
the ``ABORT`` sentinel. The self-contained parallel-perfect helper -- the
degree-class perfect-interval set and ``_build_parallel_forbidden_pairs`` (used
by ``cs_contributions_parallel``'s idx 11 + idx 12) -- is a cohesive group with
no dependency on the seam's dataclasses, so it lives here and ``solver_seam``
re-imports ``_build_parallel_forbidden_pairs`` back into its own namespace. The
existing importer ``from subject_generator.solver_seam import
_build_parallel_forbidden_pairs`` therefore resolves unchanged.

This module imports ONLY builtins; it never imports ``solver_seam``,
``solver``, ``countersubject`` or ``cs_contributions``, so the leaf import DAG
stays acyclic.
"""


# The DEGREE-CLASS (mod 7) perfect-interval set: unison/octave (0) and fifth
# (4 diatonic steps). This is the deliberately weaker pre-realisation predicate
# (#0087): it operates on degree classes, not realised MIDI, so it cannot see
# the sustain-masked common offsets the checker's MIDI authority
# (piece_checker.is_parallel_perfect_pair) catches. The fork is intentional;
# the only requirement (#0087) is that its perfect-class literal be named, not
# re-typed inline. Module-private by reach: only _build_parallel_forbidden_pairs
# uses it.
_PERFECT_DEGREE_CLASSES: frozenset[int] = frozenset({0, 4})


def _build_parallel_forbidden_pairs(
    fv_deg_prev: int,
    fv_deg_curr: int,
) -> list[tuple[int, int]]:
    """Return (a, b) pairs that create parallel perfect intervals (unison/fifth).

    Checks whether the CS pair (a, b) would move in parallel motion with
    the fixed voice moving from *fv_deg_prev* to *fv_deg_curr* while both
    steps land on the same perfect interval (unison or fifth).
    """
    dir_fv: int = fv_deg_curr - fv_deg_prev
    if dir_fv == 0:
        return []
    forbidden: list[tuple[int, int]] = []
    for a in range(1, 8):
        for b in range(1, 8):
            int_prev: int = (fv_deg_prev - a) % 7
            int_curr: int = (fv_deg_curr - b) % 7
            if int_prev != int_curr or int_prev not in _PERFECT_DEGREE_CLASSES:
                continue
            dir_cs: int = b - a
            if dir_cs != 0 and (dir_fv > 0) == (dir_cs > 0):
                forbidden.append((a, b))
    return forbidden
