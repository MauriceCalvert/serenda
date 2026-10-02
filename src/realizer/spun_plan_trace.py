"""The TRACE LINES of a spun span's line plan (docs/Tier3_Design/figure_memory.md S7.5, D003): one formatter, called
by the render after it spells the span (`realizer.spun_gesture.render_spun_span`). Its lines ride `SpunEmit` along the
one route (A.0 R24) to the span loop, which writes them flat (the arch's `L2s` lines) and keeps them on its tally (the
device tree's realise leaf): `realizer.span_render_loop`.

Window by window, in (bar, window) order, the runner's window first (`<dot>` is the middle dot, U+00B7):
- a RUNNER window states its plan: `plan b{bar} w{w} {member}{shift:+d} s1 {anchor} <dot> s2 {anchor} ...`, where
  `{member}` names the window's first statement's opening member over the root and each `{anchor}` the diatonic
  position a starting statement opens on (a develop window: its first). A TAIL window starts no statement:
  `tail{shift:+d}`. A window a phrase breath touches (stage BR) records only the statements starting before its
  approach P and is marked, where it holds the approach, `breath:approach|hold|lands_at_p rhythm:slowed|own
  open:{member} carrier:runner|principal` (the approach slowed or the cell's own rhythm, the member the runner sounds
  at P, the part carrying the approach rhythm), and where it holds the landing, `breath:land comma|thinning|plain
  on:{member}`.
- a PRINCIPAL window states, where it CARRIED a phrase breath's approach rhythm, `line b{bar} w{w} v{part}
  breath:carry`; then each departure, `line {at} v{part} G {g} -> L {l} cures {member} <dot> ...`, then each member
  left uncured, `line {member} uncured: {protection}`. A greedy window states only its carry.

`{at}` is the checker's own address (`checker.piece_checker_render.at`: `bar 8 beat 3`, or `bar 8` on a downbeat), and
a `{member}` is its kind, its `{at}` and its pitches in the checker's own pitch names (`midi`: `F5/A#2 -> E5/A2`), so a
trace line and a FAULTS line name one place AND one pitch alike (S7.5). Every pitch is a SOUNDING one, because L
judges the sounding surface (A.0 R33) and the plan carries what it judged: a member's four pitches as each span's
joint spelling sounds them (a first vertical in the span before at that span's), G's note at a departure as G's span
sounds it, and L's note at its natural pitch, which a departure sounds (it is spelling-neutral; fill 2 asserts it).
"""
from collections.abc import Mapping

from checker.piece_checker_beat_octaves import METRIC_KIND
from checker.piece_checker_render import at, midi
from common.constants_texture import SEAT_CLASS_RUNNER
from common.domain_breath import BreathTouch
from common.domain_line_plan import MemberRef, PlannedWindow, RunnerPlan
from realizer.spun_breath_segments import onsets_from

# The statement separator, built from its code point (L026: code stays ASCII).
_DOT: str = " " + chr(0x00B7) + " "
# A diatonic offset over the root (RunnerPlan asserts 0..6), named as the member the figure opens on.
_MEMBER_WORDS: tuple[str, ...] = ("root", "second", "third", "fourth", "fifth", "sixth", "seventh")


def plan_lines(*, windows: Mapping[int, Mapping[tuple[int, int], PlannedWindow]],
               metre: tuple[int, int]) -> tuple[str, ...]:
    """The span's lines from its windows (part -> (bar, w) -> window): window by window, the runner's first."""
    lines: list[str] = []
    for key in sorted({key for held in windows.values() for key in held}):
        here = [(part, held[key]) for part, held in sorted(windows.items()) if key in held]
        for part, window in sorted(here, key=lambda pair: pair[1].klass != SEAT_CLASS_RUNNER):
            lines.extend(_window_lines(key=key, part=part, window=window, metre=metre))
    return tuple(lines)


def _window_lines(*, key: tuple[int, int], part: int, window: PlannedWindow, metre: tuple[int, int]) -> list[str]:
    if window.runner is not None:
        return [_plan_line(key=key, plan=window.runner) + (
            "" if window.breath is None else _breath_marks(window.breath, window))]
    line = window.line
    assert line is not None, f"v{part} window {key}: a principal window carries its line plan (PlannedWindow)"
    corun: list[str] = [] if line.statement is None else [
        f"corun b{key[0]} w{key[1]} v{part} {line.corun} seat {midi(line.statement.seat_midi)}"]
    return corun + _carry_mark(key=key, part=part, window=window) + [
        f"line {at(onset=d.onset, metre=metre)} v{part} G {midi(d.reference_midi)} -> L {midi(d.planned_midi)} "
            f"cures {_DOT.join(_member(m, metre=metre) for m in d.cures) or 'nothing'}" for d in line.departures] + [
        f"line {_member(r.member, metre=metre)} uncured: {r.blocked_by}" for r in line.residuals]


def _plan_line(*, key: tuple[int, int], plan: RunnerPlan) -> str:
    head: str = f"plan b{key[0]} w{key[1]}"
    if plan.opening is None:
        return f"{head} tail{plan.shift:+d}"
    said: str = _DOT.join(f"s{i} {anchor}" for i, anchor in enumerate(plan.statements, start=1))
    return f"{head} {_MEMBER_WORDS[plan.opening]}{plan.shift:+d} {said}"


def _breath_marks(touch: BreathTouch, window: PlannedWindow) -> str:
    """A runner window's phrase-breath marks (stage BR, the BR design's S8): where it holds the approach,
    `breath:<mode> rhythm:<slowed|own> open:<member> carrier:<runner|principal>` -- the runner's walk, its hold or the
    residual's landing at P; whether the breath's one approach rhythm is the span's cell slowed or its own; the member
    the runner sounds at P; and the part carrying the approach rhythm over P -- and where it holds the landing,
    `breath:land <tier> on:<member>`. A window starting at or after P holds the breath alone, so its plan records no
    statement: one printed there would be a stale statement of the figure the breath replaced."""
    b = touch.breath
    assert window.win_start < b.approach or window.runner.opening is None, (
        f"window [{window.win_start}, {window.win_end}): a statement recorded at or after the breath's approach "
        f"{b.approach}, where the window holds the breath alone -- fill 1 records only the statements starting before "
        f"P (BR design S4.4)")
    into = b.landing if b.arrival is None else b.arrival
    approach = (f"breath:{touch.runner_mode} rhythm:{'slowed' if touch.slowed else 'own'} "
                f"open:{_MEMBER_WORDS[touch.opening]} carrier:{touch.carrier}")
    marks = ([approach] if window.win_start < into and b.approach < window.win_end else []) + (
        [f"breath:land {b.tier} on:{_MEMBER_WORDS[touch.runner_member]}"]
        if window.win_start <= b.landing < window.win_end else [])
    return "".join(f" {mark}" for mark in marks)


def _carry_mark(*, key: tuple[int, int], part: int, window: PlannedWindow) -> list[str]:
    """`line b{bar} w{w} v{part} breath:carry` where the principal CARRIED the breath's approach rhythm in this window:
    its onsets over [P, the landing or the arrival) here are exactly that rhythm's, tiled from P -- the comma's moving
    upper part, the residual's principal, or fill 2's carry switch where a moving upper family's step into its landing
    would last a felt beat (the BR design's S5.1, S8; the reading `planner.phrase_breath_assert` checks it by)."""
    touch = window.breath
    if touch is None:
        return []
    b = touch.breath
    lo, hi = max(b.approach, window.win_start), min(b.landing if b.arrival is None else b.arrival, window.win_end)
    mine = [n[0] for n in window.notes if lo <= n[0] < hi]
    tiled = [o for o in onsets_from(start=b.approach, end=hi, rhythm=touch.approach_rhythm) if lo <= o]
    return [f"line b{key[0]} w{key[1]} v{part} breath:carry"] if mine and mine == tiled else []


def _member(member: MemberRef, *, metre: tuple[int, int]) -> str:
    a1, b1, a2, b2 = member.pitches
    return f"{METRIC_KIND} {at(onset=member.onset, metre=metre)} {midi(a1, b1)} -> {midi(a2, b2)}"
