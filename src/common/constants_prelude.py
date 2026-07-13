"""Normative WTC-prelude arch geometry -- the single source of truth (L002).

The fixed bar budgets and harmonic-station patterns of the 846-family prelude arch
(HEAD -> SPIN -> GATHER(dominant) -> GATHER(tonic) -> cadence). These carry
NORMATIVE force (they define the arch's proportions and its tonic-withheld spin),
so per L002 they live here in common, imported by BOTH the shipped
``composition_model.prelude_arch`` and the ``baroque_grammar`` deploy path -- never
duplicated across those files. The byte-equality regression test
(deploy spans == _phase_spans) then guards ONE definition, not two copies.
"""

HEAD_BARS: int = 4                          # STATE / HEAD: the tonic-prolongation span
DOMINANT_PEDAL_BARS: int = 3                 # GATHER(dominant): the tension pedal (3-then-2)
TONIC_PEDAL_BARS: int = 2                    # GATHER(tonic): the resolution pedal
MIN_SPIN_BARS: int = 4                       # the spin needs room to travel + carrier-swap
STATIONS_HEAD: tuple[int, ...] = (1, 2, 5, 1)        # HEAD progression: tonic prolongation I-ii-V-I
STATIONS_SPIN: tuple[int, ...] = (4, 7, 3, 6, 2)     # SPIN/SWAP: descending fifths, tonic withheld
