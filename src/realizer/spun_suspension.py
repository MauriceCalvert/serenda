"""The spun_suspension figuration family: the spun cell over a slow support that leans into a
SUSPENSION at each bar's downbeat -- harmonic enrichment (elaboration_rhetoric.md #2, the suspension
the "primary engine of beat-level tension").

Over a plain descending-fifths / modulating skeleton a competent baroque hand adds the ACHE of a
prepared suspension: a voice held from the previous (consonant) chord is momentarily DISSONANT against
the new chord on the downbeat, then resolves DOWN by step to a chord tone; each resolution prepares
the next -- a 7-6 / 4-3 chain (corpus: BWV860 bars 11-13, BWV889). Because the harmonic rhythm is one
chord per bar, a held tone only turns dissonant ACROSS a barline, so the suspension lives at the
downbeat and uses the threaded previous support pitch as its preparation. On the harpsichord (no true
sustain) the prep is RE-STRUCK on the beat -- the idiomatic realisation -- which the dissonance
checker credits as an accented dissonance resolving down by step (piece_checker_dissonance).

This is the sustaining-texture enrichment: it enriches the spun_gesture (melody+accompaniment) spans,
NOT the running parallel/dialogue textures (a suspension needs a voice with something to hold). When
the held pitch would not be dissonant, or cannot resolve to a chord tone, the bar falls back to the
plain held support (no forced fallback dissonance, L021). Shares the whole spin engine with the other
spun families (A007); only the second voice differs, and fill 2 takes its window step as a FIXED layer
(`planner.spun_line_families`; docs/Tier3_Design/figure_memory.md S4.3). Deterministic (A005).

Under a phrase breath (stage BR.1, the BR design's S5.4) its strikes are the breath's role table over its own, read
inside this window step at source (`realizer.spun_suspension_breath`): a held family, it lands on its own last strike
at or before the landing and holds it to the release; it never leans at a breath onset, and its ranked positions
there are kept to the role.
"""
from collections.abc import Sequence
from fractions import Fraction

from common.constants import DIATONIC_DEGREE_COUNT
from common.domain_line_plan import RawNote
from register.skeleton import PosMidi
from realizer.spun_breath import RoleTable
from realizer.spun_cell import _SUPPORT_OFFSETS
from realizer.spun_request import SpunOnset, SpunWindow, unstated_quality
from checker.piece_checker_parallels import is_parallel_perfect_pair
from realizer.spun_support import HeldState, _ranked_support_positions
from realizer.spun_suspension_breath import suspension_onset, suspension_positions, suspension_roles
from realizer.spun_vertical import (
    _consonance_rank,
    _fig_sounding,
    _first_parallel_free,
    clears_the_figure,
    veto_lines,
)

# A dissonance rank of 2 is a true dissonance (a 2nd/4th/7th/tritone) -- the only interval a real
# suspension leans on; a 6th/3rd (rank 0) or an octave/5th (rank 1) is no ache. The resolution must
# land on a chord tone that is NOT a dissonance (rank 0/1) so the lean truly releases.
_DISSONANT: int = 2


def _is_chord_tone(*, pos: int, base_pos: int) -> bool:
    """True if *pos* is a chord tone (root/third/fifth) of the bar's chord seated at *base_pos* --
    the same root/third/fifth offsets the support voice draws from, any octave."""
    return (pos - base_pos) % 7 in _SUPPORT_OFFSETS  # lawcheck: L028 diatonic-octave residue


def _resolution_planes_a_parallel(
    *, suspended: "tuple[list[RawNote], int]", fig_notes: Sequence[RawNote],
) -> bool:
    """True if the suspension's RESOLUTION planes a D013 parallel against the figure. The support
    moves lean -> resolution at the resolution onset; the figure moves across the same onset from
    the note that ends there (the last one before it) to the note that sounds at it. Read through
    the one parallel detector (L017), never a local rule -- the plain-support path checks the same
    thing via ``_first_parallel_free``; the suspension owed it too."""
    lean, res = suspended[0][0], suspended[0][1]
    prev_m, res_m, res_onset = lean[2], res[2], res[0]
    fig_to: int = _fig_sounding(fig_notes=fig_notes, onset=res_onset)
    before: list[RawNote] = [n for n in fig_notes if n[0] < res_onset]
    if not before:
        return False
    fig_from: int = max(before, key=lambda n: n[0])[2]
    return is_parallel_perfect_pair(prev_m, fig_from, res_m, fig_to)


def _suspension(
    *, onset: Fraction, end: Fraction, prev: int, fig_midi: int, base_pos: int,
    fig_is_upper: bool, clear_midi: int, inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> "tuple[list[RawNote], int] | None":
    """A prepared suspension on this downbeat, or None to fall back to a plain support. The held
    previous pitch *prev* leans as a DISSONANCE against *fig_midi* and resolves DOWN one diatonic step
    to a chord tone: prep (prev, re-struck) for the first half of the span, resolution for the second.
    None unless prev CLEARS the figure's bar extreme by the ruled gap, is truly dissonant, and its
    downward step is an in-compass chord tone that releases the dissonance.

    The clearance is a FILTER here rather than a ranking (#0264), and that is the honest shape: the
    suspended pitch is CARRIED from the previous bar, so there is no candidate set to re-rank -- the
    only choice is whether to lean on it at all. A suspension is a dissonance in interval CLASS, which
    an octave and a second satisfies as well as a second does; sitting inside the figure's own churn
    is not what makes it ache, it is what makes it inaudible. Declining leaves the plain support path,
    which ranks for the same clearance."""
    prev_m: int = pos_midi(prev)
    if prev_m < inst_low or prev_m > inst_high:
        return None
    if not clears_the_figure(midi=prev_m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
        return None
    if _consonance_rank(fig_midi - prev_m) != _DISSONANT:
        return None                                       # not a real ache -> plain support
    res: int = prev - 1                                   # resolve DOWN one diatonic step
    res_m: int = pos_midi(res)
    if not _is_chord_tone(pos=res, base_pos=base_pos):
        return None
    if res_m < inst_low or res_m > inst_high:
        return None
    if not clears_the_figure(midi=res_m, clear_midi=clear_midi, fig_is_upper=fig_is_upper):
        return None
    if _consonance_rank(fig_midi - res_m) == _DISSONANT:
        return None                                       # the resolution must release the dissonance
    half: Fraction = (end - onset) / 2                    # lean, then release at the beat's midpoint
    return (
        # (x % 7) + 1 is a diatonic position read as the RawNote's own 1-based degree.
        [(onset, half, prev_m, (prev % 7) + 1),  # lawcheck: L028 position -> degree
         (onset + half, end - onset - half, res_m, (res % 7) + 1)],  # lawcheck: L028 ditto
        res,
    )


def _leaned(*, onset: SpunOnset, prev: int) -> "tuple[list[RawNote], int] | None":
    """The suspension at *onset* from the carried position *prev* (`_suspension`), or None where it does not fire --
    or where its RESOLUTION would plane a parallel: the resolution MOVES the support down a step (the lean only
    re-strikes a held pitch), and if the figure descends WITH it into a perfect, the resolution planes a parallel the
    plain-support path would have vetoed. Decline to that parallel-checked path (C/17 b18: bass A2->G2 under soprano
    A5->G5). Routed through the ONE D013 detector (L017)."""
    window, seat = onset.window, onset.window.seat
    suspended = _suspension(
        onset=onset.onset, end=onset.end, prev=prev, fig_midi=onset.fig_midi, base_pos=seat.base_pos,
        fig_is_upper=window.runner_above, clear_midi=window.clear_midi, inst_low=seat.compass[0],
        inst_high=seat.compass[1], pos_midi=seat.pos_midi)
    if suspended is None or _resolution_planes_a_parallel(suspended=suspended, fig_notes=window.runner_notes):
        return None
    return suspended


def spin_bar_suspension(window: SpunWindow, state: HeldState) -> tuple[list[RawNote], HeldState]:
    """One chord window's support voice, leaning into a suspension at the window's start: the threaded previous
    pitch is re-struck as an accented dissonance against the figure and resolves down by step, else a plain
    parallel-vetoed held chord tone (exactly the held support's order and its strikes, `window_strikes`). The
    window's raised pcs keep the plain held support off the applied-dominant leading tone (`support_candidates`; the
    suspension path itself needs it not -- it re-strikes a carried pitch and resolves one step, so it neither leaps
    nor chooses a new chord tone). The window's first strike states the PLAN's pinned root (#0381) on a PLAIN start:
    a suspension owns that onset when it fires (the first strike with a carried pitch), but a suspension span's first
    window has no carried pitch, falls through, and owes the root like any held support.

    The window's two tails (`prev_runner` / `prev_second`) seed the D013 detector, so the PLAIN-support path cannot
    plane into a parallel across the bar line -- where every live parallel_perfect of finding 0177 sits. The
    suspension path needs no seeding: it RE-STRIKES the carried pitch, so the support does not move at the boundary
    and D013 (which requires both voices to move) cannot fire there.

    The suspension keeps ONE window step (figure_memory.md S6), (window, state) -> (notes, state): its lean makes its
    onsets pitch-dependent (S4.2), so it is no per-onset walk. A held voice, it carries no peer's rhythm
    (`SpunWindow.peer` None, asserted per family, S6)."""
    assert window.peer is None, (
        f"window {window.key}: the suspension support was handed the moving peer's rhythm ({window.peer}) -- only the "
        f"dialogue binds one (spun_dialogue.peer_window), so this window was built for another family")
    table: RoleTable = suspension_roles(window=window)
    pos_midi: PosMidi = window.seat.pos_midi
    fig_objs, seed = veto_lines(window=window, seeded=True)
    notes: list[RawNote] = []
    prev: "int | None" = state.prev_pos
    # The mandatory quality tones (a dim/aug 5th or 7th) the FIGURE did not sound this window: the held
    # support completes a diminished/altered chord the two moving voices left stated only in root +
    # third (#0329 sub-case 3; `spun_request.unstated_quality`, the one home). Shrinks as the support states them,
    # so a tone is grabbed once.
    want: set[int] = set(unstated_quality(window))
    for j in range(len(table.onsets)):
        here, role = suspension_onset(table=table, window=window, j=j)
        suspended = _leaned(onset=here, prev=prev) if (j == 0 and prev is not None and role is None) else None
        if suspended is not None:
            notes.extend(suspended[0])
            prev = suspended[1]
            continue
        pos: int = _first_parallel_free(
            ranked=suspension_positions(onset=here, role=role, prev_pos=prev, ranked=_ranked_support_positions(
                onset=here, prev_pos=prev, want=frozenset(want))), onset=here.onset,
            dur=here.end - here.onset, prev_notes=notes, fig_objs=fig_objs, pos_midi=pos_midi, seed_objs=seed)
        notes.append((here.onset, here.end - here.onset, pos_midi(pos), (pos % DIATONIC_DEGREE_COUNT) + 1))
        want.discard(pos_midi(pos) % 12)   # a quality tone now stated -- do not chase it again
        prev = pos
    assert prev is not None, "a spun-suspension window has no strong beat to support"
    return notes, HeldState(prev_pos=prev)
