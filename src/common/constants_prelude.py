"""Normative WTC-prelude arch geometry -- the single source of truth (L002).

The fixed bar budgets and harmonic-station patterns of the 846-family prelude arch
(HEAD -> SPIN -> GATHER(dominant) -> GATHER(tonic) -> cadence). These carry
NORMATIVE force (they define the arch's proportions and its tonic-withheld spin),
so per L002 they live here in common, imported by ``composition_model.prelude_arch``
rather than inlined -- one definition, never a magic number duplicated at the phase
budgets.
"""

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
STATIONS_SPIN: tuple[int, ...] = (4, 7, 3, 6, 2)     # SPIN/SWAP: descending fifths, tonic withheld

# The shortest BODY the arch can cover: every phase at its floor. DERIVED, never authored --
# `planner.formal_planner` reads it for this Form's minimum bar geometry, and a number typed
# there would be a second, drifting statement of the four budgets above (L002).
ARCH_MIN_BODY_BARS: int = HEAD_BARS + MIN_SPIN_BARS + DOMINANT_PEDAL_BARS + TONIC_PEDAL_BARS
