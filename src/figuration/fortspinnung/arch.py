"""The register arch -- the soprano's slow registral trajectory across a piece.

The figure's chord-tone ladder is centred on ``arch_anchor(i)``, a gentle rise
above the soprano centre. ``peak`` None gives the symmetric half-sine (the
pre-climax engine, byte-identical); ``peak`` set gives the directed climax
(prelude_refactor_plan.md fix B) -- a single apex at the dominant leg that
dissolves back to the base register across the lock. The height stays in
[0, 1] by construction, so the arch ONLY EVER RAISES the figure: the floor
``arch_anchor(i) - ladder_half`` never dips below its base, which is the
arch-monotonicity invariant the voicing spine relies on (S9.2). Pure and
deterministic (A005). Split from period.py so each stays within M008.
"""

import math

from figuration.fortspinnung.engine_library import RegisterProfile


def _arch_shape(i: int, steps: int, peak: int | None, plateau: int | None) -> float:
    """The arch's normalised height in [0, 1] at circle position ``i``.

    ``peak`` None: the symmetric half-sine peaking at the geometric midpoint.
    ``peak`` set: rise to a single apex at ``peak`` (the dominant leg), fall
    back to the base by ``plateau`` (default the last step), then hold the base
    flat -- the directed climax. Non-negative throughout, so the arch never
    lowers the figure below its base register."""
    if peak is None:
        return math.sin(math.pi * i / (steps - 1))
    if i <= peak:
        return math.sin(math.pi / 2 * i / peak) if peak > 0 else 1.0
    fall_end: int = (steps - 1) if plateau is None else plateau
    if i >= fall_end:
        return 0.0
    return math.sin(math.pi / 2 * (fall_end - i) / (fall_end - peak))


def arch_anchor(
    reg: RegisterProfile, i: int, steps: int, *,
    peak: int | None = None, plateau: int | None = None,
) -> int:
    """The register anchor for circle position ``i`` of ``steps``: a gentle
    arch of amplitude ``reg.arch`` above the soprano centre. ``peak``/``plateau``
    (default None) select the symmetric half-sine or the directed climax -- see
    ``_arch_shape``; both keep the anchor at or above ``soprano_anchor`` so the
    figure floor never dips below its base (the arch-monotonicity invariant)."""
    return reg.soprano_anchor + round(reg.arch * _arch_shape(i, steps, peak, plateau))


# The arch height past which the interior bass transfers down an octave. A single
# octave step (not a graded descent) is the operator-approved fix A v1.
_WIDEN_THRESHOLD: float = 0.5


def bass_widen_drop(i: int, steps: int, peak: int | None, plateau: int | None) -> int:
    """The interior bass's structural octave transfer at circle position ``i``
    (prelude_refactor_plan.md fix A): the WIDENING-climax analog of the soprano
    arch. Across the climax build (arch height >= ``_WIDEN_THRESHOLD``, before the
    lock ``plateau``) the bass drops one octave, so the span widens toward the
    dominant -- the soprano climbs, the bass descends to meet the doorstep pedal.
    Octave-quantised (pc-preserving). The lock (``i >= plateau``) keeps its own
    low dominant pedal and is never double-dropped; no climax (``peak`` None)
    gives 0 (byte-identical)."""
    if peak is None or (plateau is not None and i >= plateau):
        return 0
    return -12 if _arch_shape(i, steps, peak, plateau) >= _WIDEN_THRESHOLD else 0
