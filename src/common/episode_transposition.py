"""How far an episode repetition is transposed: the ONE statement every transposing site reads.

An episode moves its line two ways (W6 section 3.1):

  * `transposition_interval` per REPETITION -- a key-crossing episode's drift toward its target
    key (0 on a same-key gap);
  * `sequence_step` per UNIT -- a same-key `D.sequence` panel repeating its model, one bar (or a
    statement's own bars, when it is longer) at a time. Statements inside one unit share its
    transposition: the model is the unit, not the statement.

Bach's sequence line follows its root step per bar (`tools/research/probe_sequence_line_step.py`: -1 moves
-1, +1 moves +1), and at the folded fifth (+/-3) it alternates with the octave complement (+3 / -4)
to hold its register, so a falling-fifths sequence descends a step every two bars. The rep frame,
the cross-rep boundary and the checker's exchange recovery all read `rep_transposition`, so the
plan, the render and the attestation cannot disagree about where a repetition sits.
"""
from __future__ import annotations

from fractions import Fraction
from math import ceil

from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.domain_plan import EpisodeSpec

# The folded fifth: the one root step whose line alternates with its octave complement.
_FOLDED_FIFTH: int = 3


def sequence_offset(*, step: int, unit: int) -> int:
    """The line's cumulative diatonic offset at `unit` of a sequence stepping `step` per unit.

    A step of 1 or 2 moves the line by it every unit. A folded fifth takes, each unit, whichever
    of the step and its octave complement leaves the cumulative offset nearer 0 -- for +3 that is
    0, 3, -1, 2, -2, 1: the even units descend by a step."""
    assert unit >= 0, f"a sequence unit index is never negative, got {unit}"
    assert abs(step) <= _FOLDED_FIFTH, (
        f"a sequence step is a FOLDED diatonic step in [-3, 3], got {step}")
    if abs(step) < _FOLDED_FIFTH:
        return step * unit
    complement: int = step - DIATONIC_DEGREE_COUNT * (1 if step > 0 else -1)
    offset: int = 0
    for _ in range(unit):
        near: int = offset + step
        far: int = offset + complement
        offset = near if abs(near) < abs(far) else far
    return offset


def unit_bars(*, statement_span: Fraction, bar_length: Fraction) -> int:
    """How many bars one unit of a sequence spans: one bar, or a statement's own bars when a
    single statement is longer than a bar (it is transposed whole)."""
    assert statement_span > 0 and bar_length > 0, (
        f"a statement span ({statement_span}) and a bar ({bar_length}) are positive")
    return max(1, ceil(statement_span / bar_length))


def _folded(steps: int) -> int:
    """A diatonic distance folded to the nearest octave-equivalent in [-3, 3]."""
    folded: int = steps % DIATONIC_DEGREE_COUNT
    return folded - DIATONIC_DEGREE_COUNT if folded > _FOLDED_FIFTH else folded


def model_offset(*, spec: EpisodeSpec, half_bar: int) -> int:
    """How far the MODEL's root at `half_bar` of its unit lies from the model's first root, folded:
    the line follows its own chord change inside the unit (W6 section 3.3), so a unit's two halves
    are the statement on two roots -- never the same half-bar said twice at one pitch."""
    model: tuple[int, ...] = spec.harmonic_progression
    assert 0 <= half_bar < len(model), (
        f"half-bar {half_bar} of a unit is outside the episode's progression {model}")
    return _folded(model[half_bar] - model[0])


def rep_transposition(
    *, spec: EpisodeSpec, rep: int, onset: Fraction, statement_span: Fraction,
    bar_length: Fraction,
) -> int:
    """The diatonic transposition of the repetition `rep` opening at `onset` (whole notes from the
    piece's start): the key-crossing drift, the register shift, and -- on a sequence panel -- the
    offset of the unit it opens in plus its half-bar's place in the model (the line follows the
    model's roots, so the unit is the statement on each of the model's chords, moved as a whole)."""
    base: int = spec.transposition_interval * rep + spec.pl_offset
    if spec.sequence_step == 0:
        return base
    bar_index: int = int((onset - (spec.start_bar - 1) * bar_length) // bar_length)
    assert 0 <= bar_index < spec.bars, (
        f"repetition {rep} opens at {onset}, outside the episode's bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1}")
    per_unit: int = unit_bars(statement_span=statement_span, bar_length=bar_length)
    unit: int = bar_index // per_unit
    half_bar: int = int(
        (onset - (spec.start_bar - 1 + unit * per_unit) * bar_length) // (bar_length / 2))
    return (base + sequence_offset(step=spec.sequence_step, unit=unit)
            + model_offset(spec=spec, half_bar=half_bar))
