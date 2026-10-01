"""The moving peer at a chord change INSIDE the bar: a line onset, not a second downbeat
(prelude_break_plan.md S5.3 *B3 refit*, design (f)).

The half-bar clock gives a split bar two chord windows, and the peer was called on each as if it were a
bar, so the second window's first onset ranked as a DOWNBEAT and took the root obligation (#0329): at
preludes3's 47 halves the lower voice sounded the root 41 times and the peer leapt a tritone into two.
Bach does not. Measured over the
preludes slice (the lower voice under a running upper voice at a half-bar change, 138 bars; swap dialogue
106): it sounds the root in 0.32 (0.28) against 0.46 (0.49) at the downbeat, the third, seventh or fifth
the rest of the time; it arrives by a step or a third in 0.73 (0.69); by a tritone never (0 of 106 moves).
The upper voice over a running bass does the same (a chord tone 0.98, never a tritone in 41 moves).

So the change onset ranks: no melodic tritone; the consonance and clearance keys (a strong-beat clash, a
collision with the figure); a tone of the window's chord; the near tier; a second or a third over a repeat
or a wider move; then the line's own keys. The attack itself stays (the window start is always struck).

Determinism (A005): a pure ranking key; no RNG.
"""
from register.skeleton import PosMidi

# A melodic augmented fourth / diminished fifth, in semitones.
_TRITONE: int = 6
_OCTAVE: int = 12
# A real line move in diatonic steps: a second (1) or a third (2) -- not a repeat (0), not a leap.
_LINE_MOVES: tuple[int, ...] = (1, 2)


def change_rank(
    *, pos: int, prev: int, pos_midi: PosMidi, chord_pcs: frozenset[int], cons: int, clear: int,
    tier: int, in_window: int, states_want: int, approach: int, persist: int, contrary: int,
) -> tuple[int, ...]:
    """The sort key of candidate *pos* for the peer's first onset in a chord window that starts inside
    the bar (module docstring). The other terms are `spun_peer_rank.ranked_peer_positions`'s own."""
    leap: int = abs(pos_midi(pos) - pos_midi(prev))
    tritone: int = 1 if leap % _OCTAVE == _TRITONE else 0  # lawcheck: L028 a semitone interval folded to its pitch-class size, one unit
    chord: int = 0 if pos_midi(pos) % _OCTAVE in chord_pcs else 1  # lawcheck: L028 midi -> pitch class
    step: int = abs(pos - prev)
    moves: int = 0 if step in _LINE_MOVES else 1
    return (tritone, cons, clear, chord, tier, in_window, states_want, approach, moves, persist, step,
            contrary)
