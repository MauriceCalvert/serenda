# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Driver entry point for the woven sinfonia surface (weave_realizer_wiring S4.4).

This module keeps the pieces of the wiring that are true-to-design and reusable: the register
adapter (S4.1/S4.2, ``weave_register.complex_from_scoring``), the grammar-rest FRAGMENTATION
(design nvoice_weave_realizer Step 4 -- the register-graded chop, bass shortest, that turns a
continuous block into breathing cells; measured to reproduce the mined cell/rest grammar), and the
final deployment gate (the instrument ``max_leap`` and counterpoint, refuse-not-clamp, L030).

What it does NOT yet have is the SCHEDULER that lays the raw surface -- the plan-driven arrange-only
itinerary was DISCARDED (2026-08-30): it rearranged one static complex into the same ascending
episode every third bar, the inert monotony nvoice_weave_grammar.md S3.3 predicted for a
rearrangement-only weave and the operator's ear confirmed. Its replacement must be re-derived from
what makes the captured Example A/B/C weaves alive (genuine material variation -- answer / inversion
/ stretto / episodic cell-redistribution -- and per-line DIRECTION), not from what passes the gate
fastest. Until then the sinfonia keeps the block path (driver ``_WEAVE_SCHEDULER_READY = False``).
"""
from common.domain import FormalPlan, GeneratedSubjectPair, Note, Scoring
from weave.weave_complex import WeaveComplex
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, to_notes
from weave.weave_register import complex_from_scoring
from weave.weave_rest_pass import grammar_rest_pass


def _raw_surface(*, cx: WeaveComplex, plan: FormalPlan) -> list[Placed]:
    """Lay the raw (pre-fragmentation) woven surface for ``plan`` against ``cx``. The scheduler that
    did this was discarded (arrange-only monotony); its replacement is rebuilt from the Example
    A/B/C frames' variation and direction. Asserts rather than fabricates a surface."""
    assert False, (
        "the woven scheduler was discarded (arrange-only monotony, nvoice_weave_grammar.md S3.3); "
        "rebuild it from the Example A/B/C frames' material variation + per-line direction, then "
        "return the raw certified surface here. The fragmentation and gate below stay as-is.")


def realise_notes(*, pair: GeneratedSubjectPair, scoring: Scoring, plan: FormalPlan) -> list[Note]:
    """The woven sinfonia Note surface: the (rebuilt) scheduler's raw surface, fragmented by the
    grammar-rest pass, gated at the trio's compass and physical leap, refused on any hard fault."""
    cx = complex_from_scoring(pair=pair, scoring=scoring)
    woven = grammar_rest_pass(cx=cx, placed=_raw_surface(cx=cx, plan=plan))
    faults = gate_faults(notes=to_notes(woven, cx.key), metre=cx.metre, compass=cx.compass,
                         max_leap=cx.max_leap)
    assert not faults, (
        f"woven sinfonia not clean after the rest pass: {[(f.kind, str(f.onset)) for f in faults]}")
    return to_notes(woven, cx.key)
