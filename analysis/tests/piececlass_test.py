"""Falsifiable tests for T6 classification heuristics (spec T6 / S3, E007)."""
from __future__ import annotations

from analysis.interpret.piececlass import (Features, classify_form, classify_idiom,
                                           classify_texture)


def _feat(**kw) -> Features:
    base = dict(occasion=None, n_voices=2, bal_act=0.9, bal_v=2, ans_v=1, dur_dom=0.5,
                ndens=20.0, icad=0, home_return=True, entries_all=True, has_answer=True,
                arp=0.0, scale=0.0, walk=0.0, leap=0.0, n_fig=50)
    base.update(kw)
    return Features(**base)


def check_texture_imitative_needs_balance() -> None:
    assert classify_texture(_feat(bal_act=0.9, bal_v=2, ans_v=1))[0] == "imitative"
    # reject: an unbalanced melody+bass with an answer is NOT imitative (the bal_act gate,
    # since the T5 answer detector over-fires).
    assert classify_texture(_feat(bal_act=0.4, bal_v=1, ans_v=1, icad=1))[0] == "homophonic"


def check_texture_fortspinnung_is_positive_test() -> None:
    assert classify_texture(_feat(bal_act=0.4, bal_v=1, ans_v=0, icad=0, dur_dom=0.8,
                                  ndens=25))[0] == "fortspinnung"
    # reject: interior cadences (a chorale) -> homophonic, not fortspinnung.
    assert classify_texture(_feat(bal_act=0.5, bal_v=1, ans_v=0, icad=3, dur_dom=0.8,
                                  ndens=25))[0] == "homophonic"


def check_form_occasion_prior_with_corroboration() -> None:
    assert classify_form(_feat(occasion="fugue"))[0] == "fugue"
    assert classify_form(_feat(occasion="gigue", home_return=True))[0] == "binary"
    # reject the fugal-gigue confound: an imitative dance is still BINARY form, not fugue.
    assert classify_form(_feat(occasion="gigue", entries_all=True, ans_v=2))[0] == "binary"
    assert classify_form(_feat(occasion="prelude"))[0] == "through_composed"


def check_idiom_geometry_before_running_and_guards() -> None:
    assert classify_idiom(0.9, 0.0, 0.0, 0.0, 0.99, 50)[0] == "arpeggiated"
    # reject: a scale-dominated profile is scalar, not arpeggiated, even if it runs fast.
    assert classify_idiom(0.0, 0.6, 0.0, 0.0, 0.99, 50)[0] == "scalar"
    assert classify_idiom(0.2, 0.2, 0.1, 0.4, 0.9, 50)[0] == "running_figuration"
    assert classify_idiom(0.3, 0.25, 0.22, 0.2, 0.5, 50)[0] == "mixed"        # abstains
    assert classify_idiom(0.9, 0.0, 0.0, 0.0, 0.99, 6)[0] == "low_data"        # small sample
