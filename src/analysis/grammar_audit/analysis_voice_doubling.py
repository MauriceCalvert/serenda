"""Bind unison and octave doublings across actuators, including staggered attacks."""
from collections import defaultdict, deque
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score

_MAX_LAG = Fraction(1, 8)
_MAX_OCTAVES = 2


def _doubling(earlier: Note, later: Note, known: set[Attack]) -> SpanProof | None:
    one, other = earlier.attack, later.attack
    if one.part == other.part or (one in known) == (other in known):
        return None
    if abs(one.pitch - other.pitch) > _MAX_OCTAVES * OCTAVE:
        return None
    lag = other.at - one.at
    if lag and (lag not in SPACINGS or earlier.release_doubt or earlier.end <= other.at):
        return None
    anchor, target = (one, other) if one in known else (other, one)
    octaves = (target.pitch - anchor.pitch) // OCTAVE
    prediction = Attack(target.part, anchor.at + (lag if anchor == one else -lag), anchor.pitch + octaves * OCTAVE)
    assert prediction == target, "doubling differs from its source"
    kind = "staggered doubling" if lag else "actuator doubling"
    return SpanProof(kind, (prediction,), (anchor,))


def voice_doublings(score: Score, parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    known = {event for part in parts for proof in part.proof for event in proof.attacks}
    recent: dict[int, deque[Note]] = defaultdict(deque)
    result: dict[SpanProof, None] = {}
    for arriving in score.notes:
        at = arriving.attack.at
        choices = recent[arriving.attack.pitch % OCTAVE]
        while choices and choices[0].attack.at < at - _MAX_LAG:
            choices.popleft()
        for earlier in choices:
            if (proof := _doubling(earlier, arriving, known)) is not None:
                result[proof] = None
        choices.append(arriving)
    return tuple(result)
