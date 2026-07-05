"""Archetype-family fingerprinting for the pinned-archetype positional steer.

_archetype_match_ratio scores a candidate's fit to a pinned family (scalar /
triadic / compound / chromatic / sequence) in [0, 1]; _is_chromatic_gesture is
its data-driven chromatic-membership lookup. Sequence membership defers to
kopfmotiv_sequence._sequence_coverage. Split out of kopfmotiv.py for M008;
behaviour unchanged. _archetype_match_ratio is re-exported by the kopfmotiv
facade for external callers.
"""

from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_sequence import _sequence_coverage
from theory.gestures import load_head_gestures
from theory.sg_constants import (
    KM_ARCHETYPE_STEP_INTERVAL,
    KM_ARCHETYPE_THIRD_INTERVAL,
    KM_LEAP_FLOOR_DIATONIC,
)


def _archetype_match_ratio(
    candidate: KopfmotivCandidate,
    archetype: str,
) -> float:
    """Return a candidate's match to a PINNED archetype family in [0, 1].

    The positional steer (#0101) reads this: 1.0 = a textbook member of the
    family, 0.0 = no family character, pulled to the back. Each family has its
    own fingerprint, read off the candidate's signed diatonic pitch levels:

    * scalar  -- fraction of adjacent intervals that are steps (|d| == 1): runs.
    * triadic -- fraction that are thirds (|d| == 2): broken-chord skips.
    * compound -- fraction that are leaps (|d| >= floor) AND reverse the sign of
      the previous interval: the alternating wide leaps that imply two voices in
      one line.
    * chromatic -- the diatonic enumerator emits no semitones, so an enumerated
      head can never carry chromatic colour; only the gesture-pool path can
      (gestures.py). A candidate matches iff it was seeded by a chromatic head
      gesture (carries an `archetype == "chromatic"` gesture name).
    * sequence -- the diatonic enumerator never builds a repeated-cell head;
      only the sequence constructor does. A candidate matches iff it carries a
      detectable transposed-cell repeat in its pitch levels.

    The two non-diatonic families (chromatic / sequence) return 0.0 for an
    enumerated candidate, so the steer leaves the constructed/gesture-born heads
    leading and the brute heads behind.
    """
    pls: tuple[int, ...] = candidate.pitch_levels
    diffs: list[int] = [pls[i + 1] - pls[i] for i in range(len(pls) - 1)]
    if not diffs:
        return 0.0

    if archetype == "scalar":
        steps: int = sum(1 for d in diffs if abs(d) == KM_ARCHETYPE_STEP_INTERVAL)
        return steps / len(diffs)

    if archetype == "triadic":
        thirds: int = sum(
            1 for d in diffs if abs(d) == KM_ARCHETYPE_THIRD_INTERVAL
        )
        return thirds / len(diffs)

    if archetype == "compound":
        alternating_leaps: int = 0
        for i, d in enumerate(diffs):
            if abs(d) < KM_LEAP_FLOOR_DIATONIC:
                continue
            if i == 0:
                alternating_leaps += 1
                continue
            if d * diffs[i - 1] < 0:  # sign reversal -> implied second voice
                alternating_leaps += 1
        return alternating_leaps / len(diffs)

    if archetype == "chromatic":
        return _is_chromatic_gesture(gesture=candidate.gesture)

    assert archetype == "sequence", (
        f"unexpected pinned archetype {archetype!r}; expected one of "
        f"scalar/triadic/compound/chromatic/sequence"
    )
    return _sequence_coverage(pitch_levels=pls)


def _is_chromatic_gesture(gesture: str | None) -> float:
    """1.0 iff *gesture* names a chromatic head gesture, else 0.0.

    The chromatic archetype lives only in the gesture vocabulary (the diatonic
    enumerator emits no semitones); a head matches the pinned chromatic family
    exactly when it was seeded by a gesture the YAML tags `archetype:
    chromatic`. Reads the loaded table so the membership stays data-driven."""
    if gesture is None:
        return 0.0
    table: dict[str, dict] = load_head_gestures()
    entry: dict | None = table.get(gesture)
    if entry is None:
        return 0.0
    return 1.0 if entry.get("archetype") == "chromatic" else 0.0
