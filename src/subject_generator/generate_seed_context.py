"""The per-seed shared state the candidate cascade reads.

``_SeedContext`` is split into its own module so both the seed setup
(``generate_seed_setup``, which builds it) and the candidate cascade
(``generate_candidate_cascade`` / ``generate_candidate_assembly``, which read
it) can import it without a circular dependency (M008 split of
``subject_generator.generate``). It carries no monkeypatched module state.
"""

import random
from dataclasses import dataclass
from fractions import Fraction

from subject_generator.objective import KopfmotivCandidate
from subject_generator.solver import ObjectiveWeights


@dataclass(frozen=True)
class _SeedContext:
    """Per-seed setup the candidate loop reads (Phase 0-3 shared state).

    Frozen: every field is an immutable binding. `rng` is the one mutable
    object reference -- the shared `random.Random` threaded through the
    continuation search, the CS solves and the codetta draw; the loop and
    its helpers advance it in place, so it is carried by reference, not
    snapshotted. Holding the reference does not mutate the context.
    """
    rng: random.Random
    bl: Fraction
    total_dur: Fraction
    harmonic_slots: list[str]
    objective_weights: ObjectiveWeights
    closing_degrees: frozenset[int]
    max_leap_diatonic: int
    kopfmotiv_candidates: list[KopfmotivCandidate]
    clamp_span: bool
