"""Falsifiable tests for the chord scorer and chord-in-key semantics (Tier 2, T2 / E007).

Each check ships a reject fixture. The scorer side carries the section 5.6/5.7 defects as its
inline rejects: the unweighted profile, the dyad that reaches a triad's score, the root tie
resolved by iteration order, the per-window quality alternation.
"""
from __future__ import annotations

from corpus.tools.canonical.interpret_chords import (best_quality, call_root, function,
                                                     inversion, score)


def check_score_weighs_duration_and_caps_a_dyad() -> None:
    """Element 2 + 3: mass is duration, and precision x recall keeps a dyad under a triad."""
    assert score({0: 1.0, 4: 1.0, 7: 1.0}, 0, "major") == 1.0
    # a sixteenth passing tone against three chord-tone quarters barely dents the score...
    heavy = score({0: 0.25, 4: 0.25, 7: 0.25, 2: 0.0625}, 0, "major")
    assert 0.9 < heavy < 1.0
    # reject: the retired scorer weighed every note equally -- unweighted, the same passing
    # tone costs four times as much mass share.
    flat = score({0: 1.0, 4: 1.0, 7: 1.0, 2: 1.0}, 0, "major")
    assert flat < heavy
    # reject: a dyad cannot reach 1.0 against a triad (unweighted recall caps it at 2/3).
    assert abs(score({0: 1.0, 7: 1.0}, 0, "major") - 2 / 3) < 1e-9


def check_call_root_reports_a_tie_instead_of_resolving_it() -> None:
    """Element 6: a root tie is evidence for withholding, never an argmax accident."""
    clear = call_root({0: 1.0, 7: 1.0})              # a bare fifth states its root
    assert clear is not None and clear.root_pc == 0 and clear.score > clear.rival + 0.1
    # reject: a bare third is genuinely root-ambiguous ({C,E} fits C major AND A minor at
    # exactly 2/3) -- the retired scorer resolved this by template iteration order.
    tied = call_root({0: 1.0, 4: 1.0})
    assert tied is not None and abs(tied.score - tied.rival) < 1e-9
    # reject: no profile, no root.
    assert call_root({}) is None


def check_quality_is_decided_once_over_a_run() -> None:
    """Element 4: the section 5.7 first simulation read bar 2 of BWV 846/1 as
    `D dom7 / D minor7 / D dom7 / D minor7` -- a same-root tie broken per window by template
    order. That simulation is the reject fixture, kept here as the beat profiles it produced."""
    third_absent = {2: 0.25, 9: 0.125, 0: 0.125}     # {D,A,C}: dom7 and minor7 tie at 0.75
    assert score(third_absent, 2, "dom7") == score(third_absent, 2, "minor7")
    # ...so the run decides over its MERGED profile, where the third (F) sounds somewhere:
    merged = {2: 0.5, 5: 0.25, 9: 0.25, 0: 0.25}
    quality, fit, tied = best_quality(merged, 2)
    assert (quality, tied) == ("minor7", False) and fit == 1.0
    # reject: a run that never states a third is genuinely under-determined -- the winner
    # falls to declared template order and the tie is COUNTED, never hidden.
    quality, fit, tied = best_quality({0: 1.0, 7: 1.0}, 0)
    assert tied and quality == "major" and abs(fit - 2 / 3) < 1e-9


def check_function_in_local_key() -> None:
    # C major (tonic pc 0): G major = dominant, D minor = predominant, A minor = tonic.
    assert function(7, "major", 0, "major") == "dominant"
    assert function(11, "diminished", 0, "major") == "dominant"   # vii-dim, has LT
    assert function(2, "minor", 0, "major") == "predominant"
    assert function(9, "minor", 0, "major") == "tonic"
    assert function(0, "major", 0, "major") == "tonic"


def check_dominant_label_requires_leading_tone() -> None:
    # the faithfulness rule: a chord labelled dominant contains the local leading tone.
    lt = (0 - 1) % 12                                   # B = leading tone of C
    for root, qual in ((7, "major"), (11, "diminished")):
        assert function(root, qual, 0, "major") == "dominant"
        from corpus.tools.canonical.interpret_chords import _TEMPLATES
        template = dict(_TEMPLATES)[qual]
        pcs = {(p + root) % 12 for p in template}
        assert lt in pcs, (root, qual, pcs)
    # falsifier: a minor triad on scale-degree 5 has no leading tone -> NOT dominant.
    assert function(7, "minor", 0, "major") == "other"
    # minor key: the raised-7 vii-dim IS dominant; the natural subtonic dim is NOT.
    assert function(11, "diminished", 0, "minor") == "dominant"      # B-dim in C minor
    assert function(10, "diminished", 0, "minor") != "dominant"      # Bb-dim: no LT


def check_inversion_from_bass() -> None:
    assert inversion(0, 0) == 0 and inversion(0, 4) == 1
    assert inversion(0, 7) == 2 and inversion(0, 10) == 3
