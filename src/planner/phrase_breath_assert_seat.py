"""The phrase breath's SEAT-RECOMPUTING asserts (stage BR, the BR design's S7.2; critique 2 build m4): the gesture's
must-rejects that need the plan's own geometry, which `planner.phrase_breath_assert.assert_breathed` hands them --
the runner windows' frames recomputed from the figurations, the scoring and the metre
(`planner.spun_runner_plan.runner_windows`), the opening rule (`realizer.spun_bar.entry_opening`) and the shadow's seat
(`realizer.spun_window.window_support_seat`) -- never from `BreathTouch`'s record of them.

The breath is read as `planner.phrase_breath_parts.BreathParts` (its two parts, sounding and natural).

- `assert_seated`: the runner's landing is its window's PLANNED-SEAT anchor (`phrase_breath_seat.anchor` at the
  window's planned shift, the root or the third: the member is chosen among the seat's anchors, an octave never --
  L025), and so is a lower runner's held dominant root; outside a comma the runner's approach opens on its window's
  opening rule; a parallel shadow lands on its OWN seat (the window's planned support seat, the root or the third, in
  the seat's own octave -- never another octave, L025), never its locked sixth.
- `assert_comma`: the comma's anatomy (his exemplar's 2 -> 7 -> 1 over a held dominant root): the lower part holds the
  dominant root over P into the landing (the thinning comma's arrival); the upper part moves over P, never on the held
  root (so its last vertical against the hold is no octave or unison), its last note the leading tone, reached by a
  step or from the tonic's upper step a third above (`LEADING_TONE_APPROACH`, counted in W's diatonic positions), and
  rises a semitone to the tonic (at a thinning comma, the resolution at the arrival); after a thinning comma's arrival
  it never sounds the held tonic root. A D013 parallel into the comma's landing needs a perfect last vertical against
  the hold, which the leading tone over the dominant root never is, so these rules refuse it.
- `_runner_line` (BR.1b): at every tier an UPPER runner's line from P to its landing never leaps an octave or more
  where its cell never does -- the register change the plan makes between V's and W's seats falls at a chord change,
  never inside the approach (BR.1's comma dropped a tenth one quaver before the leading tone, Bach 0/2796; the plain
  tier joins two seats the same way, `phrase_breath_clausula.put_last`). A cell that writes octaves itself
  (`prelude_drawn_24`'s arpeggio (7, 1, -7)) is its own idiom and is not read.

Every refusal is L030: it names the fill that wrote the gesture and the rule it broke.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.constants_breath import (
    BREATH_MEMBER_ROOT,
    BREATH_MEMBER_THIRD,
    BREATH_TIER_PLAIN,
    LEADING_TONE_APPROACH,
)
from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL
from common.constants_piece import PIECE_OCTAVE_SEMITONES, PIECE_STEP_MAX_SEMITONES
from common.domain import HarmonicGrid, Scoring
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS
from common.domain_line_plan import LinePlanDoor
from planner.phrase_breath_parts import BreathParts, pc, previous, sounding
from planner.phrase_breath_seat import anchor, same_position
from planner.spun_runner_geometry import RunnerWindow, rotation
from realizer.spun_bar import entry_opening
from realizer.spun_window import span_frame, window_support_seat
from register.chord_window import bar_windows
from theory.metre import bar_length

# The members a breath lands a part on: the root and the third (BR S4.2).
_LANDING_MEMBERS: tuple[int, int] = (BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD)


def assert_seated(*, parts: BreathParts, rws: Mapping[int, Sequence[RunnerWindow]], door: LinePlanDoor,
                  grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int]) -> None:
    """The runner's landing and hold at their planned seats, its approach's opening, the shadow's own seat."""
    b = parts.breath
    (land_rw, land_shift), (into_rw, into_shift) = (_window(parts, rws, door, at) for at in (b.landing, b.approach))
    natural = parts.natural[parts.runner]
    landing, hold = sounding(natural, b.landing), sounding(natural, b.approach)
    seated = {land_rw.frame.pos_midi(p) for p in (anchor(land_rw, land_shift, m) for m in _LANDING_MEMBERS)
              if p is not None}
    assert landing is not None and landing[2] in seated, (
        f"bar {b.bar}: the runner v{parts.runner} lands on {landing} at {b.landing}, not on its window's planned-seat "
        f"anchor (root or third: {sorted(seated)}): fill 1 seats the landing at the window's planned seat and shift, "
        f"an octave never chosen by proximity (BR S4.2, L025)")
    dominant = anchor(into_rw, into_shift, BREATH_MEMBER_ROOT)
    assert b.tier == BREATH_TIER_PLAIN or parts.runner_above or (
        hold is not None and dominant is not None and hold[2] == into_rw.frame.pos_midi(dominant)), (
        f"bar {b.bar}: the lower runner v{parts.runner} holds {hold} over P {b.approach}, not the dominant root at its "
        f"window's planned seat: fill 1 holds `rotation(rw_V, shift, root)[0]` (BR S4.2, L025)")
    if b.tier == BREATH_TIER_PLAIN:
        _opening(parts=parts, rw=into_rw, shift=into_shift, door=door)
    if parts.spec.figure_family == FIGURE_FAMILY_PARALLEL:
        _shadow(parts=parts, grid=grid, scoring=scoring, metre=metre)
    assert_comma(parts=parts, rw=land_rw)
    _runner_line(parts)


def _runner_line(parts: BreathParts) -> None:
    """An upper runner's notes attacked from P to its landing never leap an octave or more where its cell never does
    (module docstring)."""
    b, cell = parts.breath, parts.spec.spun_cell
    if not parts.runner_above or cell is None or max(map(abs, cell.intervals)) >= DIATONIC_DEGREE_COUNT:
        return
    line = [n for n in parts.heard[parts.runner] if b.approach <= n[0] <= b.landing]
    assert all(abs(y[2] - x[2]) < PIECE_OCTAVE_SEMITONES for x, y in zip(line, line[1:])), (
        f"bar {b.bar}: the {b.tier} breath's upper runner v{parts.runner} leaps an octave or more inside its approach "
        f"{line}, which its cell {cell.intervals} never writes: the register change between V's and W's planned seats "
        f"falls at a chord change, never inside the approach -- the plan admits an upper runner's comma only where "
        f"V's third anchor IS W's leading tone (`planner.phrase_breath_one_seat`; BR.1b, Bach 0/2796)")


def _window(parts: BreathParts, rws: Mapping[int, Sequence[RunnerWindow]], door: LinePlanDoor,
            at: Fraction) -> tuple[RunnerWindow, int]:
    """The runner's window sounding at *at* and its bar's planned shift (the door's `RunnerPlan`)."""
    held = [rw for rw in rws.get(parts.runner, ()) if rw.bounds[0] <= at < rw.bounds[1]]
    plan = None if len(held) != 1 else door[parts.runner][(held[0].bar, held[0].w)].runner
    assert plan is not None, (
        f"bar {parts.breath.bar}: {len(held)} runner windows of v{parts.runner} sound at {at}: a breath lands and "
        f"approaches in its own runner's planned windows (BR S3.3) -- the placement or fill 1 is wrong")
    return held[0], plan.shift


def _opening(*, parts: BreathParts, rw: RunnerWindow, shift: int, door: LinePlanDoor) -> None:
    """Outside a comma the runner's approach opens on its window's opening rule (`entry_opening`, the bar's voice-led
    entry member where fill 1 recorded one, else every member the entry plan may choose for a voice-led row), unless
    its first note is the clausula or the encircling note (a walk of one or two notes)."""
    b, f = parts.breath, rw.frame
    walk = [n for n in parts.natural[parts.runner] if b.approach <= n[0] < b.landing]
    landing = sounding(parts.natural[parts.runner], b.landing)
    if len(walk) < 2 or walk[0][0] != b.approach or landing is None or (
            len(walk) == 2 and abs(walk[0][2] - landing[2]) <= PIECE_STEP_MAX_SEMITONES):
        return
    recorded = {w.runner.opening for (bar, _w), w in door[parts.runner].items()
                if bar == rw.bar and w.runner is not None and w.runner.opening is not None}
    members = (None, *FIGURE_ENTRY_MEMBERS) if rw.whole and f.texture.runner_above else (None,)
    rules = {entry_opening(runner_is_foundation=f.runner_is_foundation, opens_on_root=f.opens_on_root, member=m)
             for m in members}
    want = {f.pos_midi(rotation(rw, shift, m)[0]) for m in (rules & recorded if recorded else rules)}
    assert walk[0][2] in want, (
        f"bar {b.bar}: the runner v{parts.runner}'s approach opens on {walk[0][2]} at P {b.approach}, off its window's "
        f"opening rule {sorted(want)}: outside a comma fill 1 opens the approach on the window's own rule "
        f"(`entry_opening`, read, never restated; BR S4.2)")


def _shadow(*, parts: BreathParts, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int]) -> None:
    """A parallel shadow lands on the root or third of its window's planned support seat, never its locked sixth."""
    b = parts.breath
    windows = bar_windows(bar=b.bar, bar_length=bar_length(metre=metre), grid=grid)
    w = next(i for i, win in enumerate(windows) if win.win_start <= b.landing < win.win_end)
    frame = span_frame(spec=parts.spec, scoring=scoring, metre=metre, opens_on_root=True)
    base = window_support_seat(frame=frame, bar=b.bar, slot=windows[w].slot, w=w)
    own = {frame.pos_midi(base + m) for m in _LANDING_MEMBERS}
    landing = sounding(parts.natural[parts.principal], b.landing)
    assert landing is not None and landing[2] in own, (
        f"bar {b.bar}: the parallel shadow v{parts.principal} lands on {landing}, not the root or third of its own "
        f"seat {sorted(own)}: at a landing the shadow takes the role's member at its window's planned support seat, "
        f"in the seat's own octave -- never the locked sixth, never another octave (BR S5.4, L025; "
        f"`realizer.spun_parallel_breath.shadow_seat`)")


def assert_comma(*, parts: BreathParts, rw: RunnerWindow) -> None:
    """A full or thinning comma's anatomy (module docstring); *rw* is the runner's landing window, W."""
    b, into = parts.breath, parts.into
    if b.tier == BREATH_TIER_PLAIN:
        return
    lower, upper = parts.heard[parts.lower], parts.heard[parts.upper]
    hold, moving = sounding(lower, b.approach), [n for n in upper if b.approach <= n[0] < into]
    assert hold is not None and pc(hold[2]) == b.dominant_root_pc and hold[0] + hold[1] == into, (
        f"bar {b.bar}: the comma's lower part v{parts.lower} sounds {hold} at P {b.approach}: it HOLDS the dominant "
        f"root from P into {into} (BR S4.2, S5.1) -- the fill writing the lower part must hold it")
    assert moving and pc(moving[-1][2]) == pc(b.root_pc - 1) and all(
        pc(n[2]) != b.dominant_root_pc for n in moving), (
        f"bar {b.bar}: the comma's upper part v{parts.upper} over P sounds {moving}: it moves, never on the held "
        f"dominant root (no octave or unison against the hold), its last note the leading tone (BR S4.2, S5.1)")
    arrived = sounding(upper, into)
    natural = parts.natural[parts.upper]
    before, tone = previous(natural, moving[-1][0]), sounding(natural, moving[-1][0])
    reach = [None if n is None else same_position(rw, n[2]) for n in (before, tone)]
    assert before is None or None not in reach and reach[0] - reach[1] in LEADING_TONE_APPROACH, (
        f"bar {b.bar}: the comma's leading tone {tone} is reached from {before}: by a step or from the tonic's upper "
        f"step a third above, 2 -> 7 -> 1, counted in W's positions (`LEADING_TONE_APPROACH`, BR S4.2)")
    assert arrived is not None and arrived[2] - moving[-1][2] == 1, (
        f"bar {b.bar}: the comma's leading tone {moving[-1]} goes to {arrived}: it rises a semitone to the tonic "
        f"(BR S4.2)")
    assert all(pc(n[2]) != b.root_pc for n in upper if into < n[0] < b.landing), (
        f"bar {b.bar}: the thinning comma's upper part v{parts.upper} sounds the held tonic root after the arrival: "
        f"its continuation avoids it (BR S4.2, S5.1)")
