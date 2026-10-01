"""The PHRASE BREATH's gesture, asserted after fill 2 (stage BR, the BR design's S7.2): `assert_breathed` reads the
finished line-plan door against the plan's breaths and refuses (L030) a gesture that breaks the design -- it names
the rule and the fill that wrote the note, and it never repairs.

Per breath, on the notes as they SOUND (each span's joint spelling, `planner.spun_line_span.span_spelled`):

- the JOINT LANDING (S6, critique 2 build MAJOR 1): every part sounds at the landing and its landing note sounds
  unbroken to the release; the part whose landing it is attacks there -- the lower part at a thinning comma's
  arrival, the runner at P where it lands there (the residual), a HELD family on its own strike in W at or before the
  landing; no note of any part sounds in the release;
- the landings: the lower part on the root, the upper on the tonic at a full comma (else the third or the root),
  never re-striking the pitch its part just played, the upper reached by step; a comma's hold never re-strikes its
  part's previous pitch (critique 2 music m1);
- one part at least MOVES over P;
- no runner approach note lasts a felt beat or more (a runner's hold is exempt), nor a moving upper principal's step
  into its landing (its other notes keep the family's rhythm, a held family's strike is its own);
- no approach note is an ATTRIBUTED dissonance: off its window's triad, dissonant against the other part from its own
  onset for a felt beat or more summed across the other part's changes, and unprepared (the comma's designed hold is
  exempt; a bass on the chord's root under an upper fourth is the upper note's dissonance, not its own);
- a carried upper principal's on-beat notes (it moves in the breath's approach rhythm over P, critique 2 music MAJOR
  1) are never the runner's pitch class, nor a metric-class pair with it against the grid point one beat or one
  subdivision back (`checker.piece_checker_beat_octaves.is_metric_parallel_pair`, read: L017).

The seat-recomputing must-rejects and the comma's anatomy are `planner.phrase_breath_assert_seat`'s; the breath's two
parts, as they sound and as the door holds them, `planner.phrase_breath_parts`'.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from checker.piece_checker_beat_octaves import is_metric_parallel_pair
from common.constants_breath import BREATH_CARRIER_RUNNER, BREATH_TIER_COMMA, BREATH_TIER_PLAIN
from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.constants_piece import PIECE_STEP_MAX_SEMITONES, PIECE_THIRD_SEMITONE_CLASSES
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_breath import PhraseBreath
from common.domain_line_plan import LinePlanDoor
from planner.phrase_breath_assert_seat import assert_seated
from planner.phrase_breath_parts import BreathParts, Heard, breath_parts, pc, previous, sounding
from planner.spun_runner_plan import runner_windows
from realizer.spun_breath_segments import on_felt_beat, onsets_from
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length
from theory.metre_beats import subdivision_length

# Intervals (semitone classes against the other part) that dissonate, the fourth included (the BR design's S7.2).
_DISSONANT: frozenset[int] = frozenset({1, 2, 5, 6, 10, 11})


def assert_breathed(*, door: LinePlanDoor, breaths: Sequence[PhraseBreath], figurations: list[FigurationSpec],
                    harmonic_grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int]) -> None:
    """Refuse (L030) any of *breaths* whose gesture on the finished *door* breaks the design (module docstring)."""
    if not breaths:
        return
    rws = runner_windows(figurations=figurations, grid=harmonic_grid, scoring=scoring, metre=metre)
    for breath in breaths:
        parts = breath_parts(door=door, breath=breath, figurations=figurations, grid=harmonic_grid, metre=metre)
        _joint(parts, grid=harmonic_grid)
        _moves(parts)
        _approach(parts, grid=harmonic_grid)
        _carried(parts, door=door, metre=metre)
        assert_seated(parts=parts, rws=rws, door=door, grid=harmonic_grid, scoring=scoring, metre=metre)


def _attacked(p: BreathParts, part: int, onset: Fraction) -> bool:
    """Whether *part*'s landing note may be attacked at *onset* (module docstring)."""
    b = p.breath
    if part == p.principal and p.held:   # its own strike: the window holding the landing ends on it (PlannedWindow)
        return True
    if part == p.lower and b.arrival is not None:   # the thinning comma's bass lands at the arrival
        return onset == b.arrival
    # the landing; P for a runner landing there (the residual: in W itself, under a principal that can carry)
    return onset == b.landing or (part == p.runner and b.tier == BREATH_TIER_PLAIN and onset == b.approach >= (
        b.window_start) and not p.held and p.spec.figure_family != FIGURE_FAMILY_PARALLEL)


def _joint(p: BreathParts, *, grid: HarmonicGrid) -> None:
    """The joint landing and release, and the landings' members, re-strikes and step (module docstring)."""
    b = p.breath
    thirds = {x for x in slot_at(grid, b.landing).chord_pcs if pc(x - b.root_pc) in PIECE_THIRD_SEMITONE_CLASSES} | {
        b.root_pc}   # the upper part's plain landing: W's third as it sounds (a runner's raised one too), or its root
    for part in (p.lower, p.upper):
        line = p.heard.get(part, ())
        n, hold = sounding(line, b.landing), sounding(line, b.approach)
        prev = None if n is None else previous(line, n[0])
        assert n is not None and n[0] + n[1] == b.release and _attacked(p, part, n[0]), (
            f"bar {b.bar}: v{part} sounds {n} at the landing {b.landing}: every part sounds there, unbroken to the "
            f"release {b.release}, attacked as its part lands (S6; a runner lands at P only inside W, under a principal "
            f"that can carry, S4.3) -- the fill that wrote it must land at source")
        assert pc(n[2]) == b.root_pc if part == p.lower or b.tier == BREATH_TIER_COMMA else pc(n[2]) in thirds, (
            f"bar {b.bar}: v{part} lands on {n[2]} (W's root pc {b.root_pc}): the lower part on the root, the upper on "
            f"the tonic at a full comma, else W's third or its root (BR S4.2, S5.3)")
        assert prev is None or prev[2] != n[2] and (
                part == p.lower or abs(n[2] - prev[2]) <= PIECE_STEP_MAX_SEMITONES), (
            f"bar {b.bar}: v{part} lands on {n} from {prev}: a landing never re-strikes its part's previous pitch, and "
            f"the upper part steps into it (BR S4.2 rule 5, S5.3)")
        before = None if hold is None or hold[0] != b.approach else previous(line, b.approach)
        assert part != p.lower or b.tier == BREATH_TIER_PLAIN or before is None or before[2] != hold[2] or (
            before[0] + before[1] != b.approach), (
            f"bar {b.bar}: the comma's hold {hold} re-strikes its part's previous {before}: the hold continues it "
            f"(`phrase_breath_held.continue_hold`, critique 2 music m1)")
    assert not (late := sorted((part, n) for part, line in p.heard.items() for n in line
                               if n[0] < b.barline and n[0] + n[1] > b.release)), (
        f"bar {b.bar}: {late} sound in the release [{b.release}, {b.barline}): both parts fall silent together (S6)")


def _moves(p: BreathParts) -> None:
    """One part at least attacks twice over P (the approach, into the arrival at a thinning comma)."""
    b = p.breath
    attacks = [sum(1 for n in p.heard.get(part, ()) if b.approach <= n[0] < p.into) for part in (p.lower, p.upper)]
    assert max(attacks) >= 2, (
        f"bar {b.bar}: over P [{b.approach}, {p.into}) the parts attack {attacks} times: one part at least moves "
        f"over P, the runner's slowed approach or the carried rhythm (BR S4.2, S5.2)")


def _approach(p: BreathParts, *, grid: HarmonicGrid) -> None:
    """No runner approach note, nor a moving upper principal's step note, of a felt beat or more; no attributed
    approach dissonance of a felt beat or more (module docstring)."""
    b = p.breath
    long = [n for n in p.heard.get(p.runner, ()) if b.approach <= n[0] and n[0] + n[1] <= b.landing
            and n[1] >= b.felt and (b.tier == BREATH_TIER_PLAIN or p.runner_above)]   # a lower runner's hold is exempt
    landing = sounding(p.heard.get(p.principal, ()), b.landing)
    step = None if landing is None else previous(p.heard.get(p.principal, ()), landing[0])
    if b.tier == BREATH_TIER_PLAIN and not p.runner_above and not p.held and step and step[0] >= b.approach:
        long += [step] if step[1] >= b.felt else []
    assert not long, (
        f"bar {b.bar}: {long} last a felt beat ({b.felt}) or more over the approach: a note of a felt beat is a held "
        f"note, not motion slowing (BR S4.2, S5.1) -- the approach rhythm is the cell's while it stays under one")
    for part, other in ((p.upper, p.lower), (p.lower, p.upper)):
        if part == p.lower and b.tier != BREATH_TIER_PLAIN:
            continue
        line, against = p.heard.get(part, ()), p.heard.get(other, ())
        bad = [n for n in line if b.approach <= n[0] < b.landing and _dissonant(n, against, b) >= b.felt
               and pc(n[2]) not in slot_at(grid, n[0]).chord_pcs and not _prepared(line, n)]
        assert not bad, (
            f"bar {b.bar}: v{part}'s approach notes {bad} are off their window's triad and dissonant against v{other} "
            f"from their onset for a felt beat or more, unprepared (BR S7.2, critique 2 music MAJOR 1)")


def _dissonant(n: Heard, other: Sequence[Heard], b: PhraseBreath) -> Fraction:
    """*n*'s dissonant time over [P, landing) from its own onset, summed across *other*'s changes -- none where it is
    consonant at its onset."""
    start, end = n[0], min(n[0] + n[1], b.landing)
    edges = sorted({start, end} | {x for o in other for x in (o[0], o[0] + o[1]) if start < x < end})
    hits = [(lo, hi) for lo, hi in zip(edges, edges[1:])
            if (o := sounding(other, lo)) is not None and pc(abs(n[2] - o[2])) in _DISSONANT]
    return sum((hi - lo for lo, hi in hits), Fraction(0)) if hits and hits[0][0] == start else Fraction(0)


def _prepared(line: Sequence[Heard], n: Heard) -> bool:
    """*n* continues its part's previous note on the same pitch (a suspension's preparation)."""
    prev = previous(line, n[0])
    return prev is not None and prev[2] == n[2] and prev[0] + prev[1] == n[0]


def _carried(p: BreathParts, *, door: LinePlanDoor, metre: tuple[int, int]) -> None:
    """A carried upper principal's on-beat notes over P: never the runner's pitch class, never a metric-class pair
    with it one beat or one subdivision back (module docstring)."""
    b = p.breath
    touch = next((w.breath for w in door.get(p.runner, {}).values() if w.breath is not None
                  and w.breath.breath == b), None)
    line, runner = p.heard.get(p.principal, ()), p.heard.get(p.runner, ())
    here = [n for n in line if b.approach <= n[0] < b.landing]
    if touch is None or touch.carrier != BREATH_CARRIER_RUNNER or p.runner_above or b.tier != BREATH_TIER_PLAIN or [
            n[0] for n in here] != onsets_from(start=b.approach, end=b.landing, rhythm=touch.approach_rhythm):
        return
    bar = bar_length(metre=metre)
    for n in (n for n in here[:-1] if on_felt_beat(onset=n[0], felt=b.felt, bar_start=n[0] // bar * bar)):
        now = sounding(runner, n[0])
        was = [(sounding(line, n[0] - back), sounding(runner, n[0] - back))
               for back in (beat_length(metre=metre), subdivision_length(metre=metre))]
        assert now is not None and pc(now[2]) != pc(n[2]) and not any(
            a is not None and r is not None and is_metric_parallel_pair(a1=a[2], b1=r[2], a2=n[2], b2=now[2])
            for a, r in was), (
            f"bar {b.bar}: the carried principal v{p.principal}'s on-beat {n} against the runner's {now} is "
            f"{'on its pitch class' if now is None or pc(now[2]) == pc(n[2]) else 'in a metric-class pair with it'}: "
            f"a chord tone never on the runner's pitch class, never a metric-class pair with it (BR S5.1, S5.3)")
