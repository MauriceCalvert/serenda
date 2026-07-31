"""The Fortspinnung and Kadenz note-count floors are ENFORCED, not merely declared (#0199).

`FORT_MIN_NOTES` (3) and `KAD_MIN_NOTES` (2) were defined, documented in a live spec, and read
by nothing -- so the subject solver admitted a 1-note Fortspinnung and a 1-note Kadenz, both of
which the architecture calls illegal. A constant a spec demands and no code consumes is an
unimplemented constraint, not cruft.

THE FLOOR IS PASSED EXPLICITLY, never keyed off the `zone` string, and
`check_the_floor_is_not_keyed_off_the_zone_string` is what keeps it that way. Four NON-subject
callers pass `zone="fortspinnung"` purely as an ordering mode -- `gait_renderer_rhythm` (twice),
`ground_bass_walk` and `rhythm_budget` -- so a string-keyed floor would silently forbid 1- and
2-note gait, ground-bass and countersubject rhythms: a far larger blast radius than the
constraint intends, in code that has nothing to do with subjects.

Measured before implementing (the finding's own decisive test): over all 48 shipped genre
files, the floor lifts the derived `n_min` in ZERO zones. Enforcing it is therefore a no-op on
generated output -- it makes the specs true and guards the future, and needs no audition.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from theory.rhythm_shape import _derive_zone_note_counts
from theory.sg_constants import FORT_MIN_NOTES, KAD_MIN_NOTES

_BAR = Fraction(1)                    # 4/4
_SPARSE: tuple[int, int] = (1, 2)     # a per-bar target low enough for the floor to bite


def check_the_floor_lifts_a_derived_minimum_that_falls_below_it() -> None:
    """REJECT FIXTURE. A short zone at a sparse per-bar target derives n_min = 1; the
    Fortspinnung floor must lift it to 3. Against the pre-fix code -- which had no
    `min_notes` parameter at all -- this could not even be expressed."""
    bare = _derive_zone_note_counts(Fraction(1, 4), _SPARSE, _BAR)
    assert bare[0] == 1, bare
    floored = _derive_zone_note_counts(Fraction(1, 4), _SPARSE, _BAR,
                                       min_notes=FORT_MIN_NOTES)
    assert floored[0] == FORT_MIN_NOTES, floored


def check_the_ceiling_rises_with_the_floor_so_the_range_cannot_invert() -> None:
    """`range(n_min, n_max + 1)` must never be empty: a floor above the derived ceiling
    would enumerate no rhythms at all, which is a silent dead end rather than a refusal."""
    n_min, n_max = _derive_zone_note_counts(Fraction(1, 8), _SPARSE, _BAR,
                                            min_notes=FORT_MIN_NOTES)
    assert n_min <= n_max, (n_min, n_max)


def check_the_kadenz_floor_is_its_own_and_lower() -> None:
    """The two zones have different floors, so one constant cannot stand for both."""
    assert KAD_MIN_NOTES < FORT_MIN_NOTES
    kad = _derive_zone_note_counts(Fraction(1, 4), _SPARSE, _BAR, min_notes=KAD_MIN_NOTES)
    assert kad[0] == KAD_MIN_NOTES


def check_a_generous_zone_is_unaffected_by_the_floor() -> None:
    """Where the derived minimum already clears the floor, the floor must change nothing --
    which is why enforcing it moves no shipped genre's output."""
    dense = _derive_zone_note_counts(Fraction(2), (8, 16), _BAR)
    floored = _derive_zone_note_counts(Fraction(2), (8, 16), _BAR, min_notes=FORT_MIN_NOTES)
    assert dense == floored


def check_a_floor_below_one_is_refused() -> None:
    """A zone with no notes is not a zone."""
    with pytest.raises(AssertionError, match="min_notes must be >= 1"):
        _derive_zone_note_counts(Fraction(1), _SPARSE, _BAR, min_notes=0)


def check_the_floor_defaults_to_one_for_every_other_caller() -> None:
    """The four non-subject callers must be untouched. They pass no `min_notes`, and the
    default must therefore be the old behaviour exactly."""
    assert _derive_zone_note_counts(Fraction(1, 4), _SPARSE, _BAR) == \
        _derive_zone_note_counts(Fraction(1, 4), _SPARSE, _BAR, min_notes=1)


def check_the_floor_is_not_keyed_off_the_zone_string() -> None:
    """The trap this finding's implementation had to avoid, pinned as a contract.

    `zone` is an ORDERING mode, not an architecture: four non-subject callers pass
    `zone="fortspinnung"` for its permute-freely behaviour. If anyone reintroduces the floor
    by inspecting that string, the derivation would start refusing their 1- and 2-note
    rhythms -- so the derivation must not read `zone` at all.
    """
    from inspect import signature
    params = set(signature(_derive_zone_note_counts).parameters)
    assert "zone" not in params, (
        f"_derive_zone_note_counts takes {sorted(params)}; a `zone` parameter is how the "
        f"floor leaks onto gait, ground-bass and countersubject rhythms (#0199)")
