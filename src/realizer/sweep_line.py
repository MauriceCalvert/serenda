"""The SWEEP's line: every note's diatonic position (docs/Tier3_Design/toccata.md S6c.3, S6d.3, S6d.6), the pitch
half of `realizer.realize_sweep` (split out at the M008 gate).

- **Contour.** Four waypoints in time and pitch: the start, the apex, the nadir and the end (the landing note),
  placed by the drawn witness's shares (`SweepDraw`: `apex_at`, `nadir_at`, `start_height`, `end_height`) over its
  compass. The end is fixed by the landing; the compass is kept inside the hands' TESSITURA (the left hand's
  `tessitura_low` to the right hand's `tessitura_high`, harpsichord.yaml: lines visit the keys beyond, they do not
  live there) by moving the nadir and apex only (`_contour`), and a move is traced. The line stays inside the
  contour's own band, nadir to apex with a whole tone of slack (`_BAND_SLACK`), so it spans the drawn compass and
  no more.
- **A sequence along the contour** (S6d.6). The line is cut into RUNS -- a scale sweep's take the witness's
  `scale_runs` lengths in turn, a broken-chord sweep's are one beat -- and each run travels from one ANCHOR to the
  next: the contour's pitch where the run starts and where it ends, on the run's ladder (the slot's scale,
  `line_steps.scale_positions`, or the held chord's tones). It walks there by `step_paths.step_path`, its spare
  notes a turn at its start, the turn-and-run of 911 b2-3. Successive anchors move STRICTLY the way the contour
  goes, at least one step a run, and never back to the anchor two runs before, so a restated shape is always a
  transposition -- Bach's sequence -- and never a loop; no run restates an earlier run note for note. The line
  STARTS ON THE TONIC (5/5 of the witnesses) and its last run walks into the landing note.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_sweep import SWEEP_FAMILY_SCALE, SweepPlan
from realizer.line_steps import chord_positions, pos_sounding, scale_positions, sounding
from realizer.sweep_contour import anchor, contour, keyboard, planned_band
from realizer.step_paths import step_paths
from register.skeleton import PosMidi, key_pos_midi
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer


_PITCH_CLASSES: int = 12


_RESTATE_SHIFTS: int = 3        # how far a run moves its anchor on to avoid restating an earlier run


def run_lengths(*, plan: SweepPlan, notes: int, per_beat: int) -> list[int]:
    """The runs' lengths over *notes*: the witness's scale runs in turn for a scale sweep, else one beat each. A
    partial run, where the units do not fill the line, comes FIRST: the line's last run walks into the landing, and
    a stub there would have to leap to it."""
    scale: bool = plan.draw.family == SWEEP_FAMILY_SCALE and bool(plan.draw.scale_runs)
    unit: tuple[int, ...] = plan.draw.scale_runs if scale else (per_beat,)
    out: list[int] = []
    while sum(out) < notes:
        out.append(min(unit[len(out) % len(unit)], notes - sum(out)))
    return out[-1:] + out[:-1] if out[-1] < unit[(len(out) - 1) % len(unit)] else out  # lawcheck: L028 a list index


def _ladder(*, plan: SweepPlan, pm: PosMidi, slot: HarmonicSlot, low: int, high: int) -> list[int]:
    """The positions a run steps through over *slot*: every one (scale) or the chord's tones (broken chord)."""
    if plan.draw.family == SWEEP_FAMILY_SCALE:
        return scale_positions(pm=pm, slot=slot, lo=low, hi=high)
    return chord_positions(pm=pm, slot=slot, lo=low, hi=high)


def _nearest(ladder: list[int], *, pm: PosMidi, slot: HarmonicSlot, midi: float) -> int:
    """The ladder index whose pitch is nearest *midi*, the lower on a tie."""
    return min(range(len(ladder)), key=lambda i: (abs(sounding(pos=ladder[i], pm=pm, slot=slot) - midi), i))


def _walk(*, ladder: list[int], start: int, target: int, n: int, witness: str) -> list[int]:
    """*n* ladder indices from *start* to *target* inclusive, the first `step_paths` shape that stays on the ladder
    (it walks INDICES: a turn past either end of the ladder is no note)."""
    on = [p for p in step_paths(start=start, target=target, n=n) if all(0 <= i < len(ladder) for i in p)]
    assert on, (f"sweep {witness}: no path of {n} notes from ladder index {start} to {target} stays inside the "
                f"line's band of {len(ladder)} tones")
    return list(on[0])


def _target(*, ladder: list[int], pm: PosMidi, slot: HarmonicSlot, here: int, goal: float, way: int,
            back: int | None) -> int:
    """The run's end anchor: the ladder index nearest *goal*, moved at least one step from *here* the way the
    contour goes (*way*), so no two runs share an anchor and a restatement is always a transposition. At the band's
    edge the line turns; it never returns to the anchor two runs back (*back*, a pitch), so it cannot rock between
    two anchors (S6d.6: Bob, Cm/1000 bar 2, the same eight notes twice at the floor)."""
    at: int = _nearest(ladder, pm=pm, slot=slot, midi=goal)
    if (at - here) * way <= 0:
        at = here + way
    if not 0 <= at < len(ladder):               # the band's edge: the line turns there, it never stands still
        at = here - way
    move: int = 1 if at > here else -1
    while back is not None and 0 <= at < len(ladder) and sounding(pos=ladder[at], pm=pm, slot=slot) == back:
        at += move
    return min(max(at, 0), len(ladder) - 1)


def _start(*, ladder: list[int], pm: PosMidi, slot: HarmonicSlot, out: list[int], first: float) -> int:
    """Where a run starts: the tonic nearest the contour's first pitch for the line's first run (5/5 witnesses open
    on it), else the ladder tone nearest the line's last note."""
    if not out:
        tonics = [i for i, q in enumerate(ladder) if sounding(pos=q, pm=pm, slot=slot) % _PITCH_CLASSES == slot.root_pc]  # lawcheck: L028 pc
        return min(tonics, key=lambda i: abs(sounding(pos=ladder[i], pm=pm, slot=slot) - first))
    return _nearest(ladder, pm=pm, slot=slot, midi=sounding(pos=out[-1], pm=pm, slot=slot))


def _landing_index(*, ladder: list[int], pm: PosMidi, slot: HarmonicSlot, landing: int, witness: str) -> int:
    """The landing note's ladder index: a member of the held V (its third, the leading tone), asserted."""
    goal: int = pos_sounding(pm=pm, slot=slot, midi=landing)
    assert goal in ladder, (
        f"sweep {witness}: the landing note {landing} is no tone of the last run's ladder over the held "
        f"{slot.numeral} -- the plan holds V there, so the leading tone (or V's root) must be a member")
    return ladder.index(goal)


def _way(points: tuple[tuple[float, float], ...], begin: float, end: float) -> int:
    """The way the contour goes between two shares of the line: up (or level) or down."""
    return 1 if anchor(points, end) >= anchor(points, begin) else -1


def _run_notes(*, ladder: list[int], here: int, target: int, n: int, first: bool, played: list[list[int]],
               fixed: bool, witness: str) -> list[int]:
    """The run's positions, from *here* to its ANCHOR in *n* steps of the ladder. A run never restates an earlier run
    note for note: over a returning harmony the sequence would play its opening again (Bob, Cm/1000: "bar 3 repeats
    bar 1 for 11 notes"), so its anchor is PLANNED as the first, from *target* on the way the run goes (at most
    `_RESTATE_SHIFTS` steps on), whose run restates none -- then, where the ladder's end stops it going on (D/1016's
    sweep, its target on the band's floor), back against the way, nearest first -- unless its end is *fixed* (the
    landing). Where every anchor within reach restates, the run is refused (plan_execute.md S7.2: never a restatement
    taken by default)."""
    way: int = 1 if target >= here else -1
    shifts: list[int] = [way * j for j in range(_RESTATE_SHIFTS + 1)] + [-way * j for j in range(1, _RESTATE_SHIFTS + 1)]
    anchors: list[int] = [target] if fixed else list(dict.fromkeys(
        min(max(target + shift, 0), len(ladder) - 1) for shift in shifts))
    runs = ([ladder[i] for i in (path if first else path[1:])]
            for path in (_walk(ladder=ladder, start=here, target=t, n=n, witness=witness) for t in anchors))
    fresh: list[int] | None = next((notes for notes in runs if fixed or notes not in played), None)
    assert fresh is not None, (
        f"sweep {witness}: every anchor {anchors} within {_RESTATE_SHIFTS} steps of the contour's restates an earlier "
        f"run note for note -- the run plan needs anchors that move on (plan_execute.md S7.2)")
    return fresh


def sweep_positions(*, spec: FigurationSpec, grid: HarmonicGrid, onsets: list[Fraction], per_beat: int,
                    scoring: Scoring, tracer: Tracer = NULL_TRACER) -> list[int]:
    """Every note's diatonic position: runs from anchor to anchor along the contour (module docstring), the last one
    into the landing note."""
    plan: SweepPlan = spec.sweep
    pm: PosMidi = key_pos_midi(key=spec.from_key)
    _compasses, band = keyboard(scoring=scoring)
    landing: int = plan.target - plan.draw.landing_step
    points = contour(plan=plan, end=landing, low=band[0], high=band[1], tracer=tracer)
    low, high = planned_band(plan=plan, scoring=scoring)
    span: int = len(onsets) - 1
    out: list[int] = []
    anchors: list[int] = []                     # the pitch each run ended on
    played: list[list[int]] = []                # every run's notes, as positions
    start: int = 0
    runs: list[int] = run_lengths(plan=plan, notes=len(onsets), per_beat=per_beat)
    for k, length in enumerate(runs):
        slot: HarmonicSlot = slot_at(grid=grid, onset=onsets[start])
        ladder: list[int] = _ladder(plan=plan, pm=pm, slot=slot, low=low, high=high)
        here: int = _start(ladder=ladder, pm=pm, slot=slot, out=out, first=points[0][1])
        end_share: float = (start + length - (1 if not out else 0)) / span
        last: bool = k == len(runs) - 1
        if not out and length == 1:              # a one-note stub opens the line on its tonic
            out.append(ladder[here])
            start += length
            continue
        target: int = (_landing_index(ladder=ladder, pm=pm, slot=slot, landing=landing, witness=plan.draw.witness)
                       if last else _target(ladder=ladder, pm=pm, slot=slot, here=here,
                                            goal=anchor(points, end_share), way=_way(points, start / span, end_share),
                                            back=anchors[-2] if len(anchors) > 1 else None))
        notes: list[int] = _run_notes(ladder=ladder, here=here, target=target, n=length if not out else length + 1,
                                      first=not out, played=played, fixed=last, witness=plan.draw.witness)
        played.append(notes)
        out.extend(notes)
        anchors.append(sounding(pos=out[-1], pm=pm, slot=slot))
        start += length
    return out
