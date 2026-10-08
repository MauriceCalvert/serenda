# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Builds one planned episode's walking-bass FRAME (``weave_walk_frame``) from the woven surface as it stands
(docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.1): the station complex of the episode's key, its half-bar grid,
which parts walk, run and rest, and the woven context on both sides.

The parts (S8.13.1 item 1): the foundation walks; at three parts the other two carry the runs; at four, two of the
three upper parts carry them and the third RESTS through the episode -- the next entry's part where it is an upper
part, else the upper part silent longest before the episode (S8.5.8, Bach: a part rests in .78 of his four-voice
episodes).

The CONTEXT is the woven bar before the episode and any PLANNED material sounding inside it -- an entry's notes that
run on past the entry (a stretto follower's tail, ``weaver_search_steps.overhang``): only the march's notes are
replaced (``weave_walk_fill``), so a part still sounding planned material begins its run or walk where that material ends.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import FormalPlan, Note
from common.ticks import Ticks
from theory.metre import bar_length
from weave.weave_complex import WeaveComplex
from weave.weave_line import relevelled
from weave.weave_station_key import station_at_key
from weave.weave_walk_faults import FaultReader
from weave.weave_walk_frame import Frame, aims, copy_offsets, episode_window
from weave.weave_walk_idiom import walk_idiom

_RUN_PARTS: int = 2
_QUAVERS_A_HALF: int = 4        # the walk's figures are Bach's four-quaver half bars (S8.13.3 W3)


def _entering(plan: FormalPlan, end_bar: int) -> int | None:
    """The part stating the entry at 1-based *end_bar*, None where a cadence or the body's end follows."""
    return next((e.lead_voice for e in plan.entries if e.bar == end_bar), None)


def _resting(cx: WeaveComplex, entering: int | None, free_at: dict[int, Fraction]) -> int | None:
    """A four-part weave's resting part (module docstring); None at three parts."""
    if len(cx.parts.order) == len(cx.lines):
        return None
    uppers: list[int] = [p for p in cx.parts.order if p != cx.parts.foundation]
    if entering in uppers:
        return entering
    return min(uppers, key=lambda p: (free_at[p], p))


def frame_for(*, plan: FormalPlan, index: int, home: WeaveComplex, notes: list[Note],
              spans: tuple[tuple[Fraction, Fraction], ...], varied: bool = False) -> Frame:
    """Episode *index*'s frame over the woven *notes* -- the surface WITHOUT the march notes the episode replaces --
    and *spans*, the interior cadences' (module docstring). *varied*: the complex's lines are the episode's planned
    MATERIAL (``EpisodeSpec.material``, toccata_implement.md S4c item 6), each relevelled, so its runs cut their
    windows from the varied lines: filler of the ideas' kind, not their cells."""
    ep = plan.episodes[index]
    assert not varied or ep.material is not None, f"episode bar {ep.start_bar}: a varied frame needs planned material"
    cx: WeaveComplex = station_at_key(cx=home, key=ep.from_key)
    cx = replace(cx, lines=tuple(relevelled(ln, lv) for ln, lv in zip(cx.lines, ep.material))) if varied else cx
    bar: Ticks = bar_length(metre=cx.metre)
    half, beat = bar / 2, Ticks(1, cx.metre[1])
    assert half == _QUAVERS_A_HALF * beat / 2, (
        f"episode bar {ep.start_bar}: the walk's figures fill a half bar of four quavers, the metre {cx.metre} does not")
    first_bar: Fraction = (ep.start_bar - 1) * bar
    start, end = episode_window(ep, bar)
    k0: int = int(ep.start_offset // half)
    prior: list[Note] = [n for n in notes if n.onset < end]     # before the episode, and the planned notes inside it
    free_at = {v: max([start] + [n.onset + n.duration for n in prior if n.voice == v]) for v in cx.parts.order}
    last_pitch = {v: max((n for n in prior if n.voice == v), key=lambda n: n.onset).pitch
                  for v in cx.parts.order if any(n.voice == v for n in prior)}
    after: list[Note] = [n for n in notes if end <= n.onset < end + bar]
    entering: int | None = _entering(plan, ep.start_bar + ep.bars)
    resting: int | None = _resting(cx, entering, free_at)
    runs = tuple(p for p in cx.parts.order if p not in (cx.parts.foundation, resting))
    assert len(runs) == _RUN_PARTS, f"episode bar {ep.start_bar}: run parts {runs} ({_RUN_PARTS} expected)"
    halves = tuple(first_bar + k * half for k in range(k0, 2 * ep.bars))
    grid = plan.harmonic_grid
    assert grid is not None, f"episode bar {ep.start_bar}: a walking-bass episode reads the plan's harmonic grid"
    frame = Frame(plan=plan, ep=ep, index=index, cx=cx, idiom=walk_idiom(plan.episode_idiom), bar=bar, half=half,
                  beat=beat, quaver=beat / 2, start=start, end=end, halves=halves, offsets=copy_offsets(ep, k0),
                  slots=(), foundation=cx.parts.foundation, run_parts=runs, resting=resting, free_at=free_at,
                  last_pitch=last_pitch, aim=aims(after, cx.parts.order, end, beat), entering=entering,
                  before=tuple(n for n in prior if n.onset + n.duration > start - bar), after=tuple(after),
                  reader=FaultReader(cx=cx, spans=spans))
    return replace(frame, slots=tuple(frame.slot(t) for t in halves))
