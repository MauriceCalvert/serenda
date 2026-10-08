# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The FRAME of one planned episode for the walking-bass texture (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13,
its binding fold S8.13.9): the station complex, the half-bar grid and its slots, the copy LEVEL OFFSETS (S8.13.1, the
critique-B5 recurrence), the parts (the foundation that walks, the two run parts, a four-part weave's resting part),
where each part's own previous material ends, the next span (an entry, a cadence or the body's end), its aims and the
rest the entering part takes, and the woven context on both sides. Built from the woven surface as it stands when the
episode is filled (an earlier filled episode included).
"""
from bisect import bisect_right
from collections.abc import Mapping
from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import FormalPlan, HarmonicSlot, Note
from common.ticks import Ticks, time_ticks
from common.domain_plan import EpisodeSpec
from common.episode_transposition import sequence_offset
from weave.weave_complex import WeaveComplex
from weave.weave_walk_faults import FaultReader
from weave.weave_walk_idiom import WalkIdiom
from weave.weave_walk_memo import WalkMemo

DIATONIC: int = 7
_FOLD: int = 3
_AIM_BEATS: int = 2             # a part's first note in the next span is its AIM if it sounds within two beats


def fold(d: int) -> int:
    """A diatonic interval folded to [-3, 3]."""
    return (d + _FOLD) % DIATONIC - _FOLD  # lawcheck: L028 a diatonic interval folded mod 7 (degree identity)


@dataclass(frozen=True)
class Frame:
    """One episode's frame (module docstring). ``halves`` runs from the half-bar line at or before ``start`` to
    ``end`` (exclusive); ``offsets`` and ``slots`` are per half bar."""
    plan: FormalPlan
    ep: EpisodeSpec
    index: int                              # the episode's index in plan order
    cx: WeaveComplex                        # the station complex (ep.from_key)
    idiom: WalkIdiom
    bar: Ticks
    half: Ticks
    beat: Ticks
    quaver: Ticks
    start: Ticks                            # the episode's own start (start_offset included)
    end: Ticks
    halves: tuple[Ticks, ...]
    offsets: tuple[int, ...]
    slots: tuple[HarmonicSlot, ...]
    foundation: int
    run_parts: tuple[int, ...]              # the two parts carrying the runs
    resting: int | None                     # a four-part weave's part resting through the episode
    free_at: Mapping[int, Ticks]            # where each part's own previous material ends (never before start)
    last_pitch: Mapping[int, int]           # each part's last pitch before the episode
    aim: Mapping[int, int]                  # each part's first pitch in the next span, where it sounds there
    entering: int | None                    # the next entry's part; None before a cadence or the body's end
    before: tuple[Note, ...]                # the woven bar before the episode (each part kept whole)
    after: tuple[Note, ...]                 # the next span's first bar
    reader: FaultReader                     # the verified list over the station complex (memoised)
    memo: WalkMemo = field(default_factory=WalkMemo)    # the frame's pure reads, memoised (S8.13.20 C2)
    # ``halves`` as raw ticks, the hot loops' seat test (derived, never passed; ``replace`` rebuilds it).
    half_set: frozenset[int] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "half_set", frozenset(h.ticks for h in self.halves))

    @property
    def rest_mode(self) -> str:
        return self.idiom.rest

    @property
    def own_entry_next(self) -> bool:
        """The foundation states the next entry (its W5 breath before it)."""
        return self.entering == self.foundation

    def slot(self, t: Ticks | Fraction) -> HarmonicSlot:
        """The planned slot sounding at *t*: a bisection of the grid's starts on raw ticks."""
        grid = self.plan.harmonic_grid
        tt: int = time_ticks(t)
        i: int = bisect_right(grid.start_ticks, tt) - 1
        assert i >= 0 and tt < grid.end_ticks[i], f"onset {t} not covered by the harmonic grid"
        return grid.slots[i]

    def bar_index(self, t: Ticks | Fraction) -> int:
        """The 0-based episode bar holding *t*."""
        return (time_ticks(t) - (self.ep.start_bar - 1) * self.bar.ticks) // self.bar.ticks


def copy_offsets(ep: EpisodeSpec, halves_from: int) -> tuple[int, ...]:
    """The copy level offset of each half bar of *ep*, from its first bar's first half: the folded planned root interval
    half bar to half bar, except at a bar seam of a planned sequence, where ``sequence_offset`` rules (its folded
    alternation) while the plan's roots agree with it."""
    hp: tuple[int, ...] = ep.harmonic_progression
    assert len(hp) == 2 * ep.bars, f"episode bar {ep.start_bar}: {len(hp)} roots for {ep.bars} bars (two a bar)"
    out: list[int] = [0]
    for k in range(1, len(hp)):
        u, second = divmod(k, 2)
        seq: int = sequence_offset(step=ep.sequence_step, unit=u) if ep.sequence_step else 0
        if ep.sequence_step and not second and (hp[k] - hp[0] - seq) % DIATONIC == 0:  # lawcheck: L028 degree identity
            out.append(seq)
            continue
        out.append(out[-1] + fold(hp[k] - hp[k - 1]))
    return tuple(out[halves_from:])


def episode_window(ep: EpisodeSpec, bar: Ticks) -> tuple[Ticks, Ticks]:
    """The episode's [start, end): its own start (start_offset included) to the bar line ending its last bar."""
    return (ep.start_bar - 1) * bar + ep.start_offset, (ep.start_bar - 1 + ep.bars) * bar


def aims(after: list[Note], parts: tuple[int, ...], end: Ticks, beat: Ticks) -> dict[int, int]:
    """Each part's first pitch in the next span, where the part sounds within its first two beats."""
    return {v: min((n for n in after if n.voice == v), key=lambda n: n.onset).pitch
            for v in parts if any(n.voice == v and n.onset < end + _AIM_BEATS * beat for n in after)}
