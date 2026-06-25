"""F2 fixtures for the contrapuntal-function preference brain (§3.3).

One falsifiable fixture per rule family: each asserts the rule STEERS the
drawn schedule (a validator that never failed proves nothing). The DP tests
build PhraseSignals directly (no plan objects); the extraction tests build
tiny HarmonicGrid / DramaturgicArc / EntrySpec objects to prove the signals
are read off the plan correctly.
"""

import random
from fractions import Fraction

from common.domain import (
    DramaturgicArc,
    EntrySpec,
    HarmonicGrid,
    HarmonicSlot,
)
from planner.function_preferences import (
    PhraseSignals,
    entries_begin_map,
    extract_phrase_signals,
    load_function_preferences,
    plan_function_schedule,
)
from planner.function_schedule import validate_function_schedule

WALKING = "walking"
FILLER = "filler"
LEAD = "lead"
FOLLOWER = "follower"

_PREFS = load_function_preferences()


def _neutral() -> PhraseSignals:
    return PhraseSignals(
        harmonic_motion="mid", harmony_static=False,
        is_cadential=False, tension="mid",
    )


def _draw(signals, *, entry_begins=frozenset(), seed=0):
    return plan_function_schedule(
        voice_count=3, phrase_signals=list(signals),
        entry_begins=set(entry_begins), prefs=_PREFS, rng=random.Random(seed),
    )


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------


def check_preferences_load_and_validate() -> None:
    assert _PREFS.rules, "no rules parsed"
    assert _PREFS.motion_low < _PREFS.motion_high
    assert _PREFS.tension_low < _PREFS.tension_high
    assert _PREFS.lead_tenure_target >= 1


# ---------------------------------------------------------------------------
# Rule families — each STEERS the drawn schedule
# ---------------------------------------------------------------------------


def check_moving_harmony_walks_the_bass() -> None:
    """high harmonic motion in the lowest slot prefers walking (+2.5) over
    filler — the bass walks the changing harmony."""
    fs = _draw([PhraseSignals("high", False, False, "mid")])
    assert fs.function_for(voice=2, phrase_index=0) == WALKING


def check_static_harmony_fills_the_bass() -> None:
    """static harmony + lowest slot prefers filler (+2.0); low motion also
    penalises walking (-2.0) — the bass sustains the pedal, it does not walk."""
    fs = _draw([PhraseSignals("low", True, False, "mid")])
    assert fs.function_for(voice=2, phrase_index=0) == FILLER


def check_entry_pulls_the_lead() -> None:
    """a subject entry beginning on voice 1 pulls the lead there (+3.0)."""
    fs = _draw([_neutral()], entry_begins={(0, 1)})
    assert fs.lead_for(phrase_index=0) == 1


def check_camping_lead_yields_to_a_handoff() -> None:
    """led_prev anti-camp: the voice that led the previous phrase is pushed off
    the lead (-2.5) and toward answering (+2.0), so two neutral phrases hand the
    lead off rather than camp on one voice."""
    fs = _draw([_neutral(), _neutral()])
    assert fs.lead_for(phrase_index=0) != fs.lead_for(phrase_index=1)


def check_foundation_present_every_phrase() -> None:
    """The drawn schedule always keeps a foundation (walking/filler) in the
    lowest slot — the consort never loses its bass floor (#0081/#0079)."""
    signals = [
        PhraseSignals("high", False, True, "high"),
        PhraseSignals("low", True, False, "low"),
        _neutral(),
    ]
    fs = _draw(signals, seed=3)
    for p in range(3):
        assert fs.function_for(voice=2, phrase_index=p) in {WALKING, FILLER}


def check_drawn_schedule_is_legal() -> None:
    fs = _draw([_neutral()] * 4, seed=11)
    assert validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=True,
    ) == []


def check_same_seed_draws_the_same_schedule() -> None:
    """A005: deterministic per seed (the tiebreak is seeded, replayable)."""
    signals = [_neutral(), _neutral(), _neutral()]
    a = _draw(signals, seed=42)
    b = _draw(signals, seed=42)
    assert a.table == b.table


# ---------------------------------------------------------------------------
# Signal extraction off the plan
# ---------------------------------------------------------------------------


def _slot(start: Fraction, end: Fraction, root_pc: int) -> HarmonicSlot:
    return HarmonicSlot(
        start=start, end=end, local_key="C", function="T", numeral="I",
        root_pc=root_pc, chord_pcs=frozenset({root_pc}),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def _arc(curve: list[float]) -> DramaturgicArc:
    return DramaturgicArc(
        climax_bar=1, tension_curve=curve,
        register_apex_upper=72, register_apex_lower=48,
    )


def check_extract_motion_high_vs_static() -> None:
    bl = Fraction(1)
    q = Fraction(1, 4)
    fast = HarmonicGrid(slots=(
        _slot(Fraction(0), q, 0), _slot(q, q * 2, 5),
        _slot(q * 2, q * 3, 7), _slot(q * 3, Fraction(1), 0),
    ))
    sig_fast = extract_phrase_signals(
        phrases=[(Fraction(0), Fraction(1), False)], harmonic_grid=fast,
        arc=_arc([0.5]), bar_length=bl, prefs=_PREFS,
    )[0]
    assert sig_fast.harmonic_motion == "high"
    assert sig_fast.harmony_static is False

    still = HarmonicGrid(slots=(_slot(Fraction(0), Fraction(1), 0),))
    sig_still = extract_phrase_signals(
        phrases=[(Fraction(0), Fraction(1), False)], harmonic_grid=still,
        arc=_arc([0.5]), bar_length=bl, prefs=_PREFS,
    )[0]
    assert sig_still.harmonic_motion == "low"
    assert sig_still.harmony_static is True


def check_extract_tension_bands() -> None:
    grid = HarmonicGrid(slots=(_slot(Fraction(0), Fraction(1), 0),))
    hot = extract_phrase_signals(
        phrases=[(Fraction(0), Fraction(1), False)], harmonic_grid=grid,
        arc=_arc([0.9]), bar_length=Fraction(1), prefs=_PREFS,
    )[0]
    cool = extract_phrase_signals(
        phrases=[(Fraction(0), Fraction(1), False)], harmonic_grid=grid,
        arc=_arc([0.1]), bar_length=Fraction(1), prefs=_PREFS,
    )[0]
    assert hot.tension == "high"
    assert cool.tension == "low"


def check_entries_begin_map_flags_the_right_cells() -> None:
    bl = Fraction(1)
    entries = [
        EntrySpec(bar=1, local_key="C", lead_voice=2, treatment="statement",
                  register={}, delay=None, entry_bars=1, octaves={}),
        EntrySpec(bar=3, local_key="G", lead_voice=0, treatment="statement",
                  register={}, delay=None, entry_bars=1, octaves={}),
    ]
    phrases = [(Fraction(0), Fraction(2), False), (Fraction(2), Fraction(4), False)]
    flags = entries_begin_map(entries=entries, phrases=phrases, bar_length=bl)
    assert flags == {(0, 2), (1, 0)}
