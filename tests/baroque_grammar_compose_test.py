"""Step-9 STAGE B: BaroqueGrammarModel composes end-to-end through the real pipeline.

Drives driver.compose over the baroque_prelude genre (form baroque_grammar) and
checks the deployed arch matches the shipped wtc_prelude (prelude_arch) span
layout at the same seed/key/length -- the regression anchor through the WHOLE
pipeline (brief -> resolve -> draw -> deploy -> grid -> render). The drawn cell may
differ (the engine draws via its own grammar-native draw_plan, not choose_head),
so the pieces are ear-equivalent; the LAYOUT is byte-equal (spun_cell blanked).
"""
from dataclasses import replace

from driver import compose

_BARS = 32


def _compose(*, genre: str, seed: int = 1000, home_key: str = "C"):
    return compose(
        brief_dict={"genre": genre, "seed": seed, "home_key": home_key},
        output_dir=None, total_bars=_BARS, trace=False, humanise_profile=None)


def _specs(result) -> list:
    return sorted(result.plan.figurations, key=lambda f: f.start_bar)


def check_baroque_prelude_composes_the_phase_bank():
    """The composed body is the 5-span arch: three spun spans then two pedals."""
    specs = _specs(_compose(genre="baroque_prelude"))
    assert [f.figure_family for f in specs] == [
        "spun_gesture", "spun_gesture", "spun_gesture", "pedal", "pedal"]
    assert [f.pedal_degree for f in specs if f.figure_family == "pedal"] == [5, 1]


def check_baroque_prelude_spans_carry_the_mined_cell():
    """The spun spans carry a drawn GestureCell (mined-grammar, not an arpeggiator)."""
    spun = [f for f in _specs(_compose(genre="baroque_prelude"))
            if f.figure_family == "spun_gesture"]
    assert spun and all(f.spun_cell is not None for f in spun)


def check_layout_matches_shipped_wtc_prelude():
    """At the same seed/key/length the engine's span LAYOUT equals the shipped
    prelude_arch's, spun_cell aside -- the pipeline-level regression anchor (doc SS10)."""
    got = [replace(f, spun_cell=None) for f in _specs(_compose(genre="baroque_prelude"))]
    want = [replace(f, spun_cell=None) for f in _specs(_compose(genre="wtc_prelude"))]
    assert got == want


def check_compose_is_deterministic():
    """Same (genre, seed) yields a byte-identical span plan (A005)."""
    a = _specs(_compose(genre="baroque_prelude", seed=1234))
    b = _specs(_compose(genre="baroque_prelude", seed=1234))
    assert a == b


def check_produces_notes():
    """The pipeline renders a non-empty two-voice Note stream."""
    result = _compose(genre="baroque_prelude")
    notes = result.plan_notes if hasattr(result, "plan_notes") else result.notes
    assert len(notes) > 0
    assert {n.voice for n in notes} == {0, 1}
