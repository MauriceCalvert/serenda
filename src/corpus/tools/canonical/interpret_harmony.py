"""The beat-windowed chord identifier: harmonic spans over the notated beat grid (Tier 2, T2).

Rewritten to the design of harmonic_grammar_campaign.md section 5.7 (simulated before it was
proposed; operator-ruled 2026-08-03). The retired segmenter coalesced salami slices on
(root, quality), so any passing tone that flipped a memoryless argmax broke the span: BWV 846/1
-- one chord per bar in every edition -- read as 8.37 spans/bar, and the corpus-wide median span
was one sixteenth. The six elements that replace it:

    1  the window is the notated BEAT, never the vertical slice (`interpret_windows`);
    2  a pitch class weighs the DURATION it sounds inside the window (`interpret_windows`);
    3  score = weighted precision x unweighted recall (`interpret_chords`);
    4  windows coalesce on ROOT alone; the QUALITY is decided ONCE over the run's NAMED
       windows, where the third is normally present somewhere -- never per window, where its
       absence let template order alternate `D dom7 / D minor7` inside one bar;
    5  an AMBIGUOUS window (silent, below the floor, or root-tied) does not break a span: it is
       absorbed when the named windows flanking it share a root. Harmony continues through an
       ambiguous instant; only a changed root is a boundary. An absorbed window contributes
       COVERAGE, never evidence -- what the identifier declined to name cannot vote on the
       quality or the confidence;
    6  a window is WITHHELD -- no chord named -- below CHORD_SCORE_FLOOR or when the best rival
       at a DIFFERENT root sits within CHORD_ROOT_MARGIN. A sparse set is genuinely
       under-determined; the honest answer is absence, and certify gates the absence too.

A span therefore runs from its first NAMED window through its last, absorbing the ambiguous
interior; leading and trailing ambiguous windows stay uncovered, and the uncovered share is the
movement's withheld coverage. The window universe is every beat window intersecting the
movement's sounding extent -- an anacrusis' empty opening beats are outside it, an interior
rest's are inside. Pure + deterministic given the notes and the metre.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_chords import best_quality, call_root
from corpus.tools.canonical.interpret_windows import bass_at, beat_windows, window_profiles
from corpus.tools.canonical.quantise_rebar import MetreMap, bar_and_beat

# The withholding policy (section 5.7, element 6), stated once and calibrated on the corpus.
# The FLOOR sits between the two-pc seventh-chord reading (1/2) and the clean dyad (2/3): a
# bare {C,D} must not name Dm7, and a bare fifth or third must survive to be judged on its
# rivals. The MARGIN is the coverage trade the operator rules on BY EAR on downstream output;
# 0 already withholds an EXACT root tie -- a bare third fits two roots at exactly 2/3, and
# resolving that by argmax order is the section 5.6 defect (the 5.7 simulation's margin-0 row
# let those ties through, which is where its 6.9% withheld figure came from; measured
# 2026-08-04, prelude slice: margin 0 reads median 2.01 spans/bar at 23.5% median uncovered
# coverage, and raising the margin withholds near-ties on top).
CHORD_SCORE_FLOOR = 0.55
CHORD_ROOT_MARGIN = 0.0
# Two float scores over the same masses can differ in the last bit by summation order alone;
# a margin test at exact equality would decide root ties by rounding noise.
_TIE_EPS = 1e-9


@dataclass(frozen=True)
class ChordSpan:
    onset: float
    span: float
    bar: int
    root_pc: int
    quality: str
    bass_pc: int
    confidence: float


@dataclass(frozen=True)
class HarmonyReading:
    """A movement's chord spans plus the withholding arithmetic certify re-derives.

    `windows` is the beat-window universe (every window intersecting sound); `named` the
    windows that called a root confidently; `absorbed` the ambiguous windows covered by a
    span's interior. `windows - named - absorbed` is the withheld coverage, and
    `quality_ties` counts runs whose quality fell to declared template order because no
    named window of the run ever stated a third -- counted, never hidden."""
    spans: tuple[ChordSpan, ...]
    windows: int
    named: int
    absorbed: int
    quality_ties: int


def read_harmony(notes: list[DecoNote], metre: MetreMap) -> HarmonyReading:
    """Identify the movement's chord spans over its beat grid (the section 5.7 design)."""
    assert notes, "read_harmony over no notes -- the caller skips empty movements"
    ordered = sorted(notes, key=lambda n: (n.offset, n.midi))
    sound_lo = ordered[0].offset
    sound_hi = max(n.offset + n.duration for n in ordered)
    windows = beat_windows(metre, sound_lo, sound_hi)
    profiles = window_profiles(ordered, windows)
    calls = _call_windows(profiles)
    runs = _coalesce(calls)
    spans: list[ChordSpan] = []
    ties = 0
    for first, last, root in runs:
        # The quality is decided over the run's NAMED windows only. An absorbed window is
        # evidence the identifier REFUSED to read (element 6: the honest answer is absence);
        # it contributes coverage, never a vote -- with it in the profile, a withheld
        # root-tied dyad could outweigh the named windows' unanimous third and flip a
        # C-major run to C minor (caught by the 2026-08-04 adversarial pass).
        merged: dict[int, float] = {}
        for i in range(first, last + 1):
            if calls[i] is None:
                continue
            for pc, mass in profiles[i].items():
                merged[pc] = merged.get(pc, 0.0) + mass
        quality, fit, tied = best_quality(merged, root)
        ties += int(tied)
        lo, hi = windows[first][0], windows[last][1]
        spans.append(ChordSpan(
            onset=round(float(lo), 6), span=round(float(hi - lo), 6),
            bar=bar_and_beat(offset=lo, metre=metre)[0], root_pc=root, quality=quality,
            bass_pc=bass_at(ordered, windows[first]), confidence=round(fit, 3)))
    named = sum(1 for c in calls if c is not None)
    absorbed = sum(last - first + 1 for first, last, _ in runs) - named
    return HarmonyReading(spans=tuple(spans), windows=len(windows), named=named,
                          absorbed=absorbed, quality_ties=ties)


def _call_windows(profiles: list[dict[int, float]]) -> list[int | None]:
    """Each window's confidently-called root, or None for an ambiguous window (element 6)."""
    calls: list[int | None] = []
    for profile in profiles:
        call = call_root(profile)
        if call is None or call.score < CHORD_SCORE_FLOOR - _TIE_EPS:
            calls.append(None)
            continue
        if call.rival >= call.score - CHORD_ROOT_MARGIN - _TIE_EPS:
            calls.append(None)                       # a rival root within the margin
            continue
        calls.append(call.root_pc)
    return calls


def _coalesce(calls: list[int | None]) -> list[tuple[int, int, int]]:
    """(first_window, last_window, root) runs -- coalesced on ROOT alone (elements 4 + 5).

    A run extends from one named window to the next named window sharing its root,
    absorbing every ambiguous window between them; a named window with a DIFFERENT root
    closes the run, and the ambiguous stretch between two different-root runs stays
    uncovered on both sides."""
    runs: list[tuple[int, int, int]] = []
    for i, root in enumerate(calls):
        if root is None:
            continue
        if runs and runs[-1][2] == root:
            runs[-1] = (runs[-1][0], i, root)
        else:
            runs.append((i, i, root))
    return runs
