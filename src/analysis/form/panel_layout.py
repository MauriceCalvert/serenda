"""WHERE Bach puts a development's sequences against its HELD key areas -- the corpus facts the
imitative development's layout rests on (fingerprints W1, the layout settle, LS1 facts 1-3 of
`docs/Tier3_Design/algorithmic_fingerprints.md` section 4 W1).

The pure core of `tools/research/mine_panel_layout.py`, which does the IO. Per movement:

  * a HELD ARRIVAL is the onset of a `tKeyArea` area of `MODULATE_MIN_BARS` or more bars in a
    key other than the previous held key (the first area's key, the home, before any is held).
    `tKeyArea` is read per bar at low confidence and 38-48 % of its raw areas are one bar long,
    so a one-bar area is never an arrival: the detector's resolution is not a modulation.
  * the held areas partition the movement at its arrivals. The FIRST is the opening home area,
    `[1, first arrival)`; the INTERIOR areas are all but the first and the last.
  * the sequences are `detect_seq_runs.sequence_runs` at the DETECT pass's floor over
    `detect_devices.body_bars` (the caller hands them in), so every count is a lower bound.
  * a run starting in the opening home area is exactly one of, in this order:
    TRANSITION -- its last bar is the bar before the first arrival, or later (it drives into the
    arrival or crosses it); UNDER_EXPOSITION -- it starts before the end of the last voice's
    first exact statement (that statement's onset plus one subject); HOME_ONLY -- any other.
    Bach writes no HOME_ONLY run in the imitative slices, which is the premise the layout's home
    rule reads from here.
  * fact 1's spread: run starts by third of the development span (the bars at the `middle` and
    `far_point` stations), and the first interior area's runs and bars against all interior
    areas'.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from analysis.device.detect_modulate import MODULATE_MIN_BARS
from analysis.form.entry_population import Entry
from analysis.form.journey_stations import Area, station_at

# The opening home area's classes, in the precedence a run is tested in.
OPENING_CLASSES: tuple[str, ...] = ("transition", "under_exposition", "home_only")
# The development span fact 1 is read over: every bar between the exposition and the return.
_DEVELOPMENT_STATIONS: frozenset[str] = frozenset({"middle", "far_point"})
_THIRDS: int = 3


@dataclass(frozen=True)
class WorkLayout:
    """One movement's reading: its held areas and where its sequence runs start."""
    areas: tuple[tuple[int, int], ...]    # held areas as (first bar, last bar), in order
    interior_runs: tuple[int, ...]        # runs starting in each interior held area
    opening: tuple[tuple[int, str], ...]  # (first bar, OPENING_CLASSES class) per opening-area run
    thirds: tuple[int, ...]               # run starts by third of the development span


def held_arrivals(*, areas: tuple[Area, ...]) -> tuple[int, ...]:
    """The bar of each held arrival, in order (module docstring)."""
    previous: tuple[int, str] = (areas[0].pc, areas[0].mode)
    out: list[int] = []
    for area in areas:
        if area.bar_hi - area.bar_lo + 1 < MODULATE_MIN_BARS:
            continue
        if (area.pc, area.mode) != previous:
            out.append(area.bar_lo)
        previous = (area.pc, area.mode)
    return tuple(out)


def exposition_end(*, exact: tuple[Entry, ...], subject: Fraction) -> Fraction:
    """The offset at which the last voice's first exact statement ends: its onset + a subject."""
    assert exact and subject > 0, (
        f"the exposition's end needs exact entries and a positive subject, got {len(exact)} "
        f"entries and subject {subject}")
    firsts: dict["int | None", Fraction] = {}
    for entry in exact:
        firsts.setdefault(entry.actuator, entry.off_lo)
    return max(firsts.values()) + subject


def _opening_class(run: tuple[int, int, int], *, arrival: int, expo_end: "Fraction | None",
                   bar_length: Fraction) -> str:
    """The class of one run starting in the opening home area (module docstring)."""
    first, length, _step = run
    if first + length - 1 >= arrival - 1:
        return OPENING_CLASSES[0]
    assert expo_end is not None, (
        f"the run at bar {first} starts in the opening home area and is no transition, so only "
        f"the exposition's end can class it -- and this movement states no subject length or no "
        f"exact entry. Measure its subject (tools/research/mine_subject_length.py) before this mine.")
    return OPENING_CLASSES[1] if (first - 1) * bar_length < expo_end else OPENING_CLASSES[2]


def classifiable(*, areas: tuple[Area, ...], runs: tuple[tuple[int, int, int], ...], exact: tuple[Entry, ...],
                 subject: "Fraction | None") -> bool:
    """Whether every run starting in the opening home area can be classed: a transition always can; any other needs
    the exposition's end, so exact entries and a subject length (`_opening_class`). A movement that cannot is REFUSED
    by the mine and recorded (`no_subject_length`), as the entry-spacing mine refuses one -- never classed blind."""
    arrivals: tuple[int, ...] = held_arrivals(areas=areas)
    if not arrivals or (exact and subject):
        return True
    return all(first + length - 1 >= arrivals[0] - 1 for first, length, _step in runs if first < arrivals[0])


def _thirds(*, areas: tuple[Area, ...], starts: list[int]) -> tuple[int, ...]:
    """Run starts by third of the development span; none when the movement never departs."""
    span: list[int] = [bar for bar in range(areas[0].bar_lo, areas[-1].bar_hi + 1)
                       if station_at(areas=areas, bar=bar) in _DEVELOPMENT_STATIONS]
    if not span:
        return (0,) * _THIRDS
    lo, size = span[0], span[-1] - span[0] + 1
    counts: Counter = Counter(_THIRDS * (s - lo) // size for s in starts if lo <= s < lo + size)
    return tuple(counts[i] for i in range(_THIRDS))


def layout_of(*, areas: tuple[Area, ...], runs: tuple[tuple[int, int, int], ...],
              exact: tuple[Entry, ...], subject: "Fraction | None",
              bar_length: Fraction) -> WorkLayout:
    """One movement's layout from its key areas, its floor-3 runs and its exact entries."""
    arrivals: tuple[int, ...] = held_arrivals(areas=areas)
    assert arrivals, (
        f"no area of {MODULATE_MIN_BARS}+ bars leaves the home key in bars "
        f"{areas[0].bar_lo}-{areas[-1].bar_hi}, so the movement has no development to lay out; "
        f"diagnose its tKeyArea rows before mining it")
    starts: list[int] = sorted({1, *arrivals})
    held = tuple(zip(starts, [s - 1 for s in starts[1:]] + [areas[-1].bar_hi]))
    firsts: list[int] = [run[0] for run in runs]
    expo_end = exposition_end(exact=exact, subject=subject) if exact and subject else None
    return WorkLayout(
        areas=held,
        interior_runs=tuple(sum(lo <= s <= hi for s in firsts) for lo, hi in held[1:-1]),
        opening=tuple((run[0], _opening_class(run, arrival=arrivals[0], expo_end=expo_end,
                                              bar_length=bar_length))
                      for run in runs if run[0] < arrivals[0]),
        thirds=_thirds(areas=areas, starts=firsts))


def pooled(layouts: list[WorkLayout]) -> dict[str, dict]:
    """The slice's facts 1-3, in the shape `panel_layout.yaml` states them."""
    interior: Counter = Counter(n for w in layouts for n in w.interior_runs)
    opening: Counter = Counter(c for w in layouts for _bar, c in w.opening)
    developed: list[WorkLayout] = [w for w in layouts if w.interior_runs]
    first_bars: int = sum(w.areas[1][1] - w.areas[1][0] + 1 for w in developed)
    all_bars: int = sum(hi - lo + 1 for w in developed for lo, hi in w.areas[1:-1])
    return {
        "interior": {"areas": sum(interior.values()),
                     "sequences_per_area": dict(sorted(interior.items()))},
        "opening_home": {**{c: opening[c] for c in OPENING_CLASSES},
                         "transitions_per_work_max": max(
                             sum(c == OPENING_CLASSES[0] for _bar, c in w.opening)
                             for w in layouts)},
        "spread": {"run_starts_by_third": [sum(w.thirds[i] for w in layouts)
                                           for i in range(_THIRDS)],
                   "first_area_runs": sum(w.interior_runs[0] for w in developed),
                   "interior_runs": sum(interior[n] * n for n in interior),
                   "first_area_bar_share": Fraction(first_bars, all_bars) if all_bars else None}}
