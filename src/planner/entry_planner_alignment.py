"""Key-journey alignment: snap key arrivals onto development-entry starts.

Splits out of entry_planner_spans.py under the M008 size law. The density
grid (entry starts) and the recap bar are defined there; this module reads them
to re-place the proportional key arrivals so no entry or episode straddles a key
change. Exposed via the entry_planner facade and applied by the imitative model's
`align_journey` hook (composition_model/imitative.py). Spec:
docs/Tier4_Specs/entry_planner.md.
"""

from common.domain import CadenceSpec, GeneratedSubjectPair
from planner.entry_planner_grid import development_starts
from planner.entry_planner_spans import _entry_bars, _recap_bar


def align_journey_to_entries(
    key_journey: list[tuple[int, str]],
    pair: GeneratedSubjectPair,
    voice_count: int,
    cadences: list[CadenceSpec],
) -> list[tuple[int, str]]:
    """Snap every key ARRIVAL onto a development-entry START bar.

    A new key must be ESTABLISHED by a subject entry in that key: the development
    re-enters on `development_starts` (the grid the entry loop walks, each statement
    ending by the recap) and at the recap, so each arrival is moved to the nearest such
    start (ascending, distinct). Only a start a statement can take: a 2-bar subject's
    grid start one bar before the recap holds no entry, and an arrival snapped there
    fell inside the episode before the recap (#0468). Then NO entry and NO
    episode straddles a key change: every note's degree frame matches its slot's
    key, so the engraver can spell it (spelling.py) and the checker sees no cross-key
    naturalisation clang. The journey's KEY SEQUENCE (L017, from the brief) is
    untouched -- only the bars move, and they were a proportional centre, not a stamp
    (key_planner). Must run before plan_entries / plan_episodes / plan_harmonic_grid
    so all three read the aligned bars."""
    if len(key_journey) <= 1:
        return key_journey
    entry_bars: int = _entry_bars(pair)
    recap: int = _recap_bar(
        cadences=cadences, key_journey=key_journey, entry_bars=entry_bars,
    )
    starts: list[int] = [
        s for s in development_starts(recap=recap, voice_count=voice_count, entry_bars=entry_bars)
        if s < recap
    ] + [recap]

    aligned: list[tuple[int, str]] = [key_journey[0]]
    for _bar, key in key_journey[1:]:
        later: list[int] = [s for s in starts if s > aligned[-1][0]]
        if not later:
            break  # no entry start left for a further tour key (short piece): drop it
        nearest: int = min(later, key=lambda s: (abs(s - _bar), s))
        aligned.append((nearest, key))
        starts = [s for s in starts if s > nearest]
    return aligned
