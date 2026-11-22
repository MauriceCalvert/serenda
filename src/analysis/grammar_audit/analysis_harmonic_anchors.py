"""Propose a missing connecting tone within an observed chord and register."""
from bisect import bisect_right

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, HarmonicWindow
from theory.chord_spelling import CORPUS_QUALITIES, quality_pcs


def _connect(left: Attack, centre: Attack, right: Attack, chord: frozenset[int]) -> SpanProof | None:
    if centre.at - left.at not in SPACINGS or right.at - centre.at not in SPACINGS:
        return None
    if left.pitch % OCTAVE not in chord and right.pitch % OCTAVE not in chord:
        return None
    low = max(left.pitch, right.pitch) - OCTAVE
    high = min(left.pitch, right.pitch) + OCTAVE
    options = tuple(Attack(centre.part, centre.at, pitch) for pitch in range(low, high + 1)
                    if 0 <= pitch < 128 and pitch % OCTAVE in chord)
    return (SpanProof("chord-tone connector", (centre,), (left, right))
            if centre in options else None)


def harmonic_connectors(lines: tuple[tuple[Attack, ...], ...], bindings: tuple[PartFit, ...],
                        windows: tuple[HarmonicWindow, ...]) -> tuple[SpanProof, ...]:
    known = {event for part in bindings for proof in part.proof for event in proof.attacks}
    anchors = tuple(window.start for window in windows)
    result: list[SpanProof] = []
    for line in lines:
        for left, centre, right in zip(line, line[1:], line[2:]):
            if centre in known or left not in known or right not in known:
                continue
            index = bisect_right(anchors, centre.at) - 1
            if index < 0:
                continue
            harmony = windows[index]
            if not centre.at < harmony.stop or harmony.quality not in CORPUS_QUALITIES:
                continue
            pcs = quality_pcs(root_pc=harmony.root_pc, quality=harmony.quality)
            if (proof := _connect(left, centre, right, pcs)) is not None:
                result.append(proof)
    return tuple(result)
