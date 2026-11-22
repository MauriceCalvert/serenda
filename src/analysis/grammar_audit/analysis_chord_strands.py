"""Bind the tones of a rooted sonority when individual strands enter in order."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, Note, Score
from theory.chord_spelling import QUALITY_TEMPLATES, quality_pcs

_MAX_LAG = Fraction(1, 8)
_TRIADS = tuple(tuple(tuple(sorted(quality_pcs(root_pc=root, quality=name)))
                       for name, steps in QUALITY_TEMPLATES if len(steps) == 3)
                 for root in range(OCTAVE))


def _strands(target: Note, bass: Note, upper: Note) -> SpanProof | None:
    anchor, emit, completion = bass.attack, target.attack, upper.attack
    pcs = frozenset(event.pitch % OCTAVE for event in (anchor, emit, completion))
    if len(pcs) != 3 or anchor.pitch >= min(emit.pitch, completion.pitch) or anchor.part == emit.part:
        return None
    if completion.at - emit.at not in SPACINGS or min(target.end, bass.end) <= completion.at:
        return None
    for chord in _TRIADS[anchor.pitch % OCTAVE]:
        if pcs != frozenset(chord):
            continue
        missing = next(pc for pc in chord if pc not in (anchor.pitch % OCTAVE, completion.pitch % OCTAVE))
        prediction = Attack(emit.part, anchor.at, emit.pitch // OCTAVE * OCTAVE + missing)
        assert prediction == emit, "spread sonority differs from its source"
        return SpanProof("overlapping chord strands", (prediction,), (anchor, completion))
    return None


def chord_strands(score: Score, parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    known = {event for part in parts for proof in part.proof for event in proof.attacks}
    notes_at: dict[Fraction, list[Note]] = defaultdict(list)
    for note in score.notes:
        if note.attack in known and not note.release_doubt:
            notes_at[note.attack.at].append(note)
    positions = tuple(notes_at)
    result: list[SpanProof] = []
    for note in score.notes:
        at = note.attack.at
        if note.attack in known or note.release_doubt or at not in notes_at:
            continue
        bass = min(notes_at[at], key=lambda sounding: sounding.attack.pitch)
        window = positions[bisect_right(positions, at):bisect_right(positions, at + _MAX_LAG)]
        proof = next((candidate for time in window for upper in notes_at[time]
                      if (candidate := _strands(note, bass, upper)) is not None), None)
        if proof is not None:
            result.append(proof)
    return tuple(result)
