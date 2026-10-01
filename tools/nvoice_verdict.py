"""One movement judged by one family, and the named SELECTIONS that read that judgement.

A verdict carries the stats its family measured and the reasons it was refused; `reasons` empty means
accepted. The three TESTS are code because each is an algorithm; WHICH test a selection applies, and
with what numbers, is `data/selection/families.yaml`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

import nvoice_selection_load as sl
from nvoice_movement_key import MovementKey
from nvoice_settings import CRITERIA, FAMILY_ACTUATORS, FAMILY_STREAMS




@dataclass(frozen=True)
class Verdict:
    """One movement judged by one family. `reasons` empty = accepted (a trusted, one-voice-per-stream movement)."""
    key: MovementKey
    movement_id: int
    family: str
    live_voices: int
    metre: str
    genre: str
    n_bars: int                    # movement bars (floor(last onset / bar) + 1; ACTUATORS: MAX(tNote.bar)); 0 when never assembled
    full_share: float              # STREAMS: bars in which every stream sounds (onset role != T)
    runner_share: float            # STREAMS: bars carrying an R1 runner
    onset16_runner_share: float    # STREAMS: bars carrying a revision-2 onset-16th runner (fig3's selection)
    census_full_bars: int          # LINES: bars in which EVERY census line sounds
    one_runner_share: float        # LINES: full bars with exactly one census runner
    reasons: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return not self.reasons

    def stats(self) -> dict[str, float]:
        if self.family == FAMILY_ACTUATORS:
            return {"n_bars": self.n_bars}
        if self.family == FAMILY_STREAMS:
            return {"full_share": round(self.full_share, 3), "r1_runner_share": round(self.runner_share, 3),
                    "onset16_runner_share": round(self.onset16_runner_share, 3)}
        return {"census_full_bars": self.census_full_bars, "one_runner_share": round(self.one_runner_share, 3)}

def _accepted(v: Verdict, selection: sl.Selection) -> bool:
    """Accepted by the family's own gates, with no texture test on top (`accepted`, `trusted`)."""
    return v.accepted

def _figural(v: Verdict, selection: sl.Selection) -> bool:
    """Every stream sounds in `full_min` of the bars, and `runner_min` of them carry a runner. WHICH
    runner reading is the selection's own: R1 (ruled), or revision 2's onset-16th, which chose fig3."""
    runner = v.runner_share if selection.params["runner"] == "r1" else v.onset16_runner_share
    return v.accepted and v.full_share >= selection.share("full_min") and runner >= selection.share("runner_min")

def _one_runner(v: Verdict, selection: sl.Selection) -> bool:
    """Accepted, not one of the excluded corpus genres, and one census runner often enough (FIG_SOLO)."""
    return (v.accepted and v.genre not in selection.labels("exclude_corpus_genres")
            and v.one_runner_share >= selection.share("one_runner_min"))


# The closed set of selection TESTS. A new selection is a `families.yaml` edit; a new KIND of test is a
# new entry here, which is the honest line -- a test no reader implements could only be a silent no-op.
_TESTS: Mapping[str, Callable[[Verdict, sl.Selection], bool]] = {
    "accepted": _accepted, "figural": _figural, "one_runner": _one_runner}


def passes(v: Verdict, selection: str) -> bool:
    """Does this verdict pass the NAMED selection (`data/selection/families.yaml`)?"""
    sel = CRITERIA.selection(selection)
    assert v.family == sel.family, (
        f"selection {selection!r} reads the {sel.family!r} family, {v.key.label} is {v.family}")
    assert sel.test in _TESTS, f"selection {selection!r} names test {sel.test!r}; implemented: {sorted(_TESTS)}"
    return _TESTS[sel.test](v, sel)

def _verdict(key: MovementKey, movement_id: int, family: str, live: int, metre: str, genre: str,
             reasons: Sequence[str], **stats: float) -> Verdict:
    return Verdict(key=key, movement_id=movement_id, family=family, live_voices=live, metre=metre, genre=genre,
                   n_bars=int(stats.get("n_bars", 0)), full_share=stats.get("full_share", 0.0),
                   runner_share=stats.get("runner_share", 0.0),
                   onset16_runner_share=stats.get("onset16_runner_share", 0.0),
                   census_full_bars=int(stats.get("census_full_bars", 0)),
                   one_runner_share=stats.get("one_runner_share", 0.0), reasons=tuple(reasons))
