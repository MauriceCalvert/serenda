# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): one function per frame fact
"""The FRAME of one planned episode for the walking-bass-under-a-block prototype (design_fortspinnung.md S8.13, its
binding fold S8.13.9): the station complex, the half-bar grid and its slots, the copy LEVEL OFFSETS, the parts (the
foundation that walks, the two run parts, fugue4's resting part), where each part's own previous material ends, the
next span (entry, cadence or the piece's end), its aims and the rest the entering part takes, and the contexts on both
sides. Read from a `blocks_capture.py` pickle (the played weave's pair, scoring, plan, homes, stamps, woven notes).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import FormalPlan, HarmonicSlot, Note
from common.domain_plan import EpisodeSpec
from common.episode_transposition import sequence_offset
from theory.grid_harmony import slot_at
from weave.weave_complex import WeaveComplex
from weave.weave_register import complex_from_scoring
from weave.weave_station_key import station_at_key

HALF: Fraction = Fraction(1, 2)
BEAT: Fraction = Fraction(1, 4)
QUAVER: Fraction = Fraction(1, 8)
DIATONIC: int = 7
FOLD: int = 3
IDIOM: Path = Path(__file__).resolve().parents[2] / "data" / "mined" / "nvoice" / "episode_idiom" / "episode_idiom.yaml"
GENRES: Path = Path(__file__).resolve().parents[2] / "data" / "genres"


def fold(d: int) -> int:
    """A diatonic interval folded to [-3, 3]."""
    return (d + FOLD) % DIATONIC - FOLD  # lawcheck: L028 a diatonic interval folded mod 7 (degree identity)


@dataclass  # L022-exempt: the frame memoises its slot and fault reads (mutable caches), built once per episode
class Frame:
    plan: FormalPlan
    ep: EpisodeSpec
    cx: WeaveComplex                       # the station complex (ep.from_key)
    genre: str
    bar: Fraction
    start: Fraction                        # the episode's own start (start_offset included)
    end: Fraction
    halves: list[Fraction]                 # every half-bar line from the one at/before start to end (exclusive)
    offsets: list[int]                     # the copy level offset per half bar (S8.13.1, R-B5 recurrence)
    slots: list[HarmonicSlot]              # the planned slot at each half-bar line
    foundation: int
    run_parts: tuple[int, ...]             # the parts carrying the runs (two)
    resting: int | None                    # fugue4's part resting through the episode
    free_at: dict[int, Fraction]           # where each part's own previous material ends (>= its first note's onset)
    last_pitch: dict[int, int]             # each part's last pitch before the episode
    aim: dict[int, int]                    # each part's first pitch in the next span, where it sounds there
    entering: int | None                   # the next entry's part, None before a cadence or the end
    rest_mode: str                         # the idiom's rest before the entering part: bar | beat | episode
    own_entry_next: bool                   # the foundation states the next entry (its W5 breath)
    before: list[Note]                     # the woven bar before the episode (kept whole: each part ends where it ends)
    after: list[Note]                      # the next span's first bar
    stamps: tuple = ()                     # the plan's interior cadences (the gate reads their spans)
    idiom: dict = field(default_factory=dict)
    _slots: dict = field(default_factory=dict)

    def slot(self, t: Fraction) -> HarmonicSlot:
        """The planned slot sounding at *t* (`grid_harmony.slot_at`, memoised per onset)."""
        if t not in self._slots:
            self._slots[t] = slot_at(self.plan.harmonic_grid, t)
        return self._slots[t]


def _genre_idiom(genre: str) -> dict:
    name: str = yaml.safe_load((GENRES / f"{genre}.yaml").read_text(encoding="utf-8"))["episode_idiom"]
    data = yaml.safe_load(IDIOM.read_text(encoding="utf-8"))
    return {"population": data["populations"][name], "figures": data["figures"]}


def offsets_for(ep: EpisodeSpec, halves_from: int) -> list[int]:
    """The copy level offset of each half bar of the episode, from its first bar's first half: the folded planned root
    interval half bar to half bar, except at a bar seam of a planned sequence, where `sequence_offset` rules (its
    folded alternation) while the plan's roots agree with it."""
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
    return out[halves_from:]


def _next_span(plan: FormalPlan, end_bar: int) -> tuple[str, int | None]:
    entry = next((e for e in plan.entries if e.bar == end_bar), None)
    if entry is not None:
        return "entry", entry.lead_voice
    cadence = next((c for c in plan.cadences if c.bar - c.bars + 1 == end_bar), None)
    return ("cadence", None) if cadence is not None else ("end", None)


def _resting(cx: WeaveComplex, entering: int | None, free_at: dict[int, Fraction]) -> int | None:
    """fugue4 (one more part than lines): the next entry's part where it is an upper part, else the upper part silent
    longest before the episode (S8.5.8, as built)."""
    if len(cx.parts.order) == len(cx.lines):
        return None
    uppers = [p for p in cx.parts.order if p != cx.parts.foundation]
    if entering in uppers:
        return entering
    return min(uppers, key=lambda p: (free_at[p], p))


def frame_for(d: dict, index: int, genre: str) -> Frame:
    plan: FormalPlan = d["plan"]
    ep: EpisodeSpec = plan.episodes[index]
    home = complex_from_scoring(pair=d["pair"], scoring=d["scoring"], homes=d["homes"])
    cx = station_at_key(cx=home, key=ep.from_key)
    bar = Fraction(cx.metre[0], cx.metre[1])
    first_bar: Fraction = (ep.start_bar - 1) * bar
    start: Fraction = first_bar + ep.start_offset
    end: Fraction = (ep.start_bar - 1 + ep.bars) * bar
    k0: int = int(ep.start_offset // HALF)
    halves = [first_bar + k * HALF for k in range(k0, 2 * ep.bars)]
    notes: list[Note] = d["notes"]
    prior = [n for n in notes if n.onset < start]
    free_at = {v: max([start] + [n.onset + n.duration for n in prior if n.voice == v]) for v in cx.parts.order}
    last_pitch = {v: max((n for n in prior if n.voice == v), key=lambda n: n.onset).pitch
                  for v in cx.parts.order if any(n.voice == v for n in prior)}
    after = [n for n in notes if end <= n.onset < end + bar]
    aim = {v: min((n for n in after if n.voice == v), key=lambda n: n.onset).pitch
           for v in cx.parts.order if any(n.voice == v and n.onset < end + BEAT * 2 for n in after)}
    kind, entering = _next_span(plan, ep.start_bar + ep.bars)
    idiom = _genre_idiom(genre)
    resting = _resting(cx, entering, free_at)
    uppers = tuple(p for p in cx.parts.order if p not in (cx.parts.foundation, resting))
    assert len(uppers) == 2, f"episode bar {ep.start_bar}: run parts {uppers} (two expected)"
    return Frame(plan=plan, ep=ep, cx=cx, genre=genre, bar=bar, start=start, end=end, halves=halves,
                 offsets=offsets_for(ep, k0), slots=[slot_at(plan.harmonic_grid, t) for t in halves],
                 foundation=cx.parts.foundation, run_parts=uppers, resting=resting, free_at=free_at,
                 last_pitch=last_pitch, aim=aim, entering=entering,
                 rest_mode=idiom["population"]["rest"], own_entry_next=entering == cx.parts.foundation,
                 before=[n for n in prior if n.onset + n.duration > start - bar], after=after,
                 stamps=tuple(d["stamps"]), idiom=idiom)
