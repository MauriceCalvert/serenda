"""Per-bar harmony prototypes derived from the sounding line.

Entry bars take the best-fit chord of the lead voice's strong-beat degrees;
episode bars take the sounding repetition root (PD in the free tail);
figuration bars take the span's through-composed progression degree. Hoisted
out of harmonic_planner (M008); each builder emits one whole-bar _Proto.
"""

from fractions import Fraction

from common.domain import (
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    GeneratedSubjectPair,
)
from episode.episode_planner import _statement_span
from planner.harmonic_planner_proto import _Proto, _bar_window
from theory.harmony import wrap_degree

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
) -> _Proto:
    """Best-fit chord of the lead line's strong-beat degrees in this
    bar (v1_3_plan item 5 -- replaces the tonic-half/dominant-half
    guess that declared dominants over content outlining nothing of
    the kind, #0014). Falls back to the old convention (tonic
    opening, dominant close) when the line has ended before the bar.

    A KEY ARRIVAL (the piece start or a key-area start) is the exception:
    it ESTABLISHES its key, so the arrival bar is the tonic in root
    position -- the entering subject states the tonic on the downbeat, so
    the tonic bass roots it (checker.piece_checker_harmony.check_rooted_arrivals).
    Best-fit would otherwise label it a non-tonic chord the tonic bass
    cannot root: a subject whose beat-3 degree is 4 makes IV cover more
    strong beats than I, so the opening C-major statement was tagged IV
    -- an unrooted IV arrival the ear hears as plain tonic C."""
    start, end = _bar_window(bar=bar, bl=bl)
    if is_key_arrival:
        return _Proto(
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
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _episode_repetition_starts(
    episode: EpisodeSpec,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Onset of each repetition relative to the episode start.

    Mirrors episode_planner._compute_total_planned: a repetition
    advances one statement span, augmented transforms two."""
    span: Fraction = _statement_span(skeleton=episode.skeleton, metre=metre)
    starts: list[Fraction] = []
    t: Fraction = Fraction(0)
    for r in range(episode.repetition_count):
        starts.append(t)
        if episode.transform_schedule[r].startswith("augment"):
            t += span * 2
        else:
            t += span
    return starts


def _episode_bar_proto(
    bar: int,
    episode: EpisodeSpec,
    key: str,
    bl: Fraction,
    metre: tuple[int, int],
) -> _Proto:
    """Root of the repetition sounding at the bar start; PD in the tail."""
    start, end = _bar_window(bar=bar, bl=bl)
    offset: Fraction = start - (episode.start_bar - 1) * bl
    starts: list[Fraction] = _episode_repetition_starts(
        episode=episode, metre=metre,
    )
    span: Fraction = _statement_span(skeleton=episode.skeleton, metre=metre)
    last_end: Fraction = starts[-1] + (
        span * 2 if episode.transform_schedule[-1].startswith("augment")
        else span
    )
    if offset >= last_end:
        # Free tail: directed motion toward the next span (PD zone).
        root: int = 4
    else:
        rep: int = 0
        for r, s in enumerate(starts):
            if s <= offset:
                rep = r
        root = wrap_degree(
            d=1 + episode.transposition_interval * rep + episode.pl_offset
        )
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _figuration_bar_proto(
    bar: int,
    figuration: FigurationSpec,
    key: str,
    bl: Fraction,
) -> _Proto:
    """Chord for one bar of a figuration span (prelude_probe.md S4.4).

    The root is the bar's degree of the span's through-composed
    progression (the model-supplied descending circle of fifths,
    progression_planner) -- goal-directed functional harmony that moves
    every bar, NOT the old four-chord bar-loop nor the subject-fragment
    transposition sequence _episode_bar_proto replays (#0061). The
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
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )
