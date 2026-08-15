"""Modal mixture is its own WARRANT, not an exemption (planner_authority.md S10.3).

`unwarranted_chromatic` knew exactly one warrant -- a raised diatonic the slot requires --
because raises were the only chromatic channel that existed. With the lowered channel live,
every declared lowering was reported as a fault, and the fault text called it a RAISE:

    unwarranted_chromatic at 65/2: raised pitch 70 (pc 10) lacks dominant-function
    warrant in slot I T of C

Pitch 70 is Bb -- a LOWERED B. It was labelled a raised A because `_pitch_is_licit` asks only
`(pc - 1) % 12`, the same always-true inference `raised_from_chord` made (S10.3b). Lowered-6 and
lowered-7 are 61% of Bach's major-mode chromatic content and 75.9% of it is mixture, so a checker
that cannot license them is blind exactly where the corpus is busiest.

**The repair ADDS a warrant; it does not remove a rule.** An undeclared chromatic note is still a
fault -- `check_an_UNDECLARED_chromatic_is_still_a_fault` is the fixture that pins that, and it is
what stops this becoming a check that cannot fail.

The rejecting fixtures -- each FAILS on the unrepaired checker:
  * `check_a_declared_LOWERING_is_warranted`      -- reports the mixture note as a fault
  * `check_a_lowering_clashes_with_its_OWN_natural` -- looks for the wrong natural, so misses it
  * `check_a_lowering_does_NOT_clash_with_the_natural_BELOW_it` -- fires on the wrong pair
"""
from fractions import Fraction

from checker.piece_checker import _check_chromatic_warrant, _check_cross_relations
from common.domain import HarmonicGrid, Note
from common.testing.dto_builders import a_slot
from theory.grid_harmony import natural_scale_pcs

# Longer than FIGURAL_CHROMATIC_MAX_DURATION (a quarter), so the figural escape cannot
# license anything here and the HARMONIC warrant is what is under test.
_SUSTAINED: Fraction = Fraction(1, 2)
_B_NATURAL_PC: int = 11
_B4: int = 71
_B_FLAT4: int = 70
_A4: int = 69
_C_SHARP4: int = 61
_G_SHARP4: int = 68
_G_NATURAL_PC: int = 7
# The cross-relation report names the slot's bar; these fixtures sit in bar 1 of 4/4.
_METRE: tuple[int, int] = (4, 4)

# C7 in C major -- the tonic seventh the ceiling's modal-mixture channel produces, with the
# lowering the slot must declare for it.
_C7 = frozenset({0, 4, 7, 10})


def _grid(*, lowered: frozenset[int] = frozenset(),
          raised: frozenset[int] = frozenset()) -> HarmonicGrid:
    return HarmonicGrid(slots=(a_slot(
        start=Fraction(0), end=Fraction(2), chord_pcs=_C7,
        lowered_natural_pcs=lowered, raised_natural_pcs=raised),))


def _n(pitch: int, voice: int = 0, onset: Fraction = Fraction(0)) -> Note:
    return Note(pitch=pitch, onset=onset, duration=_SUSTAINED, voice=voice, degree=1)


def _kinds(faults) -> list[str]:
    return [f.kind for f in faults]


def check_a_declared_LOWERING_is_warranted() -> None:
    """THE REJECT FIXTURE. The slot declares B lowered, so Bb IS the harmony -- mixture is the
    warrant. The unrepaired checker reports it as a raised pitch lacking dominant function."""
    faults = _check_chromatic_warrant(
        by_voice={0: [_n(_B_FLAT4)]},
        harmonic_grid=_grid(lowered=frozenset({_B_NATURAL_PC})))
    assert "unwarranted_chromatic" not in _kinds(faults), (
        f"a lowering the slot declares is warranted by modal mixture; got "
        f"{[f.detail for f in faults]}")


def check_an_UNDECLARED_chromatic_is_still_a_fault() -> None:
    """The rule must keep working. C# is declared by nothing in this slot, so it is exactly the
    unwarranted chromaticism the check exists to catch. Without this the repair would be a
    checker that cannot fail -- the failure mode this campaign has now met four times."""
    faults = _check_chromatic_warrant(
        by_voice={0: [_n(_C_SHARP4)]},
        harmonic_grid=_grid(lowered=frozenset({_B_NATURAL_PC})))
    assert "unwarranted_chromatic" in _kinds(faults), (
        "an undeclared chromatic must still be reported -- the lowering warrant licenses only "
        "what the slot actually declares")


def check_a_declared_RAISE_is_still_warranted() -> None:
    """The existing warrant is untouched by the new one."""
    faults = _check_chromatic_warrant(
        by_voice={0: [_n(_G_SHARP4)]},
        harmonic_grid=_grid(raised=frozenset({_G_NATURAL_PC})))
    assert "unwarranted_chromatic" not in _kinds(faults), (
        f"a raise the slot declares stays licit; got {[f.detail for f in faults]}")


def check_a_lowering_clashes_with_its_OWN_natural() -> None:
    """REJECT FIXTURE. Bb against B natural in another voice IS the false relation R014 class 4
    describes. The unrepaired checker searches for pc 9 (A) -- the natural of a RAISE -- so it
    looks straight past the clash it was built to find."""
    faults = _check_cross_relations(
        by_voice={0: [_n(_B_FLAT4, voice=0)], 1: [_n(_B4, voice=1)]},
        harmonic_grid=_grid(lowered=frozenset({_B_NATURAL_PC})), metre=_METRE)
    assert "cross_relation" in _kinds(faults), (
        "a lowered pitch sounding against its own natural form in another voice is a false "
        "relation, whichever direction the alteration went")


def check_a_lowering_does_NOT_clash_with_the_natural_BELOW_it() -> None:
    """REJECT FIXTURE, the other half. Bb against A is a plain major second, not a false
    relation -- but the unrepaired checker computes the natural as `(pc - 1) % 12` = A and
    reports one. A wrong fault is worse than a missing one: it sends the next reader to fix
    music that was correct."""
    faults = _check_cross_relations(
        by_voice={0: [_n(_B_FLAT4, voice=0)], 1: [_n(_A4, voice=1)]},
        harmonic_grid=_grid(lowered=frozenset({_B_NATURAL_PC})), metre=_METRE)
    assert "cross_relation" not in _kinds(faults), (
        f"Bb against A is a major second, not a false relation; got "
        f"{[f.detail for f in faults]}")


def check_NO_chromatic_pc_is_unreachable_from_a_natural() -> None:
    """The branch that CANNOT fail, pinned rather than left looking like a guard.

    `_check_chromatic_warrant` carried a second detail message for a pitch *"neither diatonic
    nor a raised diatonic"*, and `_check_cross_relations` skipped that same case. **The set is
    empty.** The diatonic step pattern is 2,2,1,2,2,2,1, so every chromatic pc sits a semitone
    above a diatonic one, in every key and every mode -- the identical proof S10.3b records for
    `raised_from_chord`'s rejection set. No fixture can reject it, so this check pins the
    emptiness instead; if it ever fails, a scale stopped being diatonic and the deleted branch
    must come back."""
    keys = ("C", "G", "D", "A", "E", "B", "F", "Am", "Em", "Bm", "Dm", "Gm", "Cm", "Fm")
    for key in keys:
        scale = set(natural_scale_pcs(key=key))
        for pc in range(12):
            if pc in scale:
                continue
            lower_neighbour = (pc - 1) % 12
            assert lower_neighbour in scale, (
                f"{key}: chromatic pc {pc} is not a semitone above any diatonic pc -- the "
                f"'neither diatonic nor raised diatonic' branch would be reachable after all")
