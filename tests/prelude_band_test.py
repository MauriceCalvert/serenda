"""The head-gate tessitura band (PreludeForm.head_top_band).

The operator's register ruling (tessiture are soft TARGETS the engine
composes toward) made computable: a gate-passing head's HIGHEST bar-1 reach
across the tour's keys must land inside the form's band over the register
anchor, so every seed's climax peaks where the form aims -- the 2026-07-05
"harsh" verdict (sustained top-octave 16ths, G6 compass overshoots, finding
0130) and its over-correction (a climax-less low pick) are both excluded by
SELECTION among heads, never by clamping notes. FALSIFIABLE: a malformed band
rejects at parse; an impossibly narrow band empties the pool and throws
(L021), never degrades.
"""

import pytest

from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.forms_parse import parse_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key

_C = Key(0, "major")


def _concert_raw() -> dict:
    """The concert recipe as a raw mapping (mirrors prelude_leg_engine_test;
    sibling test modules are not importable under this pytest layout)."""
    return {
        "register": "concert",
        "engine": "descending_fifths",
        "major_tour": [[6, "minor"], [2, "minor"], [5, "major"]],
        "minor_tour": [[3, "major"], [4, "minor"], [5, "minor"]],
        "textures": [
            {"intensity": "held", "chords_per_lead": 4},
            {"intensity": "ornament", "suspend": True},
            {"intensity": "sparse", "chords_per_lead": 3},
            {"intensity": "sparse", "chords_per_lead": 2},
            {"intensity": "pulse", "settle_to": "held", "solo_tail": 1},
        ],
    }
# The concert profile aims at the BWV 846 envelope: anchor 70, pedal rise 6,
# band [6, 12] -> the realised lead peak must land ~G5..C6 (78..84), never
# the old G6 (91) and never the climax-less C5 (72) of the unbanded picks.
_PEAK_FLOOR: int = 76
_PEAK_CEILING: int = 84


def check_concert_forms_carry_the_band() -> None:
    assert load_form("concert").head_top_band == (6, 12)
    assert load_form("concert_step").head_top_band == (6, 12)
    assert load_form("grand").head_top_band is None   # shipped forms unbanded


def check_band_rejects_malformed_data() -> None:
    with pytest.raises(AssertionError, match="head_top_band"):
        parse_form("bad", {**_concert_raw(), "head_top_band": [12, 6]})
    with pytest.raises(AssertionError, match="head_top_band"):
        parse_form("bad", {**_concert_raw(), "head_top_band": [6, "hi"]})


def check_every_seed_peaks_inside_the_target_envelope() -> None:
    """Positive-musical: the banded gate holds the REALISED lead ceiling in
    the target window for different seeds (different heads), both forms."""
    for form_name, seed in (("concert", 42), ("concert", 43), ("concert_step", 43)):
        events, _plan, _head, _end = compose_full_prelude(
            home=_C, voiced=False, bass_climax=True, applied=True,
            form=load_form(form_name), final_repeats=1, seed=seed)
        peak = max(e.midi for e in events if e.voice == 0)
        assert _PEAK_FLOOR <= peak <= _PEAK_CEILING, (
            f"{form_name} seed {seed}: lead peak {peak} outside the "
            f"[{_PEAK_FLOOR}, {_PEAK_CEILING}] target envelope"
        )


def check_an_impossible_band_empties_the_pool_and_throws() -> None:
    """FALSIFIABLE / L021: a band no head can satisfy throws at the gate with
    a fix-obvious message -- never a silent fallback to an out-of-band head."""
    starved = parse_form("starved", {**_concert_raw(), "head_top_band": [0, 1]})
    with pytest.raises(AssertionError, match="top band"):
        compose_full_prelude(home=_C, voiced=False, form=starved,
                             final_repeats=1, seed=42)


def check_density_band_selects_the_calm_family() -> None:
    """The 2026-07-06 calm verdict made data: concert forms carry
    head_distinct_band [5, 9] -- the winner's busiest key paints at most 9
    distinct pitches (the global floor of 10 excluded the whole calm family
    real BWV 846 exemplifies at 5) -- while grand keeps the global floor."""
    assert load_form("concert").head_distinct_band == (5, 9)
    assert load_form("grand").head_distinct_band is None
    _ev, _plan, head, _end = compose_full_prelude(
        home=_C, voiced=False, bass_climax=True, applied=True,
        form=load_form("concert"), final_repeats=1, seed=42)
    from figuration.fortspinnung.engine_library import load_engine, load_register
    from figuration.fortspinnung.full_prelude import grand_journey
    from figuration.fortspinnung.head_gate import walk_metrics
    reg = load_register("concert")
    eng = load_engine("descending_fifths")
    tops = [walk_metrics(head=head, key=k, engine=eng, reg=reg).distinct
            for k in (*grand_journey(_C, load_form("concert")), _C)]
    assert 5 <= min(tops) and max(tops) <= 9, (
        f"the seed-42 winner's distinct per key {tops} left the [5, 9] band"
    )


def check_density_band_rejects_malformed_and_impossible() -> None:
    """FALSIFIABLE: lo > hi rejects at parse; a band no head satisfies throws
    at the gate (L021) naming the density band."""
    with pytest.raises(AssertionError, match="head_distinct_band"):
        parse_form("bad", {**_concert_raw(), "head_distinct_band": [9, 5]})
    starved = parse_form("starved", {**_concert_raw(), "head_distinct_band": [1, 2]})
    with pytest.raises(AssertionError, match="density band"):
        compose_full_prelude(home=_C, voiced=False, form=starved,
                             final_repeats=1, seed=42)
