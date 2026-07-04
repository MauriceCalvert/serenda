"""Countersubject ``ModelContribution`` blocks (Wave 4b).

These are the 7 CS-specific contributors relocated out of
``solve_pitch_sequence`` so that the solver's body is countersubject-AGNOSTIC.
Each ``emit`` is a VERBATIM move of its former inline block in ``solver.py`` --
same ``model.*`` call sequence, same var-creation order, same objective-append
ordinal -- so the built CP-SAT model is byte-identical (the model-snapshot
golden is the proof instrument).

This module imports ONLY the leaf ``solver_seam`` (for the shared
``SolverContext``/``BuildState``/``FixedVoice``/``ABORT`` and the
parallel-perfect helper) plus the leaf ``harmony``/``metre``/``sg_constants``
modules. It NEVER imports ``solver`` or ``countersubject`` -- ``solver``
imports these contributors and references them in its ordered
``_CONTRIBUTORS`` list, so importing ``solver`` back here would close an import
cycle. The cycle is broken by the seam (see ``solver_seam`` module docstring).

List-index (emission-order) positions in ``solver._CONTRIBUTORS``:
  idx 1  ``_SuspensionReification``      (#0092 keep-live, writes rep_bool)
  idx 2  ``_StrongBeatConsonanceGate``   (core-seeded, reads rep_bool, may abort)
  idx 11 ``_ParallelPerfectAvoidance``
  idx 12 ``_StrettoCompatibility``
  idx 22 ``_ContraryMotionObj``
  idx 23 ``_StrongBeatDissonanceObj``    (#0036 / #0092 keep-live)
  idx 24 ``_SuspensionRewardObj``        (#0037 / #0092 keep-live, reads rep_bool)

idx 1 + idx 2 are inseparable co-producers (``susp_cons_`` is born inside
idx 2, gated on idx 1's ``rep_bool``); they relocate together but stay two
list entries.
"""

# Facade (Wave 4b, M008 split). The 7 CS contributors are re-exported here
# so ``solver`` keeps importing them from ``subject_generator.cs_contributions``
# unchanged. Cohesive groups live in the sibling modules imported below:
#   cs_contributions_suspension  -- idx 1/2/24 (the suspension co-producers)
#   cs_contributions_parallel    -- idx 11/12/22 (parallel/stretto/contrary)
#   cs_contributions_dissonance  -- idx 23 (strong-beat dissonance price)

from subject_generator.cs_contributions_suspension import (
    _StrongBeatConsonanceGate,
    _SuspensionReification,
    _SuspensionRewardObj,
)
from subject_generator.cs_contributions_parallel import (
    _ContraryMotionObj,
    _ParallelPerfectAvoidance,
    _StrettoCompatibility,
)
from subject_generator.cs_contributions_dissonance import (
    _StrongBeatDissonanceObj,
)
