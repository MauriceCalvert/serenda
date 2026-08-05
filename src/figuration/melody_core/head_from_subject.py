"""Adapt a generated subject pair into the spun material the figuration renderer eats.

The fortspinnung Form (composition_model.fortspinnung) draws its material from the
imitative subject generator (``subject_source.generate``) rather than the mined head
pool (``choose_head``), because an imitative piece's SUBJECT/cell MUST come from the
subject generator, never a raw mined head (operator LAW 2026-07-13, rescoped 2026-08-04
to subject material only: a figuration FIGURE cell is drawn from its slice's mined cell
vocabulary instead -- ``composition_model.device_schedule_cells`` -- which does not touch
this module's callers). This module carries the two adapters that reduce a generated pair
to a ``GestureCell`` (a signed diatonic interval SHAPE plus coupled rhythm):

- ``cell_from_subject_pair`` -- the KOPFMOTIV as the HEAD's statement cell (the
  ``spun_gesture`` family). A tiny head fragment: the Vordersatz states it.
- ``spin_model_from_subject_pair`` -- the FORTSPINNUNG zone as the WHEEL's spin model
  (the ``spun_thread`` family, design 4.1). The largest, variable-length zone, whose
  CP-SAT objective sequences the head figure over the harmony -- spun-forth material by
  construction, so the wheel is no longer reduced to a near-fixed tiny incipit.

Both read ``subject_pitch_levels`` (cumulative diatonic offsets, pl[0]=0), NOT
``subject_degrees`` (which octave-wraps to 1..7, so its diffs lose the real melodic
leap): the intervals are consecutive pitch-level differences, the durations the source
notes' own durations. Zone boundaries are ``zones.kopfmotiv_end`` /
``zones.fortspinnung_end`` (exclusive).

Reach is BOUNDED, but the two adapters have DIFFERENT budgets because their renderers bound
compass differently:

- ``_KOPFMOTIV_REACH_CAP`` (5) -- the HEAD's ``spun_gesture`` seat RESERVES the cell's reach
  both ways and throws HARD on overflow (no fallback, L021), so a wider kopfmotiv is rejected
  at source; the same tight budget ``choose_head`` enforces on the mined pool.
- ``_SPIN_MODEL_REACH_CAP`` (12) -- the WHEEL's ``spun_thread`` renderer bounds compass by
  the LADDER CLAMP + the band refold (safe for ANY reach, proven in spun_thread_seat_test),
  not by reserving the model's reach, so a reach-5 cap would needlessly reject the real,
  wider fort zones the subject generator produces (a compact reach-5 spinning cell is not
  what Bach spins). The cap here is a defensive SANITY bound against a corrupt pitch-level
  array, not a compass-safety gate (design 4.1's cap, reconciled to the ladder-clamp seat).

Either way the reject names the fix (tighten the subject interval vocabulary), never a silent
clamp.
"""

from common.domain import GeneratedSubjectPair, GestureCell

# The HEAD (spun_gesture) seat reserves the cell's reach both ways and throws on overflow, so
# a step is 1 diatonic degree and 5 = up to a sixth -- the same ceiling choose_head enforces.
_KOPFMOTIV_REACH_CAP: int = 5
# The WHEEL (spun_thread) renderer clamps the figure inside the chord-tone ladder window (the
# refold keeps the window in compass), so it is compass-safe for any reach; this cap is a
# defensive sanity bound (~two octaves) that admits real fort zones and rejects only corrupt
# input. NOT a compass gate (the ladder clamp + seat-safety proof are).
_SPIN_MODEL_REACH_CAP: int = 12


def _reach(intervals: tuple[int, ...]) -> int:
    """The total diatonic span the cell sweeps from its anchor: the running sum's
    range (highest minus lowest cumulative point). 0 for a cell that never leaves the
    anchor. Mirrors figuration.melody_core.melody_head._reach (the head-pool filter)."""
    prefix = hi = lo = 0
    for iv in intervals:
        prefix += iv
        hi = max(hi, prefix)
        lo = min(lo, prefix)
    return hi - lo


def _kopfmotiv_intervals(pair: GeneratedSubjectPair) -> tuple[int, ...]:
    """The kopfmotiv's signed diatonic intervals -- consecutive diffs of
    ``subject_pitch_levels[:kopfmotiv_end]``. Shared by the cell builder and the
    seatability check (A007); asserts the pair covers its declared kopfmotiv."""
    k: int = pair.zones.kopfmotiv_end
    assert k >= 2, (
        f"kopfmotiv has {k} note(s); a spun cell needs at least 2 (one interval). "
        f"Widen the subject generator's kopfmotiv zone (zones.kopfmotiv_end)."
    )
    levels: list[int] = pair.subject_pitch_levels
    assert len(levels) >= k, (
        f"subject pair too short for its kopfmotiv_end={k}: "
        f"pitch_levels={len(levels)}. The pitch levels must cover the kopfmotiv."
    )
    return tuple(levels[i + 1] - levels[i] for i in range(k - 1))


def kopfmotiv_seats(pair: GeneratedSubjectPair) -> bool:
    """True iff the pair's kopfmotiv reach fits the HEAD ``spun_gesture`` seat budget
    (``_KOPFMOTIV_REACH_CAP``). The NON-throwing pre-check a genre draw consults to
    re-select a seatable subject BEFORE ``cell_from_subject_pair`` would assert (#0164)."""
    return _reach(_kopfmotiv_intervals(pair)) <= _KOPFMOTIV_REACH_CAP


def cell_from_subject_pair(pair: GeneratedSubjectPair) -> GestureCell:
    """The generated subject's KOPFMOTIV as a spun ``GestureCell`` (signed diatonic
    intervals + coupled rhythm). Pure and deterministic: a function of the pair only.

    Rejects at source (no fallback) a kopfmotiv too short to carry an interval, a pair
    whose parallel arrays disagree, or a kopfmotiv wider than the spun seat's reach
    budget -- each with a message naming the fix."""
    intervals: tuple[int, ...] = _kopfmotiv_intervals(pair)
    k: int = pair.zones.kopfmotiv_end
    durations: list = pair.subject_durations
    assert len(durations) >= k, (
        f"subject pair too short for its kopfmotiv_end={k}: "
        f"durations={len(durations)}. The durations must cover the kopfmotiv."
    )
    cell_durations: tuple = tuple(durations[:k])
    assert len(cell_durations) == len(intervals) + 1, (
        f"cell shape mismatch: {len(cell_durations)} durations vs "
        f"{len(intervals)} intervals (GestureCell requires durations == intervals + 1)."
    )
    reach: int = _reach(intervals)
    assert reach <= _KOPFMOTIV_REACH_CAP, (
        f"kopfmotiv reach {reach} diatonic steps exceeds the spun-seat budget "
        f"{_KOPFMOTIV_REACH_CAP}; a wider cell overflows the compass and the seat "
        f"throws (no fallback). Tighten the subject generator's interval vocabulary "
        f"(max_leap) or the kopfmotiv zone so its reach fits."
    )
    return GestureCell(intervals=intervals, durations=cell_durations)


def _cs_body_segment(pair: GeneratedSubjectPair) -> tuple[tuple[int, ...], tuple]:
    """The countersubject's BODY (past the inverted-kopfmotiv prefix) as (signed
    diatonic intervals, coupled durations) -- a head-length slice of cs1 starting at
    ``zones.kopfmotiv_end - 1`` (join in from the prefix). The CS has no zones, so the
    slice length borrows the subject's kopfmotiv length. The body is the FREELY-solved
    part of the CS (the prefix is a degree-fixed mirror-inversion of the subject head,
    transform_cs_kopfmotiv), so this cell is melodically INDEPENDENT of the subject --
    a genuine second idea B, not an imitative answer (operator ruling 2026-07-21: a
    prelude is not imitative; use the CS as raw distinct material). Pure; asserts the
    pair covers the slice."""
    levels: list[int] = pair.cs1_pitch_levels
    durations: list = pair.cs1_durations
    k: int = pair.zones.kopfmotiv_end
    lo: int = max(0, k - 1)
    n: int = min(k, len(levels) - lo)          # a head-length body slice, bounded
    assert n >= 2, (
        f"countersubject body slice [{lo}:{lo + n}] has {n} note(s); a spun cell needs "
        f">= 2. cs1 has {len(levels)} notes, kopfmotiv_end={k}. Widen the CS or the zone."
    )
    seg_levels: list[int] = levels[lo:lo + n]
    intervals: tuple[int, ...] = tuple(
        seg_levels[i + 1] - seg_levels[i] for i in range(n - 1)
    )
    return intervals, tuple(durations[lo:lo + n])


def cs_body_seats(pair: GeneratedSubjectPair) -> bool:
    """True iff the CS-body cell fits the spun_gesture seat budget -- the non-throwing
    pre-check the derivation draw consults so root B seats (analogue of kopfmotiv_seats)."""
    intervals, _ = _cs_body_segment(pair)
    return _reach(intervals) <= _KOPFMOTIV_REACH_CAP


def cs_body_cell_from_subject_pair(pair: GeneratedSubjectPair) -> GestureCell:
    """The countersubject BODY as a spun ``GestureCell`` -- the derivation prelude's
    second root idea B, melodically independent of the subject head A (see
    ``_cs_body_segment``). Pure and deterministic. Rejects at source a body wider than
    the spun seat's reach budget, with a fix-naming message (the draw pre-screens with
    ``cs_body_seats``)."""
    intervals, durations = _cs_body_segment(pair)
    reach: int = _reach(intervals)
    assert reach <= _KOPFMOTIV_REACH_CAP, (
        f"CS-body reach {reach} diatonic steps exceeds the spun-seat budget "
        f"{_KOPFMOTIV_REACH_CAP}; a wider cell overflows the compass and the seat throws "
        f"(no fallback). Tighten the CS interval vocabulary."
    )
    return GestureCell(intervals=intervals, durations=durations)


def cell_reach_ok(cell: GestureCell) -> bool:
    """True iff *cell*'s reach fits the spun_gesture seat budget (_KOPFMOTIV_REACH_CAP).
    The NON-throwing gate for a DERIVED cell (a planner transform of the head/tail --
    prelude_derivation's lift/drop/descent figures can widen the reach), consulted at the
    subject draw so an over-reaching derivation re-selects the pair before the seat throws."""
    return _reach(cell.intervals) <= _KOPFMOTIV_REACH_CAP


def _spin_model_segment(pair: GeneratedSubjectPair) -> tuple[tuple[int, ...], tuple]:
    """The fort-zone spin model's (signed diatonic intervals, coupled durations): the joining
    interval OUT of the head (from ``kopfmotiv_end-1``) plus the whole fort zone, or -- for a
    DEGENERATE 0-1-note fort zone -- KM+fort concatenated (from 0) so the model still varies
    with the subject instead of collapsing. Pure; asserts the pair covers its declared zones.
    Shared by the builder and the seatability pre-check (A007)."""
    k: int = pair.zones.kopfmotiv_end
    f: int = pair.zones.fortspinnung_end
    assert f >= 2, (
        f"fortspinnung_end={f}: the km+fort span carries no interval; a spin model "
        f"needs at least 2 notes. Widen the subject generator's fortspinnung zone."
    )
    levels: list[int] = pair.subject_pitch_levels
    durations: list = pair.subject_durations
    assert len(levels) >= f and len(durations) >= f, (
        f"subject pair too short for its fortspinnung_end={f}: pitch_levels={len(levels)}, "
        f"durations={len(durations)}. The pair's parallel arrays must each cover the zone."
    )
    lo: int = (k - 1) if (f - k) >= 2 else 0
    seg_levels: list[int] = levels[lo:f]
    seg_durations: tuple = tuple(durations[lo:f])
    assert len(seg_levels) >= 2, (
        f"spin model has {len(seg_levels)} note(s) from [{lo}:{f}]; needs >= 2 (one "
        f"interval). Widen the subject generator's fortspinnung zone."
    )
    intervals: tuple[int, ...] = tuple(
        seg_levels[i + 1] - seg_levels[i] for i in range(len(seg_levels) - 1)
    )
    assert len(seg_durations) == len(intervals) + 1, (
        f"spin model shape mismatch: {len(seg_durations)} durations vs {len(intervals)} "
        f"intervals (GestureCell requires durations == intervals + 1)."
    )
    return intervals, seg_durations


def spin_model_seats(pair: GeneratedSubjectPair) -> bool:
    """True iff the pair's fort-zone spin-model reach fits the WHEEL sanity budget
    (``_SPIN_MODEL_REACH_CAP``). The NON-throwing pre-check the fortspinnung draw consults to
    re-select a seatable subject BEFORE ``spin_model_from_subject_pair`` would assert -- the
    spin-model analogue of ``kopfmotiv_seats`` (#0164; ~10-20% of seeds over-reach the WHEEL)."""
    intervals, _ = _spin_model_segment(pair)
    return _reach(intervals) <= _SPIN_MODEL_REACH_CAP


def spin_model_from_subject_pair(pair: GeneratedSubjectPair) -> GestureCell:
    """The generated subject's FORTSPINNUNG zone as the WHEEL's spin model (design 4.1):
    a variable-length ``GestureCell`` -- the joining interval OUT of the head plus the whole
    fort zone (``_spin_model_segment``), so the first wheel note threads out of the head and
    the length varies with the subject (no fixed tiny incipit). Pure and deterministic.

    Rejects at source (no fallback) a model wider than the spun-seat reach budget, with a
    fix-naming message; the fortspinnung draw pre-screens with ``spin_model_seats`` so a
    seatable subject is chosen before this assert is reached (#0164)."""
    intervals, seg_durations = _spin_model_segment(pair)
    reach: int = _reach(intervals)
    assert reach <= _SPIN_MODEL_REACH_CAP, (
        f"fort-zone spin-model reach {reach} diatonic steps exceeds the sanity budget "
        f"{_SPIN_MODEL_REACH_CAP} (~two octaves); such a span is a corrupt pitch-level array, "
        f"not a spinnable contour. Check the subject generator's fortspinnung zone / interval "
        f"vocabulary. (The spun_thread renderer is compass-safe for any reach in budget via "
        f"the ladder clamp -- this cap is a defensive sanity bound, not a compass gate.)"
    )
    return GestureCell(intervals=intervals, durations=seg_durations)
