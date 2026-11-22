"""Check a chord observation or an independently constructed cadence."""
from collections import Counter
from fractions import Fraction

from analysis.grammar_audit.audit_cadence import cadence_attacks
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_types import Claim, Score, Verdict, parse_time


def _voicing(score: Score, claim: Claim, start: Fraction, stop: Fraction,
             found: Verdict) -> Verdict:
    attacks, pedals = cadence_attacks(claim.data)
    actual = tuple(note.attack for note in score.notes if start <= note.attack.at < stop)
    if Counter(attacks) != Counter(actual):
        return Verdict(claim.name, False, frozenset(), f"cadence voicing differs at {start}")
    for pedal in pedals:
        matching = tuple(note for note in score.notes if note.attack == pedal.attack)
        if len(matching) != 1 or matching[0].end != pedal.end:
            return Verdict(claim.name, False, frozenset(), f"pedal extent differs at {pedal.attack.at}")
        if matching[0].release_doubt:
            return Verdict(claim.name, False, frozenset(), f"pedal release is doubtful at {pedal.attack.at}",
                           source_insufficient=True)
    supported = attacks + tuple(pedal.attack for pedal in pedals)
    if found.evidence != frozenset(supported):
        return Verdict(claim.name, False, frozenset(), f"cadence leaves undeclared sounding notes at {start}")
    return found._replace(target=supported, detail=f"{found.detail}; {len(supported)} constructed attacks")


def verify_sonority(score: Score, claim: Claim) -> Verdict:
    window = claim.data["window"]
    assert isinstance(window, list) and len(window) == 2, f"{claim.name}: invalid sonority window"
    start, stop = map(parse_time, window)
    assert 0 <= start < stop, f"{claim.name}: invalid sonority window"
    pcs = claim.data["pitch_classes"]
    assert isinstance(pcs, list) and pcs and all(type(pc) is int and 0 <= pc < OCTAVE for pc in pcs), pcs
    notes = frozenset(note.attack for note in score.notes if start <= note.attack.at < stop
                      or note.attack.at < start < note.end and not note.release_doubt)
    actual = {attack.pitch % OCTAVE for attack in notes}
    if actual != set(pcs):
        uncertain = {note.attack.pitch % OCTAVE for note in score.notes
                     if note.release_doubt and note.attack.at < start < note.end}
        missing = set(pcs) - actual
        source = actual <= set(pcs) and bool(missing) and missing <= uncertain
        return Verdict(claim.name, False, frozenset(), f"expected pitch classes {pcs}; observed {sorted(actual)}",
                       source_insufficient=source)
    found = Verdict(claim.name, True, notes, f"pitch classes {sorted(actual)} at {start} through {stop}")
    return _voicing(score, claim, start, stop, found) if "voicing" in claim.data else found
