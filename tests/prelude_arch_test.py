"""The prelude-arch phase bank -- the invariants the restored Form is FOR (S5.6b).

The Form was restored because the device walk cannot reach two things: descending fifths
across the whole body, and an arpeggio fabric. Both are checked here against the built spans
rather than against composed notes, because both are PLAN facts -- the phase bank decides
them, and a fixture that read notes would be measuring the realizer instead.

Every check ships with the falsification that makes it non-vacuous: the fifths check names
the step that is NOT a descending fifth, the arpeggio check names the families the VM does
NOT claim as `F.arpeggio`, and the budget check exercises the assert with a body too short.

E008: nothing here compares against past engine output, and there is no golden file.
"""
from __future__ import annotations

import pytest

from common.constants_phase_bank_arch import (
    ARCH_MIN_BODY_BARS,
    DOMINANT_PEDAL_BARS,
    HEAD_BARS,
    MIN_SPIN_BARS,
    STATIONS_GATHER,
    STATIONS_PEDAL,
    STATIONS_SPIN,
    TONIC_PEDAL_BARS,
)
from common.domain import FigurationSpec
from common.formation_load import load_formation
from common.testing.spun_plans import genres_on, plan_prefix
from composition_model import MODELS
from composition_model.prelude_arch import PreludeArchModel, _phase_spans, _phase_turns
from planner.owner_clock import OwnerParts
from common.constants_breath import BREATH_KIND_HEAD, BREATH_KIND_SEAM, BREATH_KIND_SPIN_END, BREATH_KIND_TURN
from planner.phrase_breath_trace import breath_line, plan_line

# The arch's phrase-end kinds (the BR design's S3.1): its head end, the circle's seams, the spin's end, and a
# hand-trade only where it coincides with one of them.
_ARCH_KINDS: frozenset[str] = frozenset({BREATH_KIND_HEAD, BREATH_KIND_SEAM, BREATH_KIND_SPIN_END, BREATH_KIND_TURN})
from realizer.realize_plan import STATE_SUBJECT, vm_figure_bars
from tracer import NullTracer

_KEY = "C"
# The arch at home only: these checks are the phase bank's own invariants, which a journey that never leaves home
# keeps (the travelling spin is phase_bank_journey_test's).
_HOME_ONLY: list[tuple[int, str]] = [(1, _KEY)]
# The arch preset's owner parts on keyboard_2 (K2): the rotation from the first part, both pedals on it. A
# span names its owner as that part (K3): _S the first part (the soprano), _B the foundation (the bass).
_FORMATION = load_formation("keyboard_2")
_S: int = _FORMATION.first_in_order()
_B: int = _FORMATION.foundation()
_PARTS = OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)
# A body long enough that the spin runs more than one circuit of STATIONS_SPIN, so the
# tiling's wrap is exercised rather than only its first pass.
_BODY = 32
_PEDAL_FIGURE = "F.arpeggio"
# Degrees are 1-based scale steps, so a descending fifth is four steps down, mod 7.
_SCALE_DEGREES = 7
_FIFTH_STEPS_DOWN = 4


def _phases(body_end: int = _BODY) -> list[tuple[str, FigurationSpec]]:
    return _phase_spans(home_key=_KEY, body_end=body_end, turns=_phase_turns(body_end=body_end, parts=_PARTS),
                        key_journey=_HOME_ONLY)


def _is_descending_fifth(frm: int, to: int) -> bool:
    return (frm - _FIFTH_STEPS_DOWN - 1) % _SCALE_DEGREES + 1 == to


class CheckTheModelIsReachable:
    def check_prelude_arch_is_in_the_registry(self) -> None:
        """The Form is selected by registry dispatch, never an if-chain, so a restored model
        that is not in MODELS is unreachable however complete it is."""
        assert "prelude_arch" in MODELS
        assert MODELS["prelude_arch"].name == "prelude_arch"


class CheckThePhaseBank:
    def check_the_phases_appear_in_order_and_cover_the_body(self) -> None:
        """HEAD -> SPIN (several, carrier-swapped) -> GATHER -> PEDAL, contiguous, ending exactly
        where the terminal cadence begins. The phase bank IS the grammar (form_dossier S3/S4)."""
        phases = _phases()
        names = [name for name, _ in phases]
        assert names[0] == "HEAD" and names[-2:] == ["GATHER", "PEDAL"], names
        assert set(names[1:-2]) == {"SPIN"} and len(names) >= 4, names
        bar = 1
        for _name, fg in phases:
            assert fg.start_bar == bar, f"phase gap or overlap at bar {bar}"
            bar += fg.bars
        assert bar == _BODY + 1

    def check_the_SPIN_spans_CARRIER_SWAP_and_alternate(self) -> None:
        """S3.2: the spin trades the figure hand-to-hand every few bars (operator 2026-08-19), so
        the lead_part ALTERNATES soprano/bass from the first span -- the swaps are what stop the
        spin being one long soprano run. It always trades hands at least once (>= 2 spans)."""
        spins = [fg for name, fg in _phases() if name == "SPIN"]
        assert len(spins) >= 2, "the spin must trade hands at least once"
        assert [fg.lead_part for fg in spins] == [_S if i % 2 == 0 else _B for i in range(len(spins))]
        assert {fg.figure_family for fg in spins} == {"spun_dialogue"}

    def check_the_phase_owners_are_the_parts_the_preset_names(self) -> None:
        """K2 (nvoice_parts.md S4.1): the HEAD and the SPIN follow the preset's ROTATION and the pedals its
        `pedal` part -- read from the parts handed in, never a soprano literal. Led by the foundation, the HEAD
        and the first SPIN turn are bass-led and the SPIN alternates bass / soprano, while the pedals keep part 0
        (soprano). Falsifiable against a planner that still wrote the soprano for the HEAD or the first turn."""
        led_low = OwnerParts(rotation=(1, 0), pedal=0, develop=0, spin=0, migration=1)
        phases = _phase_spans(home_key=_KEY, body_end=_BODY, turns=_phase_turns(body_end=_BODY, parts=led_low),
                              key_journey=_HOME_ONLY)
        spins = [fg for name, fg in phases if name == "SPIN"]
        assert phases[0][1].lead_part == _B, phases[0]
        assert [fg.lead_part for fg in spins] == [_B if i % 2 == 0 else _S for i in range(len(spins))]
        assert [fg.lead_part for name, fg in phases if name in ("GATHER", "PEDAL")] == [_S, _S]

    def check_a_long_spin_swaps_more_than_once_and_early(self) -> None:
        """FALSIFIABLE, the operator's ruling (2026-08-19): the lone midpoint swap fell ~13 bars
        in; the figure now trades hands 'a bit more often, earlier'. A long body therefore carries
        MORE than the old two SPIN spans, and the first swap falls before the spin's midpoint."""
        spins = [fg for name, fg in _phases(_BODY) if name == "SPIN"]
        assert len(spins) >= 3, f"a {_BODY}-bar body should swap more than once, got {len(spins)}"
        spin_start, spin_end = spins[0].start_bar, spins[-1].start_bar + spins[-1].bars
        first_swap = spins[0].start_bar + spins[0].bars
        assert first_swap < spin_start + (spin_end - spin_start) // 2, (
            "the first carrier swap must fall before the spin's midpoint")

    def check_the_budget_assert_REJECTS_a_body_with_no_room_to_spin(self) -> None:
        """FALSIFIABLE: one bar below the derived floor leaves the spin short, and the model
        must refuse rather than emit a degenerate arch. Proves the budget guard is not
        vacuously true."""
        assert ARCH_MIN_BODY_BARS == (
            HEAD_BARS + MIN_SPIN_BARS + DOMINANT_PEDAL_BARS + TONIC_PEDAL_BARS)
        _phases(ARCH_MIN_BODY_BARS)                       # exactly at the floor: legal
        with pytest.raises(AssertionError, match="for the spin"):
            _phases(ARCH_MIN_BODY_BARS - 1)


class CheckTheSpinWalksDescendingFifths:
    def check_every_step_inside_a_SPIN_span_is_a_descending_fifth(self) -> None:
        """The reason the Form was restored. Within a span the roots march the circle; the
        one seam that is not a fifth is the circle's own wrap, where the tonic is withheld."""
        wrap = (STATIONS_SPIN[-1], STATIONS_SPIN[0])
        for _name, fg in [p for p in _phases() if p[0] == "SPIN"]:
            for frm, to in zip(fg.progression, fg.progression[1:]):
                assert _is_descending_fifth(frm, to) or (frm, to) == wrap, (
                    f"{frm} -> {to} inside a SPIN span is neither a descending fifth nor "
                    f"the circle's wrap")

    def check_the_spin_WITHHOLDS_the_tonic_and_the_dominant(self) -> None:
        """The arch has to have somewhere to arrive: the spin states neither I nor V, so the
        GATHER's dominant and the PEDAL's tonic are the piece's first hearing of both."""
        for _name, fg in [p for p in _phases() if p[0] == "SPIN"]:
            assert 1 not in fg.progression, "the spin must withhold the tonic"
            assert 5 not in fg.progression, "the spin must withhold the dominant"

    def check_the_harmony_runs_STRAIGHT_THROUGH_the_carrier_swaps(self) -> None:
        """One circle sliced across ALL the spans, not one circle restarted per span -- else each
        hand-trade would also be a harmonic reset and the body would say the same thing again."""
        spins = [fg for name, fg in _phases() if name == "SPIN"]
        joined = tuple(d for fg in spins for d in fg.progression)
        assert joined == tuple(
            STATIONS_SPIN[i % len(STATIONS_SPIN)] for i in range(len(joined)))

    def check_the_fifths_do_NOT_leak_outside_SPIN(self) -> None:
        """The campaign killed an UNDECLARED circle that took a fifth on every barline. The
        descending-fifths circle is a DECLARED device confined to ONE phase: the HEAD is a
        prolongation, and the pedals hold a single degree in the BASS while the upper voice
        arpeggiates their own declared cadential idiom -- not the fifths circle."""
        head = next(fg for name, fg in _phases() if name == "HEAD")
        assert 1 in head.progression, "the HEAD prolongs the tonic, it does not spin fifths"
        idiom = {"GATHER": STATIONS_GATHER, "PEDAL": STATIONS_PEDAL}
        for name, pattern in idiom.items():
            fg = next(f for n, f in _phases() if n == name)
            assert fg.pedal_degree is not None, f"{name} holds a single pedal degree in the bass"
            # the upper harmony is the pedal-point idiom tiled -- an alternation of at most two
            # neighbouring degrees, never the 5-degree descending-fifths circle
            assert fg.progression == tuple(
                pattern[i % len(pattern)] for i in range(fg.bars)), (
                f"{name} must arpeggiate its declared idiom {pattern}, tiled")
            assert set(fg.progression) <= set(pattern), name
            assert set(fg.progression) != set(STATIONS_SPIN), (
                f"{name} must NOT spin the descending-fifths circle")


class CheckThePedalPhasesArpeggiate:
    def check_the_VM_claims_both_pedal_phases_as_F_arpeggio(self) -> None:
        """The second reason the Form was restored. `vm_figure_bars` gives every bar of a
        `pedal`-family span `F.arpeggio` -- so the arch's arrival and resolution are an
        arpeggio FABRIC, which the device walk cannot reach (only `D.pedal` draws the figure
        at all, and its mined span is a fraction of the body)."""
        for name in ("GATHER", "PEDAL"):
            fg = next(f for n, f in _phases() if n == name)
            assert fg.figure_family == "pedal"
            assert vm_figure_bars(spec=fg) == (_PEDAL_FIGURE,) * fg.bars

    def check_the_pedals_hold_the_DOMINANT_then_the_TONIC(self) -> None:
        """S4: 846's V-pedal -> I-pedal close. The asymmetry is the operator's ear (3 then 2)
        and lives in the normative budgets, not here."""
        gather = next(f for n, f in _phases() if n == "GATHER")
        pedal = next(f for n, f in _phases() if n == "PEDAL")
        assert (gather.pedal_degree, gather.bars) == (5, DOMINANT_PEDAL_BARS)
        assert (pedal.pedal_degree, pedal.bars) == (1, TONIC_PEDAL_BARS)

    def check_the_held_pedal_is_a_chord_tone_of_every_chord(self) -> None:
        """The invariant that keeps the changing harmony CONSONANT over the held bass, and the
        harmony checker clean: every chord the upper voice arpeggiates must contain the held pedal
        degree. A dominant pedal's V and I(6/4) both contain the 5th; a tonic pedal's I and IV(6/4)
        both contain the tonic. FALSIFIABLE: a V over the tonic pedal (no tonic in G-B-D) would fail."""
        def triad(root: int) -> set[int]:
            return {(root - 1 + k) % 7 + 1 for k in (0, 2, 4)}    # 1-based diatonic triad degrees
        for name in ("GATHER", "PEDAL"):
            fg = next(f for n, f in _phases() if n == name)
            for degree in fg.progression:
                assert fg.pedal_degree in triad(degree), (
                    f"{name}: pedal degree {fg.pedal_degree} is not a chord tone of the triad on "
                    f"degree {degree} ({sorted(triad(degree))}) -- the held bass would be a dissonance")

    def check_the_pedal_harmony_MOVES(self) -> None:
        """The point of the change (operator ear 2026-08-19): the upper harmony changes bar to bar,
        so a multi-bar pedal does not read as one static block. FALSIFIABLE against the retired
        `(degree,)*bars` constant pedal progression."""
        for name in ("GATHER", "PEDAL"):
            fg = next(f for n, f in _phases() if n == name)
            if fg.bars >= 2:
                assert len(set(fg.progression)) >= 2, (
                    f"{name} must change chord across its {fg.bars} bars, not hold one")

    def check_the_spun_phases_are_NOT_claimed_as_arpeggio(self) -> None:
        """FALSIFIABLE: the arpeggio claim would be vacuous if the VM gave every span
        `F.arpeggio`. The spun phases delegate whole to the spun engine instead."""
        for _name, fg in [p for p in _phases() if p[0] in ("HEAD", "SPIN")]:
            assert vm_figure_bars(spec=fg) == (STATE_SUBJECT,) * fg.bars

    def check_every_phase_is_VM_ELIGIBLE(self) -> None:
        """A span the VM does not claim cannot render at all -- the budget figure engine is
        excised (T10), so a `None` here is a refusal, not a fall-through to a legacy route."""
        for _name, fg in _phases():
            assert vm_figure_bars(spec=fg) is not None


# ---- the phrase breaths (stage BR): the arch has no plan tree, so its L2br lines are flat ---------------

_BREATH_SEED: int = 1000       # a seed whose arch plans breathe at their seams (BR.0's prediction: three)


class _Lines(NullTracer):
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def check_a_real_arch_plan_traces_its_breath_plan_and_breaths_as_flat_lines() -> None:
    """His answer 6 (2026-10-07: the arch breathes; BR.1b's one arc reversed): compose-free real plans (`plan_prefix`)
    of every live arch genre at one seed: ONE flat `L2br Breath plan` line, the plan's own, then one `L2br Breath` line
    per planned breath, in order; every phrase end is an arch one (head, seam, spin end, a coinciding hand-trade),
    never a device-walk kind. Some plan breathes, so the breath-line check is not vacuous (must reject one arc)."""
    breathed = 0
    for genre in genres_on(PreludeArchModel.name):
        tracer = _Lines()
        plan = plan_prefix(genre=genre, seed=_BREATH_SEED, tracer=tracer).plan
        assert plan.breath_plan is not None, genre
        lines = [line for line in tracer.lines if line.startswith("L2br ")]
        assert lines == [plan_line(plan.breath_plan)] + [breath_line(b, plan.breath_plan)
                                                         for b in plan.breath_plan.breaths], genre
        kinds = {k for end in plan.breath_plan.ends for k in end.kinds}
        assert kinds <= _ARCH_KINDS and BREATH_KIND_SEAM in kinds, (genre, kinds)
        breathed += len(plan.breath_plan.breaths)
    assert breathed >= 1, "no arch plan breathes at the seed: the breath-line check is vacuous"
