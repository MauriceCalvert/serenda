"""Proof and source limitations must produce distinct whole-movement verdicts."""
from fractions import Fraction

from analysis.grammar_audit.audit_derivation import derive
from analysis.grammar_audit.audit_manifest import Material, Plan
from analysis.grammar_audit.audit_recurrent_figures import recurrent_figures
from analysis.grammar_audit.audit_types import Attack, Claim, MetreChange, Movement, Note, Score, Section, Window
from analysis.grammar_audit.audit_verdicts import OUTCOMES, classify, confirmed_gaps
from analysis.grammar_audit.audit_witness import verify

_CELL_STEP = Fraction(1, 8)


def _score(pitches: tuple[int, ...], *, metre: int | None = 4,
           changes: tuple[MetreChange, ...] = ()) -> Score:
    movement = Movement(1, "BWV", "fixture", 1, "fixture.mid", "fixture", 0, 480, metre, 4)
    notes = tuple(Note(Attack(1, index * _CELL_STEP, pitch),
                       (index + 1) * _CELL_STEP, False, 1) for index, pitch in enumerate(pitches))
    return Score(movement, notes, changes)


def _plan(score: Score, claim: Claim) -> Plan:
    span = Section("fixture", Fraction(0), Fraction(1))
    return Plan(score.movement.key, score.movement.sha256, (span,), (claim,))


def check_complete_derivation_requires_a_declared_form_and_passing_claims() -> None:
    score = _score((60, 62, 64, 65))
    claim = Claim("C", "sonority", {"window": [0, "1/8"], "pitch_classes": [0]})
    notes = (verify(score, claim),)
    plan = _plan(score, claim)
    derivation = derive(score, plan, notes)
    assert derivation.covered == 4
    assert classify(score, plan, notes, derivation, (), stale=False)[0] == OUTCOMES[0]
    assert classify(score, None, notes, derivation, (), stale=False)[0] == OUTCOMES[3]
    wrong = verify(score, claim._replace(data={"window": [0, "1/8"], "pitch_classes": [1]}))
    assert classify(score, plan, (wrong,), derivation, (), stale=False)[0] == OUTCOMES[3]


def check_named_material_and_generated_target_are_separate() -> None:
    score = _score((60, 63, 62, 67, 72, 75, 74, 79))
    claim = Claim("echo", "transpose", {"source": [1, 0, "1/2"], "target": [1, "1/2", 1], "shift": 12})
    verdict = verify(score, claim)
    assert verdict.matched
    plan = _plan(score, claim)
    assert derive(score, plan, (verdict,)).covered == 0
    named = Material("model", Window(1, Fraction(0), Fraction(1, 2)))
    bound = derive(score, plan._replace(material=(named,)), (verdict,))
    assert bound.covered == 8
    assert bound.operations == {"material:model": 1, "reuse:echo": 1}


def check_metre_gap_requires_attacks_in_both_metric_spans() -> None:
    change = MetreChange(Fraction(1, 4), 3, 8)
    score = _score((60, 62, 64, 65), changes=(change,))
    gaps = confirmed_gaps(score)
    assert len(gaps) == 1
    assert gaps[0].before_attack.pitch == 62 and gaps[0].after_attack.pitch == 64
    assert classify(score, None, (), derive(score, None, ()), gaps, stale=False)[0] == OUTCOMES[1]
    assert not confirmed_gaps(score, admitted=(change,))
    wrong_clock = confirmed_gaps(score, admitted=(change._replace(denominator=4),))
    assert len(wrong_clock) == 1 and "no matching change" in wrong_clock[0].rule
    after_music = _score((60, 62, 64, 65), changes=(change._replace(at=Fraction(1)),))
    assert not confirmed_gaps(after_music)
    repeated = _score((60, 62, 64, 65), changes=(change._replace(numerator=4, denominator=4),))
    assert not confirmed_gaps(repeated)


def check_first_known_signature_is_source_evidence_and_not_a_gap() -> None:
    change = MetreChange(Fraction(1, 4), 3, 8)
    score = _score((60, 62, 64, 65), metre=None, changes=(change,))
    gaps = confirmed_gaps(score)
    assert not gaps
    assert classify(score, None, (), derive(score, None, ()), gaps, stale=False)[0] == OUTCOMES[2]


def check_residual_is_reported_when_vocab_cannot_fit_an_attack() -> None:
    score = _score((60, 61, 69, 63))
    derivation = derive(score, None, ())
    assert derivation.covered == 0
    assert derivation.first_residual == Attack(1, Fraction(0), 60)
    assert classify(score, None, (), derivation, (), stale=False)[0] == OUTCOMES[3]


def check_recurrence_needs_independent_timings_and_exact_transposition() -> None:
    fragment = (60, 63, 65, 63, 62, 67)
    image = tuple(pitch + 7 for pitch in fragment)
    expression = recurrent_figures(_score(fragment + image))
    assert tuple(step.operation for step in expression) == ("recurrent figure model", "recurrent figure image")
    assert not recurrent_figures(_score(fragment + image[:-1] + (68,)))
    assert not recurrent_figures(_score((60, 62, 64, 65, 67, 69, 71)))


def check_voiced_cadence_constructs_a_roll_and_refuses_the_wrong_spread() -> None:
    score = _score((60, 64, 67, 72))
    claim = Claim("roll", "sonority", {"window": [0, "1/2"], "pitch_classes": [0, 4, 7],
                                        "arrival": 0, "pedal_class": 0,
                                        "voicing": [[1, 60, 1, 0, 0], [1, 64, 3, "1/8", "1/8"]]})
    good = verify(score, claim)
    assert good.matched and len(good.target) == 4
    wrong = claim._replace(data={**claim.data, "voicing": [[1, 60, 1, 0, 0], [1, 64, 3, "1/8", "1/16"]]})
    assert not verify(score, wrong).matched
    assert derive(score, _plan(score, claim), (good,)).covered == 4
