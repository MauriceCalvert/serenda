"""Falsifiable tests for T6 classification heuristics (Tier 2, T6, E007).

Re-keyed with the port: the feature record counts STREAMS, and the occasion vocabulary is
`interpret_occasion`'s -- which is why the tempo-marking check below is a reject and not an accept.
"""
from __future__ import annotations

from corpus.tools.canonical.interpret_class import (Features, classify_form, classify_idiom,
                                                    classify_texture)


def _feat(**kw) -> Features:
    base = dict(occasion=None, n_streams=2, bal_act=0.9, bal_v=2, ans_v=1, dur_dom=0.5,
                ndens=20.0, icad=0, home_return=True, entries_all=True, has_answer=True,
                arp=0.0, scale=0.0, walk=0.0, leap=0.0, n_fig=50,
                ostinato=False, bipartite=False, returns=0)
    base.update(kw)
    return Features(**base)


def check_texture_imitative_needs_balance() -> None:
    assert classify_texture(_feat(bal_act=0.9, bal_v=2, ans_v=1))[0] == "imitative"
    # reject: an unbalanced melody+bass with an answer is NOT imitative (the bal_act gate, since
    # the T5 answer detector over-fires).
    assert classify_texture(_feat(bal_act=0.4, bal_v=1, ans_v=1, icad=1))[0] == "homophonic"


def check_texture_fortspinnung_is_a_positive_test() -> None:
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
    assert classify_form(_feat(occasion="ciacona"))[0] == "ground"


def check_a_tempo_marking_is_not_a_form() -> None:
    """REJECT: 'allegro' as a ritornello occasion. A tempo is an editorial performance indication
    that varies between sources (operator ruling 2026-07-30), so it never reaches this function --
    and if it somehow did it must not be honoured as a form. The retired `_RITORN` set contained
    it, and 99 movement titles carry the word."""
    assert classify_form(_feat(occasion="allegro"))[0] == "through_composed"
    assert classify_form(_feat(occasion="concerto"))[0] == "ritornello"


def check_no_occasion_falls_to_the_structural_branch() -> None:
    """403 movements carry no title and no catalogue genre. They must classify honestly at low
    confidence, never inherit a default form."""
    form, confidence = classify_form(_feat(occasion=None, entries_all=False,
                                           has_answer=False))
    assert (form, confidence) == ("through_composed", 0.5)


def _tail(**kw) -> Features:
    """The ambiguous tail: no occasion and no fugal exposition, so only structure can speak."""
    return _feat(occasion=None, entries_all=False, has_answer=False, ans_v=0, **kw)


def check_the_structural_scans_reach_the_ambiguous_tail() -> None:
    """Finding 0191: the 71% that carry no form-naming title must not all land on
    `through_composed`. Each scan claims its form at 0.55 -- above the fallback, below the
    verify-tail threshold, so every one of them still gets a human read."""
    assert classify_form(_tail(ostinato=True)) == ("ground", 0.55)
    assert classify_form(_tail(returns=3)) == ("ritornello", 0.55)
    assert classify_form(_tail(bipartite=True)) == ("binary", 0.55)


def check_two_returns_are_not_a_ritornello() -> None:
    """REJECT: two statements are a piece with a repeat; three are a refrain. Below the
    threshold the movement must fall through to the honest fallback."""
    assert classify_form(_tail(returns=2)) == ("through_composed", 0.5)


def check_the_scans_never_outrank_a_stated_occasion() -> None:
    """REJECT: a titled gigue whose bass happens to repeat is still a BINARY dance. The scans
    are read only after every occasion branch has declined -- the occasion prior is the whole
    reason `classify_form` is trustworthy at all (finding 0191)."""
    assert classify_form(_feat(occasion="gigue", ostinato=True, returns=5))[0] == "binary"
    assert classify_form(_feat(occasion="fugue", bipartite=True))[0] == "fugue"


def check_a_scan_corroborates_a_stated_occasion() -> None:
    """A named ground whose bass really does repeat is more certain than one that does not; a
    named concerto with three head returns likewise. Structure adjusts CONFIDENCE, never the
    label."""
    assert classify_form(_feat(occasion="ciacona", ostinato=True))[1] > \
        classify_form(_feat(occasion="ciacona", ostinato=False))[1]
    assert classify_form(_feat(occasion="concerto", returns=4))[1] > \
        classify_form(_feat(occasion="concerto", returns=0))[1]


def check_idiom_geometry_before_running_and_guards() -> None:
    assert classify_idiom(0.9, 0.0, 0.0, 0.0, 0.99, 50)[0] == "arpeggiated"
    # reject: a scale-dominated profile is scalar, not arpeggiated, even if it runs fast.
    assert classify_idiom(0.0, 0.6, 0.0, 0.0, 0.99, 50)[0] == "scalar"
    assert classify_idiom(0.2, 0.2, 0.1, 0.4, 0.9, 50)[0] == "running_figuration"
    assert classify_idiom(0.3, 0.25, 0.22, 0.2, 0.5, 50)[0] == "mixed"        # abstains
    assert classify_idiom(0.9, 0.0, 0.0, 0.0, 0.99, 6)[0] == "low_data"       # small sample
