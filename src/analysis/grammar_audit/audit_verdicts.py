"""Exclusive movement verdicts and evidence for missing metrical context."""
from bisect import bisect_left
from fractions import Fraction
from typing import Literal, NamedTuple

from analysis.grammar_audit.audit_derivation import Derivation
from analysis.grammar_audit.audit_manifest import Plan
from analysis.grammar_audit.audit_types import MetreChange, Note, Score
from analysis.grammar_audit.audit_witness import Verdict

Outcome = Literal["verified", "confirmed grammar gap", "insufficient source evidence",
                  "unresolved within the analysis bounds"]
OUTCOMES: tuple[Outcome, ...] = ("verified", "confirmed grammar gap", "insufficient source evidence",
                                "unresolved within the analysis bounds")


class ScorePosition(NamedTuple):
    bar: int | None
    at: str
    part: int
    pitch: int


class GrammarGap(NamedTuple):
    requirement: str
    rule: str
    at: str
    before_signature: tuple[int, int]
    after_signature: tuple[int, int]
    before_attack: ScorePosition
    after_attack: ScorePosition


def _position(note: Note) -> ScorePosition:
    return ScorePosition(note.bar, str(note.attack.at), note.attack.part, note.attack.pitch)


def confirmed_gaps(score: Score, *, admitted: tuple[MetreChange, ...] | None = None) -> tuple[GrammarGap, ...]:
    covered = frozenset(admitted or ())
    rule = ("the profile binds one metre at the root" if admitted is None else
            "the bound metre map has no matching change at the recorded time")
    previous = score.movement.numerator, score.movement.denominator
    start = Fraction(0)
    notes = score.notes
    times = tuple(note.attack.at for note in notes)
    gaps: list[GrammarGap] = []
    for index, change in enumerate(score.metre_changes):
        current = change.numerator, change.denominator
        boundary = bisect_left(times, change.at)
        next_change = score.metre_changes[index + 1:index + 2]
        has_music = (0 < boundary < len(notes) and start <= times[boundary - 1]
                     and (not next_change or times[boundary] < next_change[0].at))
        if (change.at > 0 and change not in covered and has_music and previous[0] is not None and previous[1] is not None
                and current != previous):
            gaps.append(GrammarGap("local-metre-rebinding", rule,
                                   str(change.at), (previous[0], previous[1]), current,
                                   _position(notes[boundary - 1]), _position(notes[boundary])))
        previous, start = current, change.at
    return tuple(gaps)


def classify(score: Score, plan: Plan | None, claims: tuple[Verdict, ...],
             derivation: Derivation, gaps: tuple[GrammarGap, ...], *, stale: bool,
             attestation: bool | None = None) -> tuple[Outcome, str]:
    if gaps:
        return "confirmed grammar gap", "a recorded metre change has sounded music on both sides"
    initial = score.movement.numerator, score.movement.denominator
    if any(claim.source_insufficient for claim in claims):
        return "insufficient source evidence", "a declared relationship needs a trustworthy MIDI release"
    if not score.notes or None in initial or stale:
        return "insufficient source evidence", "missing attacks, initial metre, or the bound source encoding"
    if any(note.attack.at < 0 for note in score.notes):
        return "insufficient source evidence", "attacks precede the canonical movement origin"
    legacy_witness = (attestation is None and plan and plan.sections and derivation.first_residual is None)
    if (attestation is True or legacy_witness) and all(claim.matched for claim in claims):
        return "verified", "constructive attack partition and all declared movement relationships pass"
    if derivation.first_residual is not None:
        return "unresolved within the analysis bounds", "the bounded vocabulary did not derive every attack"
    return "unresolved within the analysis bounds", "full movement relationships lack a passing witness"
