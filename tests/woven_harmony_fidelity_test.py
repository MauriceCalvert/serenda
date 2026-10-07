"""Tier A for the HARMONY family (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks H1, H3, H4, H5): each check
rejects one mutation of the faithful hand-laid piece (``tests.woven_surface_fixture``) and admits the faithful piece
or its lawful variant. Bar 2 (onset 1) is the answer: the subject in G in part 1 (G4 A4 B4 G4) over CS1 in G in part 0
(G5 F#5 G5 B5); bars 1 and 3 sound the subject in C, bar 3 over CS1 in C (C4 B3 C4 E4)."""
from dataclasses import replace
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from checker.woven_harmony_fidelity import grid_report, harmony_breaches
from common.domain_deviation import Deviation
from common.domain_realisation_entry import Recorded
from common.testing.dto_builders import a_grid, a_slot
from tests.woven_surface_fixture import faithful, fidelity_input, moved, mutated

_RANGES: dict[int, tuple[int, int]] = {0: (0, 127), 1: (0, 127)}
_ANSWER: Fraction = Fraction(1)


def _of(inp: FidelityInput, fact: str) -> list[FidelityBreach]:
    return [b for b in harmony_breaches(inp) if b.fact == fact]


def _replanned(inp: FidelityInput, record=None, **plan_changes) -> FidelityInput:
    return fidelity_input(plan=replace(inp.plan, **plan_changes), pair=inp.pair, notes=inp.notes,
                          record=inp.record if record is None else record)


def _faithful_grid(**bar2) -> tuple:
    """The faithful grid (C | G | C), bar 2's slot replaced by the slots *bar2* names (``slots=``)."""
    c1 = a_slot(start=Fraction(0), end=Fraction(1), local_key="C")
    c3 = a_slot(start=Fraction(2), end=Fraction(3), local_key="C")
    g2 = bar2.get("slots", (a_slot(start=_ANSWER, end=Fraction(2), local_key="G", root_pc=7,
                                   chord_pcs=frozenset({7, 11, 2})),))
    return (c1,) + tuple(g2) + (c3,)


def _with_head_window(inp: FidelityInput, real: bool) -> FidelityInput:
    """The answer planned tonally (its head in C for a minim), the record saying it was stated real or not."""
    entries = [replace(e, key_windows=((Fraction(0), "C"), (Fraction(1, 2), "G"))) if e.bar == 2 else e
               for e in inp.plan.entries]
    rows = tuple(replace(r, deviations=(Recorded(Deviation.TONAL_HEAD_REAL, "stated real"),))
                 if r.bar == 2 and real else r for r in inp.record.entries)
    return _replanned(inp, record=replace(inp.record, entries=rows), entries=entries)


def check_faithful_admitted() -> None:
    assert harmony_breaches(faithful()) == []


def check_h1_rejects_a_block_minted_in_the_home_key_under_the_dominants_slot() -> None:
    inp = faithful()
    notes = [replace(n, local_key="C", degree=(n.degree + 3) % 7 + 1) if n.voice == 1 and _ANSWER <= n.onset < 2
             else n for n in inp.notes]
    found = _of(mutated(inp, notes=notes), "H1")
    assert [(b.bar, b.status) for b in found] == [(2, BreachStatus.UNRECORDED)] and "planned key G" in found[0].detail


def check_h1_rejects_g_labels_over_an_f_natural() -> None:
    inp = faithful()
    found = _of(mutated(inp, notes=moved(inp.notes, 0, Fraction(5, 4), pitch=77)), "H1")
    assert [(b.bar, b.status, b.member) for b in found] == [(2, BreachStatus.UNRECORDED, None)], found


def check_h1_admits_a_tonal_head_recorded_real() -> None:
    assert _of(_with_head_window(faithful(), real=True), "H1") == []


def check_h1_rejects_a_tonal_head_stated_real_unrecorded() -> None:
    assert [b.bar for b in _of(_with_head_window(faithful(), real=False), "H1")] == [2]


def check_h4_rejects_an_entry_slot_whose_root_never_sounds() -> None:
    inp = faithful()
    slots = _faithful_grid()[:2] + (a_slot(start=Fraction(2), end=Fraction(3), local_key="C", numeral="vi",
                                           root_pc=9, chord_pcs=frozenset({9, 0, 4})),)
    found = _of(_replanned(inp, harmonic_grid=a_grid(slots=slots)), "H4")
    assert [(b.bar, b.status) for b in found] == [(3, BreachStatus.UNRECORDED)], found


def _unstated_head(inp: FidelityInput) -> FidelityInput:
    """Bar 2's first half planned as G's vi (E G B), whose root E the answer's head never sounds."""
    head = (a_slot(start=_ANSWER, end=Fraction(3, 2), local_key="G", numeral="vi", root_pc=4,
                   chord_pcs=frozenset({4, 7, 11})),
            a_slot(start=Fraction(3, 2), end=Fraction(2), local_key="G", root_pc=7, chord_pcs=frozenset({7, 11, 2})))
    return _replanned(inp, harmonic_grid=a_grid(slots=_faithful_grid(slots=head)))


def check_h4_rejects_an_unstated_slot_in_a_plain_entry() -> None:
    assert [b.bar for b in _of(_unstated_head(faithful()), "H4")] == [2]


def check_h4_exempts_the_tonal_answer_head_window_by_name() -> None:
    assert _of(_unstated_head(_with_head_window(faithful(), real=True)), "H4") == []


def _minor_area(inp: FidelityInput) -> FidelityInput:
    """The faithful notes under a three-bar A minor area whose middle slot is its dominant (G# raised)."""
    slots = (a_slot(start=Fraction(0), end=Fraction(1), local_key="Am", root_pc=9, chord_pcs=frozenset({9, 0, 4})),
             a_slot(start=Fraction(1), end=Fraction(2), local_key="Am", function="D", numeral="V", root_pc=4,
                    chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7})),
             a_slot(start=Fraction(2), end=Fraction(3), local_key="Am", root_pc=9, chord_pcs=frozenset({9, 0, 4})))
    return _replanned(inp, harmonic_grid=a_grid(slots=slots))


def check_h5_reports_an_area_sounding_g_and_never_g_sharp() -> None:
    found = _of(_minor_area(faithful()), "H5")
    assert [(b.bar, b.status) for b in found] == [(1, BreachStatus.REPORT)]


def check_h5_admits_an_area_whose_dominant_sounds_its_leading_tone() -> None:
    inp = _minor_area(faithful())
    assert _of(mutated(inp, notes=moved(inp.notes, 1, Fraction(5, 4), pitch=68)), "H5") == []


def check_h3_reports_an_unwarranted_chromatic() -> None:
    inp = faithful()
    found = grid_report(mutated(inp, notes=moved(inp.notes, 1, Fraction(11, 4), pitch=63)), (4, 4), _RANGES)
    chromatic = [b for b in found if "unwarranted_chromatic" in b.detail]
    assert chromatic and all(b.fact == "H3" and b.status == BreachStatus.REPORT and b.detail.startswith("(R15)") for b in found), found


def check_h3_admits_a_faithful_surface() -> None:
    assert grid_report(faithful(), (4, 4), _RANGES) == []
