"""The dialogue peer counter-line: sustain + the parallel veto (operator ear 2026-07-15).

The peer note SUSTAINS to its next onset (was capped at an 8th), so the calm/syncopated rhythm
patterns breathe as crotchets / dotted crotchets instead of gappy 8ths-with-rests. Sustaining
creates intervening common offsets the checker sees, so every peer candidate is parallel-vetoed by
the checker's OWN D013 authority (find_pair_parallels) -- the single source of truth every other
generator uses (L017), NOT a hand-rolled attack-sampled copy (the root cause of the earlier leak,
finding 0163). Positive: sustained durations + the no-parallel invariant. Negative: the veto
rejects a paralleling candidate (falsifier -- without the authority check it returns the parallel).
"""
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.domain import Note
from figuration.figuration_spun_peer import peer_onsets_in_bar, spin_bar_peer
from figuration.figuration_spun_vertical import _first_parallel_free


def _pm(p: int) -> int:
    return 60 + p


def _run_peer(fig_raw, fig_is_upper, base_pos, bar_start, bar_end):
    onsets = peer_onsets_in_bar(bar_start=bar_start, bar_end=bar_end)
    notes, _ = spin_bar_peer(
        fig_notes=fig_raw, peer_base_pos=base_pos, fig_is_upper=fig_is_upper, peer_onsets=onsets,
        bar_end=bar_end, metre=(4, 4), inst_low=0, inst_high=127, prev_pos=None, pos_midi=_pm)
    return notes


def _const_fig(bar_start, bar_end, midi):
    n = int((bar_end - bar_start) / Fraction(1, 16))
    return [(bar_start + i * Fraction(1, 16), Fraction(1, 16), midi, 1) for i in range(n)]


# --- Change C: the sustain gives the calm/syncopated patterns their natural note values ---

def check_calm_bar_sustains_as_crotchets():
    # bar index 1 -> the calm (0,2,4,6) pattern: four quarter-spaced onsets must SUSTAIN as crotchets
    # (0.25), not the former gappy 8th-then-rest (operator ear: "crotchets too short, too much breath").
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(1), Fraction(2), 80),
                                               True, -5, Fraction(1), Fraction(2))]
    assert durs == [Fraction(1, 4)] * 4, f"the calm bar must flow as crotchets, got {durs}"


def check_syncopated_bar_breathes_as_dotted_crotchets():
    # bar index 3 -> the syncopated (0,3,4,7) pattern breathes as dotted-crotchet / 8th values.
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(3), Fraction(4), 80),
                                               True, -5, Fraction(3), Fraction(4))]
    assert durs == [Fraction(3, 8), Fraction(1, 8), Fraction(3, 8), Fraction(1, 8)], \
        f"the syncopated bar must breathe as dotted crotchets, got {durs}"


def check_running_bar_stays_eighths():
    # bar index 0 -> the running (0..7) pattern is unchanged: each note holds only to the next 8th.
    durs = [d for (_o, d, _m, _g) in _run_peer(_const_fig(Fraction(0), Fraction(1), 80),
                                               True, -5, Fraction(0), Fraction(1))]
    assert durs == [Fraction(1, 8)] * 8, f"the running bar must stay 8ths, got {durs}"


# --- The root-cause fix: the peer consults the shared D013 authority, so it never parallels ---

def _no_parallel(fig_raw, notes):
    fig_objs = [Note(pitch=m, onset=o, duration=d, voice=0, degree=0) for o, d, m, _g in fig_raw]
    peer_objs = [Note(pitch=m, onset=o, duration=d, voice=1, degree=0) for o, d, m, _g in notes]
    return not find_pair_parallels(fig_objs, peer_objs, 0, 1)


def check_peer_never_parallels_a_moving_figure_below():
    # bass-led (the leak class): a MOVING figure sounds BELOW the sustaining peer. Whatever the peer
    # picks, the shared authority must find ZERO parallel -- the generator uses the same check.
    fig = [(Fraction(i, 16), Fraction(1, 16), 48 + (i % 6), 1) for i in range(16)]  # low, moving
    notes = _run_peer(fig, fig_is_upper=False, base_pos=12, bar_start=Fraction(0), bar_end=Fraction(1))
    assert _no_parallel(fig, notes), "a sustained peer over a moving low figure must not parallel it"


def check_peer_never_parallels_a_moving_figure_above():
    # soprano-led: a MOVING figure above the sustaining peer -- same invariant.
    fig = [(Fraction(1) + Fraction(i, 16), Fraction(1, 16), 84 - (i % 6), 1) for i in range(16)]
    notes = _run_peer(fig, fig_is_upper=True, base_pos=-8, bar_start=Fraction(1), bar_end=Fraction(2))
    assert _no_parallel(fig, notes), "a sustained peer under a moving high figure must not parallel it"


def check_first_parallel_free_rejects_a_paralleling_candidate():
    # negative / falsifier: the peer sustains D5 (74) over a figure whose last 16th before the attack
    # is G3 (55) -> F3 (53). Landing on C5 (72) is a parallel 12th (fifth); _first_parallel_free must
    # skip it for the safe A4 (69). Deleting the find_pair_parallels veto would return 72.
    fig = [Note(pitch=60, onset=Fraction(0), duration=Fraction(1, 16), voice=0, degree=0),
           Note(pitch=55, onset=Fraction(1, 16), duration=Fraction(1, 16), voice=0, degree=0),
           Note(pitch=53, onset=Fraction(1, 8), duration=Fraction(1, 16), voice=0, degree=0)]
    prev = [(Fraction(0), Fraction(1, 8), 74, 1)]                  # peer D5 sustained to 1/8
    pos = _first_parallel_free(ranked=[72, 69], onset=Fraction(1, 8), dur=Fraction(1, 16),
                               prev_notes=prev, fig_objs=fig, pos_midi=lambda p: p)
    assert pos == 69, "must reject the paralleling C5 (72) for the safe A4 (69)"
