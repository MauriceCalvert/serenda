"""planner.spun_runner_shape and planner.spun_runner_chorale: CHORALE (figure_memory.md S3.3, S12.3; A.0 R16, R31,
R34; M1c design A2 S9, S10).

- The SHAPE reads cell C [2,3,-5,2,3] from the root as two strands (root, third) and one ornament, the sixth, LEAPT
  (in by +3, out by -5); a stepped neighbour is not leapt.
- R34 on a real arch through the plan mirror: a bass-led bar's later statement admits today's 6/3 (the leapt sixth on
  the root, a chord tone) and still refuses the 1-5-8 (its leapt +3 doubles the root over the sounding positions).
- No restatement inside a window and no literal loop, ever (his ruling 2026-10-02 refused the forced statement).
- The widened licence (his ruling 2026-10-02): where the home puts a leapt ornament a diatonic step from its lowest
  strand, any voicing may put it the same step from its own lowest strand at either size -- cell A's semitone homes
  gain their whole-tone voicings; cell C's must-rejects stay refused (must-reject).
"""
import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from nvoice_plan_read import plan_read  # noqa: E402

import composition_model.prelude_arch as arch  # noqa: E402
from common.domain_note import Note  # noqa: E402
from common.testing.spun_plans import genres_on  # noqa: E402
from composition_model.prelude_arch import PreludeArchModel  # noqa: E402
from planner.spun_runner_chorale import chorale_nodes, chorale_step  # noqa: E402
from planner.spun_runner_line import line_step  # noqa: E402
from planner.spun_runner_plan import runner_windows  # noqa: E402
from planner.spun_runner_shape import shape  # noqa: E402
from planner.spun_runner_solve import Choice  # noqa: E402
from realizer.spun_bar import entry_opening  # noqa: E402

_CELL_C: tuple[int, ...] = (2, 3, -5, 2, 3)
# An arch seed whose bass-led bar 8 states cell C over A minor (M1c's CHORALE run, `gate/chorale_moves.py`).
_SEED, _BAR = 1003, 8
_SIX_THREE, _ONE_FIVE_EIGHT, _HOME_A_C_F = [48, 52, 57], [45, 52, 57], [45, 48, 53]
# Cell A [2,-4,4,-5,4], bass-led bar 8 of seed 1018 over A minor, shift 0: the home (E A C, leapt F a semitone over E)
# and the widened licence's two (A C E with B; C E A with D) -- `output/nvoice_parts/m1c/chorale/prediction.md`.
_WIDE_SEED, _WIDE_BAR = 1018, 8
_HOME_E_A_C, _A_C_E, _C_E_A = [57, 60, 53, 60, 52, 59], [48, 52, 47, 52, 45, 50], [52, 57, 50, 57, 48, 53]


def check_cell_c_reads_two_strands_and_a_leapt_sixth() -> None:
    sh = shape(intervals=_CELL_C, member=0)
    assert sh.strands == (0, 2)
    assert sh.leapt == (False, False, True, False, False, True)
    assert not any(shape(intervals=(1, -1, 2, 2), member=0).leapt), "a stepped neighbour is no leap"


def check_r34_admits_today_s_six_three_and_refuses_the_one_five_eight(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[list[list[int]]] = []
    base = arch.plan_spun_runners

    def wrapped(**kw):
        got = base(**kw)
        parts = runner_windows(figurations=kw["figurations"], grid=kw["harmonic_grid"], scoring=kw["scoring"],
                               metre=kw["brief"].metre)
        rws = parts[1]
        rule = entry_opening(runner_is_foundation=rws[0].frame.runner_is_foundation, opens_on_root=False, member=None)
        nodes = chorale_nodes(rws=rws, row_of=lambda rw: (rule,), seats=kw["seats"])
        later = next(node for node in nodes if node[0].bar == _BAR and not node[0].head)
        seen.append([[n[2] for n in c.raw[:3]] for c in later])
        return got
    monkeypatch.setattr(arch, "plan_spun_runners", wrapped)
    read = plan_read(genres_on(PreludeArchModel.name)[0], _SEED, None)
    assert read.refusal is None, read.refusal
    assert seen and _SIX_THREE in seen[0] and _ONE_FIVE_EIGHT not in seen[0], seen


def _choice(bar: int, pitches: tuple[int, ...]) -> Choice:
    raw = tuple((Fraction(bar - 1) + k * Fraction(1, 4), Fraction(1, 4), m, 1) for k, m in enumerate(pitches))
    return Choice(bar=bar, w=0, head=False, member=0, shift=0, anchors=(1,), raw=raw, pitches=(), own=0,
                  notes=tuple(Note(pitch=m, onset=o, duration=d, voice=0, degree=g) for o, d, m, g in raw))


def check_chorale_refuses_every_restatement_inside_a_window() -> None:
    """His ruling 2026-10-02: no forced restatement (the 846 exemption is refused); R31 and the loop rule bind."""
    pp, p, c = _choice(1, (60, 64, 67, 72)), _choice(2, (60, 64, 67, 72)), _choice(3, (60, 64, 67, 72))
    p_same = Choice(**{**p.__dict__, "bar": 3})
    assert chorale_step(pp, p, c, metre=(4, 4)) == "loop"
    assert chorale_step(None, p_same, c, metre=(4, 4)) == "restatement"
    with pytest.raises(AssertionError):
        line_step(None, p_same, c, gap_seams=True, metre=(4, 4), memory=0, free=frozenset())


def _later_raws(monkeypatch: pytest.MonkeyPatch, *, seed: int, part: int, bar: int) -> list[list[int]]:
    """The raw pitches of every candidate of *bar*'s first later statement, through the plan mirror."""
    seen: list[list[list[int]]] = []
    base = arch.plan_spun_runners

    def wrapped(**kw):
        got = base(**kw)
        rws = runner_windows(figurations=kw["figurations"], grid=kw["harmonic_grid"], scoring=kw["scoring"],
                             metre=kw["brief"].metre)[part]
        rule = entry_opening(runner_is_foundation=rws[0].frame.runner_is_foundation, opens_on_root=False, member=None)
        later = next(node for node in chorale_nodes(rws=rws, row_of=lambda rw: (rule,), seats=kw["seats"])
                     if node[0].bar == bar and not node[0].head)
        seen.append([[n[2] for n in c.raw] for c in later if c.shift == 0])
        return got
    monkeypatch.setattr(arch, "plan_spun_runners", wrapped)
    read = plan_read(genres_on(PreludeArchModel.name)[0], seed, None)
    assert read.refusal is None, read.refusal
    assert seen, f"seed {seed}: no CHORALE node at bar {bar}"
    return seen[0]


def check_the_widened_licence_gives_a_semitone_home_its_whole_tone_voicings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cell A's bass reading over A minor (seed 1018, bar 8): the home E-A-C puts its leapt F a SEMITONE over the lowest
    strand; the widened licence admits A-C-E (its leapt B a WHOLE TONE over A) and C-E-A (D over C), so the later
    statement has a voicing other than the home's. Before the widening it had the home's alone."""
    raws = _later_raws(monkeypatch, seed=_WIDE_SEED, part=1, bar=_WIDE_BAR)
    assert _HOME_E_A_C in raws and _A_C_E in raws and _C_E_A in raws, raws


def check_the_widened_licence_leaves_cell_c_s_must_rejects_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Cell C's leapt sixth is no step from the lowest strand, so the widening does not reach it: the m9, the seventh
    and the ninth stay refused: the bass-led later statement holds the home (A C, its leapt F a sixth over A) and the
    6/3 alone, and R31 then takes the 6/3 (R34, S12.3)."""
    raws = _later_raws(monkeypatch, seed=_SEED, part=1, bar=_BAR)
    assert sorted(r[:3] for r in raws) == sorted([_HOME_A_C_F, _SIX_THREE]), raws
