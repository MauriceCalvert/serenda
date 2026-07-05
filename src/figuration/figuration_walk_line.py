"""The non-stalling walking-bass line of the arpeggio figuration family.

The walk subsystem split out of figuration_renderer for M008 (module <=80 /
function <=30): the seam parallel predicate (``_walk_parallel``), the
per-onset candidate filter (``_first_legal_bass``), the bar anchor chooser
(``_bass_line_pos``), the whole-bar line generator (``_walk_bass_pitches``),
and the two figure-lookup helpers (``figure_at`` / ``figure_before``) the line
generator pairs each walk note against.

The definitions moved here verbatim from figuration_renderer; ``_walk_parallel``
and ``_first_legal_bass`` are re-imported by the original module so external
callers (gait / ground renderers, delegation and trading tests) resolve
unchanged. ``figure_at`` / ``figure_before`` were per-bar closures in the arpeggio
renderer; they are lifted here to module functions taking ``bar_fig`` explicitly,
byte-identical in body -- the renderer wraps them to preserve the callable it
passes to ``_walk_bass_pitches``.
"""

from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_INVERSION_OFFSETS,
    FIGURATION_BASS_ROOT_BIAS,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from checker.piece_checker import is_parallel_perfect_pair


def _bass_line_pos(
    root_base_pos: int,
    prev_bass_midi: int | None,
    seed_target_midi: int,
    floor_midi: int,
    ceil_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The bar's WALK anchor (prelude_full.md S2): the chord tone -- root, 3rd or
    5th, in any octave -- nearest the previous walk note, so the line walks by step
    (an alternating-inversion sequence line) instead of leaping with the root.
    Kept on the instrument and inside the walk's register window (floor_midi,
    ceil_midi) -- its side of the figure (no crossing, finding #0072); the first
    bar seeds from *seed_target_midi* (the walk's register target).

    The window is [floor_midi, ceil_midi): the figure sits on the other side of
    it, so confining the anchor here keeps voice 0 above voice 1 whichever leads."""
    target: int = (
        prev_bass_midi if prev_bass_midi is not None else seed_target_midi
    )
    best_pos: int | None = None
    best_dist: int | None = None
    for inv in FIGURATION_BASS_INVERSION_OFFSETS:
        for oct_shift in range(-2, 3):
            pos: int = root_base_pos + inv + 7 * oct_shift
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= ceil_midi or m < floor_midi:
                continue
            # Prefer the root: it only inverts when an inversion is closer than
            # the root by more than the bias (so the harmony keeps its bass).
            dist: int = abs(m - target) + (0 if inv == 0 else FIGURATION_BASS_ROOT_BIAS)
            if best_dist is None or dist < best_dist:
                best_dist, best_pos = dist, pos
    assert best_pos is not None, (
        f"no walk chord tone fits the register [{inst_low}, {inst_high}) "
        f"inside [{floor_midi}, {ceil_midi})"
    )
    return best_pos


def _walk_parallel(
    prev_bass: int, prev_fig: int, this_bass: int, this_fig: int,
) -> bool:
    """True if the bass moving prev_bass->this_bass under the figure moving
    prev_fig->this_fig is a parallel perfect (both same direction into the same
    perfect interval mod 12). The walking bass uses this to refuse a beat.

    Delegates to the checker's authority (#0087, A007/L017): the two verticals
    are (figure-over-bass) before and after the move, so the figure is the
    upper-voice argument and the bass the lower. There is exactly one MIDI
    parallel-perfect predicate in the codebase and it lives in piece_checker;
    this seam guard must agree with the checker that judges the result, by
    construction rather than by coincidence."""
    return is_parallel_perfect_pair(
        a1=prev_fig, b1=prev_bass, a2=this_fig, b2=this_bass,
    )


def _first_legal_bass(
    cands: list[int],
    prev_m: int,
    pf: int,
    tf: int,
    last: bool,
    close_midi: int,
    walk_low_midi: int,
    walk_high_midi: int,
    inst_low: int,
    inst_high: int,
    allow_repeat: bool,
    pos_midi,
) -> int | None:
    """The first candidate position that is on the instrument, inside the walk's
    register window [walk_low_midi, walk_high_midi) (its side of the figure -- no
    crossing, finding #0072), does not re-strike *prev_m* (unless *allow_repeat*
    -- the last-resort pass), forms no parallel perfect with the figure (D013),
    and -- at the bar's last onset -- is not a perfect interval from the figure's
    closing note (the imperfect-seam invariant). Returns None if every candidate
    is refused.

    The window [low, high) is the figure's spacing band on whichever side the
    walk sits: below the figure when the soprano leads, above it when the bass
    leads. The parallel and seam checks are interval-class predicates (mod 12),
    so they hold whichever line is on top -- the only thing the register role
    flips is the window."""
    for c in cands:
        m: int = pos_midi(c)
        if m < inst_low or m > inst_high or m >= walk_high_midi or m < walk_low_midi:
            continue
        if not allow_repeat and m == prev_m:
            continue
        if last and (close_midi - m) % 12 in PIECE_PERFECT_SEMITONE_CLASSES:
            continue
        if _walk_parallel(prev_m, pf, m, tf):
            continue
        return c
    return None


def figure_at(bar_fig: list[tuple[Fraction, Fraction, int, int]], when: Fraction) -> int:
    """The figure pitch sounding AT *when* -- the last figure onset <= *when*.

    Lifted verbatim from the arpeggio renderer's ``fig_at`` closure (its body is
    byte-identical; only the captured ``bar_fig`` became an explicit parameter)."""
    cur: int = bar_fig[0][2]
    for onset, _d, midi, _g in bar_fig:
        if onset > when:
            break
        cur = midi
    return cur


def figure_before(bar_fig: list[tuple[Fraction, Fraction, int, int]], when: Fraction) -> int:
    """The figure pitch sounding IMMEDIATELY before *when* -- the last
    figure onset STRICTLY less than *when* (the bar's first figure note if
    none precedes). This is the figure pitch the checker pairs against the
    walk note that the walk is SUSTAINING into *when*: the parallel guard
    must see the same prior vertical the checker does, or a parallel that
    forms while the figure attacks UNDER a sustained walk note slips past
    the guard and only the checker catches it (the #0023/#0028 sustain-leak
    class, now reachable on the bass-led walk whose sparser line sustains
    across several figure attacks, #0099). For a walk onset contiguous with
    a figure onset this equals figure_at(prev walk onset), so the soprano-led
    corpus is unaffected.

    Lifted verbatim from the arpeggio renderer's ``fig_before`` closure (its body
    is byte-identical; only the captured ``bar_fig`` became an explicit
    parameter)."""
    cur: int = bar_fig[0][2]
    for onset, _d, midi, _g in bar_fig:
        if onset >= when:
            break
        cur = midi
    return cur


def _walk_bass_pitches(
    onsets: list[Fraction],
    is_strong: list[bool],
    anchor_pos: int,
    next_anchor_pos: int,
    chord_root_pos: int,
    close_midi: int,
    fig_at,
    fig_before,
    walk_low_midi: int,
    walk_high_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """A NON-STALLING walking line pitch for each engine onset (finding #0073):
    the bar's rhythm comes from the partition engine; this lays the melodic line
    over it. The first onset takes the bar anchor; STRONG onsets take a chord
    tone (root/3rd/5th), WEAK onsets a passing step, the LAST onset the step
    approach to the next bar's anchor.

    The line NEVER re-strikes a pitch to fill time (the rejected stall): it
    always moves by step/neighbour, ranging the register as needed so a fast
    passage has somewhere to go. Equal pitches are refused first and only
    admitted as a last resort if every move is otherwise illegal. Parallel- and
    seam-cleanliness are enforced at source (_first_legal_bass), never repaired.

    The walk's register window [walk_low_midi, walk_high_midi) is its side of the
    figure -- below when the soprano leads, above when the bass leads (finding
    #0072). The candidate shapes are register-agnostic (octaves about the chord
    root, step neighbours about the previous note), so the same generator serves
    either side; only the window flips."""
    chord_offsets: tuple[int, ...] = (0, 2, 4)  # root, 3rd, 5th
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = pos_midi(next_anchor_pos)
    for k in range(1, n):
        prev: int = positions[-1]
        prev_m: int = pos_midi(prev)
        # The prior figure pitch the checker pairs against the walk note sustained
        # into onsets[k] is the figure note IMMEDIATELY before onsets[k], not the
        # one at the walk's previous onset (they differ only when the walk sustains
        # across intervening figure attacks -- the sustain-leak the guard must close
        # to agree with the checker, #0099). Contiguous walk/figure onsets make
        # this equal to fig_at(onsets[k-1]), so the soprano-led corpus is unchanged.
        pf: int = fig_before(onsets[k])
        tf: int = fig_at(onsets[k])
        last: bool = k == n - 1
        if last:
            cands: list[int] = sorted(
                {next_anchor_pos - 1, next_anchor_pos + 1, next_anchor_pos,
                 next_anchor_pos - 2, next_anchor_pos + 2},
                key=lambda p: abs(p - next_anchor_pos),
            )
        elif is_strong[k]:
            mid_target: float = (prev_m + nxt_m) / 2
            cands = sorted(
                {chord_root_pos + o + 7 * oc
                 for o in chord_offsets for oc in (-2, -1, 0, 1)},
                key=lambda p: abs(pos_midi(p) - mid_target),
            )
        else:
            # Weak onsets step from the previous note -- prev itself is excluded
            # so a passing tone always MOVES (the non-stalling rule).
            target_m: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - target_m),
            )
        chosen: int | None = _first_legal_bass(
            cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
            close_midi=close_midi, walk_low_midi=walk_low_midi,
            walk_high_midi=walk_high_midi, inst_low=inst_low,
            inst_high=inst_high, allow_repeat=False, pos_midi=pos_midi,
        )
        if chosen is None:
            chosen = _first_legal_bass(
                cands=cands, prev_m=prev_m, pf=pf, tf=tf, last=last,
                close_midi=close_midi, walk_low_midi=walk_low_midi,
                walk_high_midi=walk_high_midi, inst_low=inst_low,
                inst_high=inst_high, allow_repeat=True, pos_midi=pos_midi,
            )
        positions.append(chosen if chosen is not None else prev)
    return positions
