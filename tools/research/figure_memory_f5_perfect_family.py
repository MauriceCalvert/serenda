"""figure_memory_f5_perfect_family -- M1.0 item F5, the <= 2-beat perfect family (figure_memory.md sec 2.1 F5).

Over F4's reader (`figure_memory_f4_surface`: the upper and lower voice, the top-note convention, `bars`), the
COMMON-OFFSET WALK is every onset of either voice at which both sound, read by the checker's own
`piece_checker_timeline._sounding_walk` over each voice's top line (its top struck note at each onset). A FAMILY
PAIR is two walk verticals (a1, b1) -> (a2, b2), t1 < t2, that the checker's own `is_metric_parallel_pair`
admits (L017: both pitch classes moved, and D013's similar perfect or contrary octaves), counted in two bands of
t2 - t1: at most one beat, and more than one but at most two beats (`theory.metre.beat_length`). Per band it
stages the pairs and their ARRIVALS (distinct second verticals), per 100 bars; and, of the <= 1-beat arrivals,
those whose departure is the ADJACENT walk vertical in similar motion (D013's own walk pair).

The registered prior (41.6 per 100 bars, the archive's scratch figure) is CONTEXT with no band, quoted beside the
reading and never compared as a stop: it counted the <= 1-beat arrivals of `c2b_bach/gcore.py:275-300` MINUS the
adjacent similar ones and MINUS those on the metric grids, a narrower object than this family.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Iterator, Mapping

from checker.piece_checker_beat_octaves import is_metric_parallel_pair
from checker.piece_checker_parallels import is_parallel_perfect_pair
from checker.piece_checker_timeline import _sounding_walk
from common.domain import Note
from figure_memory_corpus import FmMovement
from figure_memory_f4_surface import Surface, Voice, per_100_bars, surfaces
from figure_memory_item import Corpus, ItemCheck, ItemResult
from theory.metre import beat_length

NAME = "f5_perfect_family"
BANDS = ("at_most_1_beat", "over_1_to_2_beats")    # t2 - t1 in (0, 1] and (1, 2] beats
_REACH = 2              # beats: the family's widest span
_WALK_DEGREE = 1        # `Note.degree` placeholder: no corpus fact, and the walk reads onset and duration only
_ARCHIVE = "D:/projects/serenda-wt/_archive/beat-parallels/c2b_bach"    # dies at M1.2: harvested here
DEFINITIONS: dict[str, str] = {
    "the surface (upper, lower, top-note convention, bars)": "tools/research/figure_memory_f4_surface.py (F4's reader)",
    "the common-offset walk": "src/checker/piece_checker_timeline.py:120-133 (_sounding_walk); "
                              f"{_ARCHIVE}/gcore.py:247-254",
    "family pair": "src/checker/piece_checker_beat_octaves.py:76-85 (is_metric_parallel_pair)",
    "bands (<= 1 beat, (1, 2] beats), per 100 bars": f"{_ARCHIVE}/gcore.py:276-283 (the <= 1-beat reach), theory.metre",
    "adjacent similar (D013's walk pair)": "src/checker/piece_checker_parallels.py:32-58 (is_parallel_perfect_pair)",
}
Vertical = tuple[Fraction, int, int]    # (t, the upper voice's top pitch, the lower voice's)


def top_line(v: Voice) -> list[Note]:
    """The voice as a line: its top struck note at each onset. That IS the top-note convention only while every
    onset's notes end together and none outlasts the voice's next onset (the stored inter-onset length holds it):
    otherwise a still-sounding note would read as a rest, so it is refused."""
    heads = [v.attack(t) for t in v.onsets]
    assert all(len({r.end for r in h}) == 1 for h in heads) and all(
        h[0].end <= t for h, t in zip(heads, v.onsets[1:])), (
        f"{v.label}: a note outlasts its voice's next onset, or a double stop's notes end apart, so the top line "
        f"would drop a sounding note. A corpus Duration is an inter-onset interval; fix the surface's producer")
    tops = (max(h, key=lambda r: r.midi) for h in heads)
    return [Note(pitch=r.midi, onset=r.offset, duration=r.duration, voice=0, degree=_WALK_DEGREE) for r in tops]


def walk(s: Surface) -> list[Vertical]:
    onsets = sorted(set(s.upper.onsets) | set(s.lower.onsets))
    up = _sounding_walk(vnotes=top_line(s.upper), positions=onsets)
    lo = _sounding_walk(vnotes=top_line(s.lower), positions=onsets)
    return [(t, a.pitch, b.pitch) for t, a, b in zip(onsets, up, lo) if a is not None and b is not None]


def pairs(w: list[Vertical], beat: Fraction) -> Iterator[tuple[int, int, str]]:
    """Every (i, j, band) of walk verticals at most `_REACH` beats apart that the metric class admits."""
    for j in range(len(w)):
        i = j - 1
        while i >= 0 and w[j][0] - w[i][0] <= _REACH * beat:
            if is_metric_parallel_pair(a1=w[i][1], b1=w[i][2], a2=w[j][1], b2=w[j][2]):
                yield i, j, BANDS[0] if w[j][0] - w[i][0] <= beat else BANDS[1]
            i -= 1


def family(s: Surface) -> dict[str, object]:
    """One movement's family: the walk's length, each band's pairs and arrivals, the adjacent similar arrivals."""
    w = walk(s)
    found = list(pairs(w, beat_length(metre=s.metre)))
    bands = {b: {"pairs": sum(1 for *_, x in found if x == b), "arrivals": len({j for _, j, x in found if x == b})}
             for b in BANDS}
    adjacent = {j for i, j, x in found if x == BANDS[0] and i == j - 1
                and is_parallel_perfect_pair(w[i][1], w[i][2], w[j][1], w[j][2])}
    return {"walk": len(w), **bands, "adjacent_similar": len(adjacent)}


def _row(name: str, m: FmMovement, s: Surface) -> dict[str, object]:
    return {"population": name, "movement": m.key.as_triple(), "metre": list(m.metre), "bars": float(s.bars),
            **family(s)}


def _population(corpus: Corpus, name: str) -> tuple[dict[str, object], list[dict[str, object]]]:
    read, movements = surfaces(corpus, name)
    rows = [_row(name, m, s) for m, s in movements]
    bars = sum((s.bars for _, s in movements), Fraction(0))
    sums = {b: {k: sum(r[b][k] for r in rows) for k in ("pairs", "arrivals")} for b in BANDS}
    adjacent = sum(r["adjacent_similar"] for r in rows)
    rates = {b: {k: per_100_bars(n, bars) for k, n in c.items()} for b, c in sums.items()}
    return {"population": name, "read": read.counts(), "bars": float(bars), **sums, "adjacent_similar": adjacent,
            "per_100_bars": {**rates, "adjacent_similar": per_100_bars(adjacent, bars)}}, rows


def beside_prior(summary: Mapping[str, object], prior: Mapping[str, object]) -> ItemCheck:
    """The <= 1-beat reading with the prior quoted beside it: context, no band, never a stop."""
    assert prior["band"] is None, f"{NAME}: the prior registers a band {prior['band']!r}; F5 implements none"
    one, rate = summary[BANDS[0]], summary["per_100_bars"]
    return ItemCheck(
        label=f"F5 {prior['population']} {prior['family']} family beside the {prior['per_100_bars']} prior", ok=True,
        stop=False, detail=f"pairs {one['pairs']} ({rate[BANDS[0]]['pairs']:.2f}/100 bars), arrivals {one['arrivals']} "
                           f"({rate[BANDS[0]]['arrivals']:.2f}), adjacent similar {summary['adjacent_similar']} "
                           f"({rate['adjacent_similar']:.2f}); the prior {prior['per_100_bars']} counted arrivals "
                           f"minus adjacent similar minus the on-grid metric class ({prior['source']})")


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    roles, prior = registration["populations"], registration["prior"]
    assert prior["population"] == roles["read"], (
        f"{NAME}: the prior is {prior['population']}'s and the reading is {roles['read']}'s; a prior is quoted "
        f"beside its own population -- fix preregistration.yaml")
    read, rows = _population(corpus, roles["read"])
    sensitivity, sensitivity_rows = _population(corpus, roles["sensitivity"])
    summary = {"read": read, "sensitivity": {"post_hoc": True, **sensitivity}, "context": registration["context"]}
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows + sensitivity_rows},
                      checks=(beside_prior(read, prior),))
