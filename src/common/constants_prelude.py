"""Normative WTC-prelude arch geometry -- the single source of truth (L002).

The fixed bar budgets and harmonic-station patterns of the 846-family prelude arch
(HEAD -> SPIN -> GATHER(dominant) -> GATHER(tonic) -> cadence). These carry
NORMATIVE force (they define the arch's proportions and its tonic-withheld spin),
so per L002 they live here in common, imported by ``composition_model.prelude_arch``
rather than inlined -- one definition, never a magic number duplicated at the phase
budgets.
"""

from common.constants_figuration import DESCENDING_FIFTHS_DEGREE_CYCLE

HEAD_BARS: int = 4                          # STATE / HEAD: the tonic-prolongation span
DOMINANT_PEDAL_BARS: int = 3                 # GATHER(dominant): the tension pedal (3-then-2)
TONIC_PEDAL_BARS: int = 2                    # GATHER(tonic): the resolution pedal
MIN_SPIN_BARS: int = 4                       # the spin needs room to travel + carrier-swap
# The carrier-swap PERIOD: the SPIN figure trades hands about every this-many bars, alternating
# soprano-led / bass-led, instead of a single swap at the spin's midpoint. Operator-eartuned
# (2026-08-19, the same class as the 3-then-2 pedal ruling): the lone midpoint swap fell ~13 bars
# in and the ear wanted the hand-trade "a bit more often, earlier". The spin is split into
# round(spin_bars / this) near-equal segments (>= 2, so it always trades hands at least once).
SPIN_SWAP_BARS: int = 3
STATIONS_HEAD: tuple[int, ...] = (1, 2, 5, 1)        # HEAD progression: tonic prolongation I-ii-V-I
# SPIN/SWAP: descending fifths, tonic withheld -- the full circle with its tonic ends dropped.
# DERIVED, not a literal: one descending-fifths primitive (finding 0305); the derivation is
# gated equal to the old literal (4, 7, 3, 6, 2) by check_descending_fifths_circle_derivations.
STATIONS_SPIN: tuple[int, ...] = DESCENDING_FIFTHS_DEGREE_CYCLE[1:-1]
# The CHANGING harmony the upper voice arpeggiates over a HELD pedal, so the pedal does not read as
# one static block and its arpeggio peaks do not fixate on one top note (operator ear 2026-08-19).
# Both are declared pedal-point devices (like the SPIN circle above), THREE-or-more chords so no top
# note recurs across the span, and both keep the held pedal a CHORD TONE of every chord, so the pedal
# stays consonant and the harmony checker is clean.
#   * GATHER (over the held DOMINANT): the dominant triad ARPEGGIATED across the span -- I(6/4) ->
#     iii -> V, whose per-bar arpeggio PEAKS spell G-B-D (the fifth of each chord), an ascending line
#     that builds to V and resolves to the tonic pedal (V -> I). The pedal is the 5th of I, the 3rd
#     of iii, the root of V.
#   * PEDAL (over the held TONIC): the plagal neighbour -- the tonic I with its subdominant IV(6/4).
#     Starts on I, so the dominant pedal's V resolves INTO it (V -> I). Pedal = root of I, 5th of IV.
STATIONS_GATHER: tuple[int, ...] = (1, 3, 5)         # dominant pedal: I(6/4)-iii-V, peaks G-B-D, ends on V
STATIONS_PEDAL: tuple[int, ...] = (1, 4)             # tonic pedal:    I -> IV(6/4), starts on I

# The shortest BODY the arch can cover: every phase at its floor. DERIVED, never authored --
# `planner.formal_planner` reads it for this Form's minimum bar geometry, and a number typed
# there would be a second, drifting statement of the four budgets above (L002).
ARCH_MIN_BODY_BARS: int = HEAD_BARS + MIN_SPIN_BARS + DOMINANT_PEDAL_BARS + TONIC_PEDAL_BARS
