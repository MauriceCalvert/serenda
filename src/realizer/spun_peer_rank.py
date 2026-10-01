"""The moving PEER's candidates and their ORDER at one onset: the ranking half of the dialogue's counter-line
(spun_peer keeps its onsets, its per-onset context and its state's start and advance).

Split out of spun_peer (M008; docs/Tier3_Design/figure_memory.md S6). ``peer_candidates`` is the hard filters -- the
register band about the seat, the compass, the peer's own side of the figure, the raised-pc exclusion -- and
``ranked_peer_positions`` orders them under the peer's ranker state (``PeerState``). Neither vetoes a parallel: that
is the shared D013 authority's (`spun_vertical.parallel_veto`), applied after, in the ranked order, by fill 2's walk
(`planner.spun_line_families`).

Determinism (A005): pure functions of the onset and the state; no RNG.
"""
from dataclasses import dataclass

from common.constants import DIATONIC_DEGREE_COUNT
from realizer.spun_peer_change import change_rank
from realizer.spun_request import SpunOnset
from realizer.spun_vertical import _consonance_rank, clears_the_figure, on_own_side

# The peer counter-line PREFERS to move at most a 6th (5 diatonic steps) per onset, so it steps/
# arpeggiates instead of leaping octaves between chord tones. Since #0278 it is a RANKED near-tier,
# not a hard window: candidates within a 6th of the previous note sort FIRST and are chosen exactly
# as before whenever one is parallel-free, but when EVERY near candidate would add a D013 parallel
# the ranking falls through to the wider register band (`_PEER_BAND`) instead of emitting the
# parallel -- a wider leap is a lesser fault than a parallel perfect, and it is what keeps
# the D013 veto's candidate set from emptying (the illegal fallback #0278).
_PEER_MAX_STEP: int = 5
# The peer stays within an octave of its register SEAT (base_pos), so it cannot drift into
# the deep bass following a long descending sequence -- which would leap at the next phase
# seam. It voice-leads from its previous note but is pulled back toward its register target.
_PEER_BAND: int = 7
# A weak onset's real line move, in diatonic steps: a second or a third.
_MELODIC_STEPS: range = range(1, 3)


@dataclass(frozen=True)
class PeerState:
    """The peer's ranker state at an onset: its previous position (None at a span start, where it ranks from its
    seat), its own previous direction (0 at every window's start), and the window's quality tones it has still to
    state (``want``: the slot's mandatory 7th / dim or aug 5th the figure did not sound, less what the peer has)."""
    prev_pos: int | None
    prev_dir: int
    want: frozenset[int]


def peer_candidates(onset: SpunOnset) -> list[int]:
    """Every diatonic position in the peer's whole register band (`_PEER_BAND`, an octave either
    side of the seat, #0278 -- not a 6th of the previous note), on the peer's own side of the
    figure and in compass. A to-be-raised
    chromatic (an applied dominant's leading tone) is excluded (the drone/peer exclusion). The
    near-a-6th preference is a ranked tier in the order, so the wider band is only the fallback
    tail the veto walks onto. Falls back to the seat when the band is wholly
    off-side/out-of-compass: a one-candidate set."""
    window = onset.window
    seat = window.seat
    cands: list[int] = []
    for pos in range(seat.base_pos - _PEER_BAND, seat.base_pos + _PEER_BAND + 1):
        m: int = seat.pos_midi(pos)
        if m < seat.compass[0] or m > seat.compass[1] or not on_own_side(
                midi=m, clear_midi=window.clear_midi, fig_is_upper=window.runner_above):
            continue
        if m % 12 in window.chord.raised_pcs:  # lawcheck: L028 m % 12 reduces a MIDI note to its pitch class
            continue
        cands.append(pos)
    return cands or [seat.base_pos]


def ranked_peer_positions(onset: SpunOnset, state: PeerState) -> list[int]:
    """The moving PEER voice's candidate positions, ranked by MUSICAL preference (best first) --
    but WITHOUT parallel avoidance, which the walk delegates to the shared D013 authority
    (find_pair_parallels), not a hand-rolled copy (L017: one parallel detector for the whole
    project). Candidates are `peer_candidates`, on the peer's own side
    of the figure so the lines never cross (L004).

    Ranking differs by metric weight. On a STRONG beat the note must be a consonance against the
    figure (a strong-beat clash is a real dissonance), so consonance dominates. On a WEAK 8th,
    voice-leading dominates and consonance is only a tiebreak -- a stepwise PASSING TONE between two
    consonances is admitted (idiomatic). Among equal moves the peer prefers CONTRARY motion to the
    figure then actually moving. A005: pure function of the grid.

    On either beat a note a SEMITONE off a figure note that sounds while it sounds (``rub_pcs``,
    `spun_vertical.semitone_rub_pcs`: struck with it, or struck UNDER it while it is held) ranks below
    every note that is not -- under the safety keys, over the scripted window (S1.0 C30). ``fig_midi``
    is only the figure note at the attack, so a figure note struck under a held peer note was never
    read; the window, ranked over the line, then held the peer in a lane the figure's inner strand
    stepped across, and it rubbed on almost every beat (prelude_arch Bb/1021 on the register plan: 42
    struck minor 2nds and 9ths, 29 before the lane). The passing tone this admits is a consonance's
    neighbour, never a semitone against the figure. The pinned root and a change onset keep their
    own keys.

    **On the PINNED onset -- the bar-starting window's first, when the peer is the plan's root
    voice -- it states the chord's ROOT IN ITS OWN REGISTER** -- the functional bass, added
    2026-08-05 (campaign section 5.15); ``states_root`` is that pin, resolved once by the window's
    builder and read here, never re-derived from a register name (#0381, D011). This ranking had no
    root term at all, so the bass took whichever chord tone voice-led most smoothly and the
    engine's harmony was heard permanently inverted: the lowest sounding voice stated the planned
    root on 1.7% of bars, which is Bob's blind "functional support is absent throughout, which is
    why no interior arrival is audible".

    Two keys, in this order, and the second exists because the first alone spawned a fault. `root`
    sits UNDER the two safety keys (a consonant strong beat, clear of the figure) and over the
    melodic tie-breaks, so it can never buy a bass note by admitting a strong-beat clash. `seat`
    then picks WHICH octave of that root: the one nearest `base_pos`, the bass's own seat for this
    bar. Ranking roots by distance to the PREVIOUS note instead let the line climb to whichever
    octave voice-led most cheaply and stay there -- the right pitch class in the wrong register,
    measured at 4.1% -> 23.9% of bars sitting at G3 or above. Both apply to the PINNED onset
    ONLY, leaving the rest of the bar the free counter-line it was.

    ``prev_dir`` is the peer's OWN previous direction, and it is what makes that free counter-line
    a LINE. Everywhere the root branch does not reach, every objective here was local to one onset
    and ``step`` was MINIMISED, with ``prev`` itself a candidate: a strong beat whose previous note
    is consonant and clear took step 0, the weak 8th stepped one away (``melodic`` prefers a real
    2nd), and the next strong beat minimised straight back onto the note it just left. The result
    was a forced two-pitch alternation -- B-C-B-C, F-E-F-E -- which a blind read of the 2026-08-05
    inventions audition called "not a companion, a pitched metronome".

    It is deliberately a TIE-BREAK, ranked under the metric primary and under ``clear``, so it can
    never make a strong beat dissonant or push the peer onto the figure. And it is deliberately
    ABSENT from the downbeat-bass branch above: stating the root is a harmonic obligation, not a
    melodic preference, and a line that wants to keep travelling must not be able to pull the bass
    off its root. The two terms therefore never compete -- the downbeat belongs to the harmony, the
    rest of the bar to the line. Runaway is bounded by the existing ``_PEER_BAND`` window, and the
    term is scoped WITHIN the window (``spun_peer.peer_start`` restarts it), so no cross-window
    direction is threaded and the first onset of each window keeps its free choice.

    ``change_pcs`` (non-empty only for the first onset of a chord window that starts INSIDE the bar, the
    half-bar clock) makes that onset a LINE onset onto the new chord, not a second downbeat: no root
    obligation, no melodic tritone, a tone of the window's chord reached by a second or a third
    (`spun_peer_change.change_rank`; prelude_break_plan.md S5.3 B3 refit (f)). Empty everywhere else, so
    every other onset ranks byte-identically."""
    prev: int = state.prev_pos if state.prev_pos is not None else onset.window.seat.base_pos
    return sorted(peer_candidates(onset), key=lambda pos: _peer_key(pos=pos, onset=onset, state=state, prev=prev))


def _peer_key(*, pos: int, onset: SpunOnset, state: PeerState, prev: int) -> tuple[int, ...]:
    """Candidate *pos*'s sort key (``ranked_peer_positions``)."""
    window = onset.window
    base_pos, midi = window.seat.base_pos, window.seat.pos_midi(pos)
    cons: int = _consonance_rank(onset.fig_midi - midi)   # 0 imperfect, 1 perfect, 2 dissonant, against the figure
    step: int = abs(pos - prev)
    move: int = (pos > prev) - (pos < prev)
    # The near-a-6th window is a TIER, ranked ahead of everything, so the candidates the old
    # hard window admitted sort first and are chosen byte-for-byte as before whenever one is
    # parallel-free; the wider band (`_PEER_MAX_STEP < step <= _PEER_BAND`) is reached only when
    # every near candidate parallels (#0278). It is the OUTERMOST key precisely so widening the
    # band never changes a near choice -- it only appends a fallback tail.
    tier: int = 0 if step <= _PEER_MAX_STEP else 1
    contrary: int = 0 if (onset.fig_dir != 0 and move == -onset.fig_dir) else 1
    root: int = 0 if (pos - base_pos) % DIATONIC_DEGREE_COUNT == 0 else 1  # lawcheck: L028 diatonic-octave residue: a root is any 7-position octave of the seat
    # State a mandatory quality tone (a 7th or dim/aug 5th) the figure did not reach this window: `want` is the
    # still-unstated set, ranked UNDER the metric safety and OVER the melodic line, mirroring the downbeat root.
    # `want` is EMPTY on a triad, so the term is a constant 1 and the sort is byte-identical there.
    states_want: int = 0 if (midi % 12) in state.want else 1  # lawcheck: L028 midi -> pitch class
    # Clear of the figure's window EXTREME by the ruled gap, not merely above/below it (#0264): every peer note
    # sustains to the next peer onset, so a peer just past the extreme is the sustained collision the ear rejected.
    clear: int = 0 if clears_the_figure(
        midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above) else 1
    # Seam APPROACH (#0333 Part 2): on the FINAL onset of a hand-over bar, lean toward the next bar's PLANNED figure
    # entry. Raw distance, ranked under the safety+obligation keys; 0 (unset) is a constant, so the sort is
    # byte-identical there.
    approach: int = abs(midi - onset.approach) if onset.approach is not None else 0
    # In the SCRIPTED register window (register_authority_specs.md S13.7): a RANKED preference, not a hard bound --
    # the parallel veto, applied after, still walks OUT of it (#0278). Every spun window is laned since S1.1a.
    in_window: int = 0 if window.seat.lane[0] <= midi <= window.seat.lane[1] else 1
    rub: int = 1 if midi % 12 in onset.rub_pcs else 0  # lawcheck: L028 midi -> pitch class
    if onset.states_root:   # the plan pinned this onset's root to THIS voice (the functional bass)
        # `seat` before `step`, and NO `persist`: the root NEAREST THE REGISTER SEAT, never the one nearest the
        # previous note (2026-08-05: 4.1% -> 23.9% of bars at G3 or above); ROOT ABOVE TIER (#0329 sub-case 2).
        return (cons, clear, root, tier, approach, abs(pos - base_pos), step, contrary)
    # Continue the peer's OWN line before minimising the interval: a reversal back onto the
    # note just left is what the old key preferred, and it is the two-pitch metronome.
    persist: int = 0 if (state.prev_dir != 0 and move == state.prev_dir) else 1
    if onset.change_pcs:   # a chord change inside the bar: a line onset onto the new chord (B3 refit)
        return change_rank(pos=pos, prev=prev, pos_midi=window.seat.pos_midi, chord_pcs=onset.change_pcs, cons=cons,
                           clear=clear, tier=tier, in_window=in_window, states_want=states_want,
                           approach=approach, persist=persist, contrary=contrary)
    if onset.strong:
        return (tier, cons, clear, rub, in_window, states_want, approach, persist, step, contrary)  # consonant + clear, no rub, then in-window, then the quality tone, seam, line
    melodic: int = 0 if step in _MELODIC_STEPS else 1           # weak 8th: prefer a real 2nd/3rd step
    return (tier, melodic, clear, rub, in_window, states_want, approach, persist, step, cons, contrary)
