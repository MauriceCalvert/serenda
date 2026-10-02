"""planner.spun_runner_line and planner.spun_runner_solve: LINE's step, the runner plan's one solver and layer b0
(docs/Tier3_Design/figure_memory.md S3.1-S3.2; A.0 R13-R15; stage M1c design A2 S10).

The step is the ear-approved entry programme's (2026-09-29) generalised: it prices a statement's seam at 1000 per
semitone (gaps included where LINE asks, never in the approved objective), adds the candidate's own member and shift
ties, and refuses -- by name -- a window's member or a bar's shift changed between its statements, a fifth after a
fifth across joined statements, a restatement inside a window and a hard literal loop. A FREE bar (a phrase breath's)
joins nothing across its barline: no seam, no fifth rule, no loop window there (a0's rule, the fold's build M2). The
solver ties to the earlier candidate; an every-path refusal names each rule's count. Each rule has a must-reject.

R15: b0 equalled the approved programme a0 on all 201 rows (`output/nvoice_parts/m1c/gate/b0_equals_a0.out`) and
a0 was deleted; on a real praeludium read through the plan mirror (`tools/nvoice_plan_read.plan_read`, no render),
every voice-led bar a breath touches carries b0's (member, shift) as BR's entry (the pins' source).
"""
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from nvoice_plan_read import plan_read  # noqa: E402

import planner.spun_runner_plan as runner_plan  # noqa: E402
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS  # noqa: E402
from common.domain_note import Note  # noqa: E402
from common.testing.spun_plans import genres_on  # noqa: E402
from composition_model.device_schedule_model import DeviceScheduleModel  # noqa: E402
from planner.spun_runner_entry import free_bars, texture_is_voice_led, voice_led_rows  # noqa: E402
from planner.spun_runner_line import FIFTH, WINDOW_MEMORY, approved_line, line_step  # noqa: E402
from planner.spun_runner_line_nodes import _holds_p, _live, admitted, altered_fifth  # noqa: E402
from planner.spun_runner_solve import Choice, solve  # noqa: E402

_METRE = (4, 4)
_Q = Fraction(1, 4)
_THIRD = 2
_NONE: frozenset[int] = frozenset()


def _choice(*, bar: int, w: int = 0, head: bool = True, member: int = _THIRD, shift: int = 0,
            anchors: tuple[int, ...] = (30,), pitches: tuple[int, ...] = (60, 64, 67, 72), own: int = 0,
            start: Fraction | None = None) -> Choice:
    """A candidate whose raw notes are *pitches* in quarters from its bar's start (or *start*)."""
    t0 = Fraction(bar - 1) if start is None else start
    raw = tuple((t0 + k * _Q, _Q, m, 1) for k, m in enumerate(pitches))
    return Choice(bar=bar, w=w, head=head, member=member, shift=shift, anchors=anchors, raw=raw, pitches=(), own=own,
                  notes=tuple(Note(pitch=m, onset=o, duration=d, voice=0, degree=g) for o, d, m, g in raw))


def _step(pp: Choice | None, p: Choice | None, c: Choice, gap_seams: bool = True,
          free: frozenset[int] = _NONE) -> int | str:
    return line_step(pp, p, c, gap_seams=gap_seams, metre=_METRE, memory=WINDOW_MEMORY, free=free)


def check_the_seam_is_priced_at_the_approved_weight_plus_the_candidates_own_ties() -> None:
    p = _choice(bar=1, pitches=(60, 62, 64, 65))
    c = _choice(bar=2, pitches=(67, 69, 71, 72), own=11)
    assert _step(None, None, c) == 11, "the part's first statement pays its own ties alone"
    assert _step(None, p, c) == 1000 * 2 + 11


def check_a_gap_seam_is_priced_in_line_and_not_in_the_approved_objective() -> None:
    p, c = _choice(bar=1, pitches=(60, 62, 64, 65)), _choice(bar=4, pitches=(72, 71, 69, 67))
    assert _step(None, p, c, gap_seams=True) == 1000 * 7
    assert _step(None, p, c, gap_seams=False) == 0


def check_a_free_bar_joins_nothing_across_its_barline() -> None:
    """Must-reject the joined reading at a breath's free bar: unpriced, no fifth rule, no loop window; the same
    transition into a bar the breath does not free is priced and refused as before."""
    p = _choice(bar=1, member=FIFTH, pitches=(60, 62, 64, 65))
    c = _choice(bar=2, member=FIFTH, pitches=(72, 71, 69, 67))
    assert _step(None, p, c, gap_seams=False) == "fifth"
    assert _step(None, p, c, gap_seams=False, free=frozenset({2})) == 0
    pp, q = _choice(bar=1), _choice(bar=2)
    assert _step(pp, q, _choice(bar=3)) == "loop"
    assert isinstance(_step(pp, q, _choice(bar=3), free=frozenset({3})), int)
    assert isinstance(_step(pp, q, _choice(bar=3), free=frozenset({2})), int), "the window starts at the free bar"


def check_a_fifth_after_a_fifth_across_joined_statements_is_refused() -> None:
    """Must-reject: the approved fifth rule -- across a barline and inside a bar -- but not across a gap."""
    p = _choice(bar=1, member=FIFTH)
    assert _step(None, p, _choice(bar=2, member=FIFTH, pitches=(65, 69, 72, 77))) == "fifth"
    assert _step(None, p, _choice(bar=1, w=1, member=FIFTH, pitches=(65, 69, 72, 77), start=Fraction(1, 2))) == "fifth"
    assert isinstance(_step(None, p, _choice(bar=3, member=FIFTH, pitches=(65, 69, 72, 77))), int)
    assert isinstance(_step(None, p, _choice(bar=2, member=_THIRD, pitches=(65, 69, 72, 77))), int)


def check_a_windows_member_and_a_bars_shift_are_carried_to_its_later_statements() -> None:
    """Must-reject: a later statement of a window under another first member, or another shift in the same bar."""
    head = _choice(bar=1, pitches=(60, 64))
    later = dict(bar=1, head=False, anchors=(32,), pitches=(67, 71), start=Fraction(1, 2))
    assert _step(None, head, _choice(**later, member=FIFTH)) == "shift"
    assert _step(None, head, _choice(**later, shift=1)) == "shift"
    assert _step(None, head, _choice(bar=1, w=1, shift=1, pitches=(67, 71), start=Fraction(1, 2))) == "shift"
    assert isinstance(_step(None, head, _choice(**later)), int)


def check_a_restatement_inside_a_window_is_refused() -> None:
    """Must-reject: among three consecutive statements of one window no two share an anchor."""
    s0 = _choice(bar=1, anchors=(30,), pitches=(60, 64))
    s1 = _choice(bar=1, head=False, anchors=(32,), pitches=(64, 67), start=Fraction(1, 2))
    again = dict(bar=1, head=False, pitches=(67, 71), start=Fraction(3, 4))
    assert _step(None, s0, _choice(**again, anchors=(30,))) == "restatement", "the statement before"
    assert _step(s0, s1, _choice(**again, anchors=(30,))) == "restatement", "two statements back"
    assert isinstance(_step(s0, s1, _choice(**again, anchors=(34,))), int)


def check_a_hard_literal_loop_over_three_joined_statements_is_refused() -> None:
    """Must-reject: three joined bars stating one four-note figure literally (the checker's own scanner); a different
    third bar is no loop."""
    pp, p = _choice(bar=1), _choice(bar=2)
    assert _step(pp, p, _choice(bar=3)) == "loop"
    assert isinstance(_step(pp, p, _choice(bar=3, pitches=(60, 64, 67, 71))), int)


def check_the_solver_keeps_the_earlier_candidate_on_an_exact_tie() -> None:
    first, second = _choice(bar=1, anchors=(30,)), _choice(bar=1, anchors=(32,))
    chosen = solve(nodes=[(first, second)], part=0, step=lambda pp, p, c: (0,))
    assert chosen == [first]


def check_a_layer_every_path_breaks_is_refused_with_each_rules_count() -> None:
    """Must-reject (L030): a fifth after a fifth is the only way on -- refused by name and count."""
    nodes = [(_choice(bar=1, member=FIFTH),), (_choice(bar=2, member=FIFTH, pitches=(65, 69, 72, 77)),)]
    with pytest.raises(AssertionError, match=r"runner v3 bar 2 w0: every path breaks \{'fifth': 1\}"):
        solve(nodes=nodes, part=3, step=lambda pp, p, c: _tuple(_step(pp, p, c)))


def _tuple(got: int | str) -> tuple[int] | str:
    return got if isinstance(got, str) else (got,)


# A praeludium seed whose plan breathes over voice-led rows (M1c's b0 == a0 run: every praeludium of Q1 matched).
_SEED: int = 7


def check_the_breath_pins_read_b0_on_a_real_praeludium(monkeypatch: pytest.MonkeyPatch) -> None:
    """R15 after a0's deletion: every voice-led bar a breath touches carries b0's own (member, shift) as BR's entry --
    the pins' source (b0 equalled the approved programme on all 201 rows before a0 was deleted). MUST REJECT an entry
    there that is not b0's."""
    genre = next(g for g in genres_on(DeviceScheduleModel.name) if texture_is_voice_led(texture=_texture_of(g)))
    seen: list[tuple[dict, dict, set[int]]] = []
    base = runner_plan.plan_carry

    def both(*, parts, figurations, preset, seats, metre, breaths, bar_length):
        got = base(parts=parts, figurations=figurations, preset=preset, seats=seats, metre=metre, breaths=breaths,
                   bar_length=bar_length)
        rows = voice_led_rows(parts)
        b0 = approved_line(rows=rows, row=FIGURE_ENTRY_MEMBERS, seats=seats, metre=metre,
                           free=free_bars(breaths=breaths, bar_length=bar_length))
        seen.append((dict(got.entries), b0, {bar for t in got.touched.values() for bar, _w in t}))
        return got
    monkeypatch.setattr(runner_plan, "plan_carry", both)
    read = plan_read(genre, _SEED, None)
    assert read.refusal is None, read.refusal
    assert len(seen) == 1, seen
    entries, b0, touched = seen[0]
    pinned = touched & set(b0)
    assert pinned, "the praeludium's breaths touch no voice-led row: the check would be vacuous"
    assert all((entries[bar].member, entries[bar].shift) == b0[bar] for bar in pinned), (entries, b0, pinned)


def check_b0_refuses_rows_out_of_order() -> None:
    with pytest.raises(AssertionError, match="ascending bar order"):
        approved_line(rows=[SimpleNamespace(bar=2), SimpleNamespace(bar=1)], row=FIGURE_ENTRY_MEMBERS, seats={},
                      metre=_METRE, free=_NONE)


def _texture_of(genre: str) -> str:
    from brief.brief_resolver import resolve
    from driver_scoring import AFFECTS_DIR, GENRES_DIR
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief={"genre": genre, "seed": _SEED}).texture


def _vii_window(*, raised: frozenset[int] = frozenset()) -> SimpleNamespace:
    """A runner window on vii of C (root B, pitch class 11): F over it is a diminished fifth."""
    slot = SimpleNamespace(root_pc=11, raised_natural_pcs=raised)
    return SimpleNamespace(bar=4, w=0, windows=(SimpleNamespace(slot=slot),))


def check_a_new_altered_fifth_opening_is_refused_and_the_approved_one_kept() -> None:
    """R32: a fifth member opening on a diminished fifth (F5 over B) is admitted only where b0 opens that bar on it;
    a third, or a perfect fifth, is admitted whatever b0 chose. Must reject: the new diminished-fifth opening."""
    rw, dim = _vii_window(), _choice(bar=4, member=FIFTH, pitches=(77, 74, 71))
    assert altered_fifth(rw, dim)
    assert not admitted(rw, dim, {})                              # a NEW altered-fifth opening is no candidate
    assert not admitted(rw, dim, {4: (_THIRD, 0)})                # b0 opened bar 4 on the third
    assert admitted(rw, dim, {4: (FIFTH, 0)})                     # the ear-approved opening is kept
    assert not admitted(rw, dim, {4: (FIFTH, 1)})                 # ... at its own shift only
    perfect = _choice(bar=4, member=FIFTH, pitches=(78, 74, 71))  # F#5 over B: a perfect fifth
    assert not altered_fifth(rw, perfect) and admitted(rw, perfect, {})
    assert admitted(rw, _choice(bar=4, member=_THIRD, pitches=(74, 71)), {})
    assert not altered_fifth(_vii_window(raised=frozenset({5})), dim)  # F raised to F#: perfect


def _window(*, bar: int = 3, w: int = 0, starts: tuple, bounds: tuple) -> SimpleNamespace:
    return SimpleNamespace(bar=bar, w=w, starts=starts, bar_end=Fraction(bar), windows=(SimpleNamespace(
        win_start=bounds[0], win_end=bounds[1]),), bounds=bounds)


def check_under_a_breath_only_the_statements_before_p_are_planned() -> None:
    """Design A2 S4.2 and the fold's build M3. Must-reject: a statement at or after P planned; an approach window with
    no statement before P left without its one node; a window wholly after P given one."""
    rw = _window(starts=(Fraction(2), Fraction(9, 4), Fraction(5, 2), Fraction(11, 4)),
                 bounds=(Fraction(2), Fraction(3)))
    cut = {(3, 0): Fraction(5, 2)}
    assert _live(rw, cut) == (Fraction(2), Fraction(9, 4)) and not _holds_p(rw, cut)
    assert _live(rw, {}) == rw.starts, "an untouched window plans every statement"
    on_downbeat = {(3, 0): Fraction(2)}
    assert _live(rw, on_downbeat) == () and _holds_p(rw, on_downbeat), "P on the downbeat: one node, priced"
    after = _window(w=0, starts=(Fraction(5, 2),), bounds=(Fraction(5, 2), Fraction(3)))
    assert _live(after, {(3, 0): Fraction(2)}) == () and not _holds_p(after, {(3, 0): Fraction(2)})
