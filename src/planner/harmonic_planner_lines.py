"""Per-bar harmony prototypes derived from the sounding line.

Entry bars OF THE WOVEN SINFONIA take the best-fit chord of the lead voice's strong-beat degrees (its
weave lays the surface after planning, so its sound cannot be read; a block-rendered entry is planned
from what it sounds instead, harmonic_planner_windows, #0462);
episode bars take a moving-bass progression, one root per HALF-bar (two Proto per
bar), so the chord-tone figure stops tiling one held chord across the bar (operator
ruling 2026-08-21); figuration bars take the span's through-composed progression
degree. Hoisted out of harmonic_planner (M008); the entry/figuration builders emit
one whole-bar Proto, the episode builder two half-bar protos.
"""

from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PEDAL
from common.domain import (
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    GeneratedSubjectPair,
)
from planner.harmonic_planner_proto import Proto, _bar_window

# Tie-break preference for best-fit roots: tonic first, then the
# functional anchors (D, PD), then the substitutes.
_ROOT_PREFERENCE: tuple[int, ...] = (1, 5, 4, 6, 2, 3, 7)


def _entry_lead_degrees(
    pair: GeneratedSubjectPair,
    treatment: str,
) -> tuple[list[int], list[Fraction]]:
    """The degrees the entry's lead voice actually sounds (v1_3_plan
    item 5): inversion mirrors the subject the same way the renderer
    does; everything else states it."""
    degrees: list[int] = list(pair.subject_degrees)
    if treatment == "inversion":
        anchor: int = degrees[0]
        degrees = [((2 * anchor - d - 1) % 7) + 1 for d in degrees]
    return degrees, list(pair.subject_durations)


def _best_fit_root(degrees: list[int]) -> int | None:
    """Diatonic root whose triad covers most of *degrees*; ties break
    by _ROOT_PREFERENCE. None for an empty sample."""
    if not degrees:
        return None
    best: int | None = None
    best_count: int = -1
    for root in _ROOT_PREFERENCE:
        members: set[int] = {
            ((root - 1 + i) % 7) + 1 for i in (0, 2, 4)
        }
        count: int = sum(1 for d in degrees if d in members)
        if count > best_count:
            best = root
            best_count = count
    assert best is not None
    return best


def _entry_bar_proto(
    bar: int,
    entry: EntrySpec,
    key: str,
    bl: Fraction,
    pair: GeneratedSubjectPair,
    is_key_arrival: bool = False,
) -> Proto:
    """Best-fit chord of the lead line's strong-beat degrees in this
    bar (v1_3_plan item 5 -- replaces the tonic-half/dominant-half
    guess that declared dominants over content outlining nothing of
    the kind, #0014). Falls back to the old convention (tonic
    opening, dominant close) when the line has ended before the bar.

    A KEY ARRIVAL (the piece start or a key-area start) is the exception:
    it ESTABLISHES its key, so the arrival bar is labelled the tonic in root
    position -- the entering subject states the tonic on the downbeat. (The
    checker enforces a rooted bass only at the piece start and cadences, not at
    a bare key-area onset -- corpus revision 2026-08-22; but labelling the
    arrival bar tonic keeps its numeral honest regardless.) Best-fit would
    otherwise label it a non-tonic chord: a subject whose beat-3 degree is 4
    makes IV cover more strong beats than I, so the opening C-major statement
    was tagged IV -- an inverted-IV label the ear hears as plain tonic C."""
    start, end = _bar_window(bar=bar, bl=bl)
    if is_key_arrival:
        return Proto(
            start=start, end=end, local_key=key, root_degree=1,
            force_dominant=False, secondary_target=None,
            numeral_override=None, is_dominant_prep=False,
        )
    line_degrees, line_durations = _entry_lead_degrees(
        pair=pair, treatment=entry.treatment,
    )
    window_start: Fraction = (bar - entry.bar) * bl
    sounding: list[int] = []
    for strong in (window_start, window_start + bl / 2):
        t: Fraction = Fraction(0)
        for d, dur in zip(line_degrees, line_durations):
            if t <= strong < t + dur:
                sounding.append(d)
                break
            t += dur
    root: int | None = _best_fit_root(degrees=sounding)
    if root is None:
        i: int = bar - entry.bar
        root = 1 if i < entry.entry_bars - entry.entry_bars // 2 else 5
    return Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _episode_bar_protos(
    bar: int,
    episode: EpisodeSpec,
    key: str,
    bl: Fraction,
) -> list[Proto]:
    """The two HALF-bar harmony prototypes for one episode bar -- a moving bass.

    Reads `episode.harmonic_progression`, one root DEGREE per half-bar over the whole
    span (`plan_episode_progression`; populated by the imitative model). The former
    `_episode_bar_proto` emitted ONE whole-bar triad at the sounding repetition root, so a
    non-modulating gap (every episode is single-key -- gaps split at key seams -- hence zero
    transposition) held one chord across the bar and the chord-tone figure TILED it. Two
    half-bar slots give that figure fresh chord tones mid-bar, so the span reads as a sequence
    over a moving bass rather than a tiled statement (operator ruling 2026-08-21).

    No held-chord fallback (L021): the progression MUST be present and cover the span; a bare
    spec that never went through the imitative populate step is a construction bug, asserted
    here rather than silently defaulted."""
    prog: tuple[int, ...] = episode.harmonic_progression
    assert prog, (
        f"episode at bar {episode.start_bar} carries no harmonic_progression; the imitative "
        f"model must populate it after plan_episodes (plan_episode_progression)"
    )
    assert len(prog) == 2 * episode.bars, (
        f"episode at bar {episode.start_bar} has {len(prog)} progression degrees for "
        f"{episode.bars} bars; plan_episode_progression emits 2 per bar (one per half-bar)"
    )
    i: int = bar - episode.start_bar
    assert 0 <= i < episode.bars, (
        f"bar {bar} outside episode span "
        f"[{episode.start_bar}, {episode.start_bar + episode.bars})"
    )
    start, end = _bar_window(bar=bar, bl=bl)
    mid: Fraction = start + bl / 2
    return [
        Proto(
            start=lo, end=hi, local_key=key, root_degree=prog[2 * i + h],
            force_dominant=False, secondary_target=None,
            numeral_override=None, is_dominant_prep=False,
        )
        for h, (lo, hi) in enumerate(((start, mid), (mid, end)))
    ]


def _figuration_bar_proto(
    bar: int,
    figuration: FigurationSpec,
    key: str,
    bl: Fraction,
) -> Proto:
    """Chord for one bar of a figuration span (prelude_probe.md S4.4, design doc retired at 6d27e2b8).

    The root is the bar's degree of the span's through-composed
    progression (the model-supplied descending circle of fifths,
    progression_planner) -- goal-directed functional harmony that moves
    every bar, NOT the old four-chord bar-loop (#0061). The
    dominant-prep override (below) still supplies the cadential V at span
    ends; the progression is tonic-resolved so the handoff does not
    retrogress (#0053)."""
    start, end = _bar_window(bar=bar, bl=bl)
    idx: int = bar - figuration.start_bar
    assert 0 <= idx < figuration.bars, (
        f"bar {bar} outside figuration span "
        f"[{figuration.start_bar}, {figuration.start_bar + figuration.bars})"
    )
    assert not figuration.continuous, (
        f"figuration span at bar {figuration.start_bar} is CONTINUOUS "
        f"(through-composed) -- its harmony lives in the HarmonicGrid, so it must "
        f"never reach the bar-quantised proto builder (#0152). The continuous idiom "
        f"builds its modulating grid directly; only the shared figure engine tiles "
        f"a per-bar progression."
    )
    assert len(figuration.progression) == figuration.bars, (
        f"figuration span at bar {figuration.start_bar} has "
        f"{len(figuration.progression)} progression degrees for "
        f"{figuration.bars} bars (progression_planner must emit one per bar)"
    )
    root: int = figuration.progression[idx]
    pedal_triad = (figuration.figure_family == FIGURE_FAMILY_PEDAL
                   and figuration.pedal_degree is not None and figuration.pedal_degree != root)
    return Proto(
        start=start, end=end, local_key=key, root_degree=root, pedal_triad=pedal_triad,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )
