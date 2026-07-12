"""Tests for the pedal idiom's unified section renderer (operator 2026-07-12).

src/figuration/figuration_pedal.py lays ONE continuous arpeggio figure over a bass
that alternates a held DRONE and a voice-led WALK (spec.pedal_walk_bars, seed-drawn in
composition_model.figuration); the figure closes imperfect every bar, so every seam is
clean by construction. Single home key (wtc_arc) + continuous_flow -> one final PAC.
data/genres/pedal.yaml.
"""

from fractions import Fraction

from common.domain import Note
from driver import compose
from theory.metre import bar_length


def _compose(genre: str, seed: int, home_key: str, **overrides: object):
    brief: dict = {"genre": genre, "seed": seed, "home_key": home_key}
    brief.update(overrides)
    return compose(
        brief_dict=brief, output_dir=None, trace=False, humanise_profile=None,
    )


def _bass_notes(result) -> list[Note]:
    bass: int = max(n.voice for n in result.notes)
    return sorted((n for n in result.notes if n.voice == bass), key=lambda n: n.onset)


def _figuration_bars(result) -> list[int]:
    bars: list[int] = []
    for fg in result.plan.figurations:
        bars.extend(range(fg.start_bar, fg.start_bar + fg.bars))
    return sorted(bars)


def _bass_pitches_in_bar(bass: list[Note], bar: int, bl: Fraction) -> set[int]:
    lo: Fraction = (bar - 1) * bl
    hi: Fraction = bar * bl
    return {n.pitch for n in bass if lo <= n.onset < hi}


def _opening_figure(result, bl: Fraction) -> tuple[int, ...]:
    """The upper-voice (figure) pitches of the first bar -- the opening arpeggiation."""
    fig: int = min(n.voice for n in result.notes)
    return tuple(
        n.pitch for n in sorted(result.notes, key=lambda n: n.onset)
        if n.voice == fig and n.onset < bl
    )


def check_pedal_alternates_drone_and_walk_bars() -> None:
    """The pedal idiom renders AS A SECTION: some figuration bars DRONE (one fixed bass
    pitch across the bar) and some WALK (the bass moves). Falsifiable: a whole-piece
    drone has no walking bars; the broken_chord control has no drone bars."""
    bl: Fraction = bar_length(metre=(4, 4))
    r = _compose("pedal", seed=1000, home_key="C")
    bass: list[Note] = _bass_notes(r)
    fig: list[int] = _figuration_bars(r)
    drone: list[int] = [b for b in fig if len(_bass_pitches_in_bar(bass, b, bl)) == 1]
    walk: list[int] = [b for b in fig if len(_bass_pitches_in_bar(bass, b, bl)) > 1]
    assert drone, f"a pedal piece must have DRONE bars (one fixed bass pitch); none in {fig}"
    assert walk, f"a pedal piece must have WALKING-BASS bars (moving bass); none in {fig}"
    ctrl = _compose("prelude", seed=1000, home_key="C")
    cbass: list[Note] = _bass_notes(ctrl)
    cdrone: list[int] = [
        b for b in _figuration_bars(ctrl) if len(_bass_pitches_in_bar(cbass, b, bl)) == 1
    ]
    assert not cdrone, f"the broken_chord control must not have drone bars; got {cdrone}"


def check_pedal_finishes_on_a_drone() -> None:
    """The alternation FINISHES on a drone (operator: 'finish with drone'): the last
    figuration bar holds one fixed bass pitch. Falsifiable: ending on a walk block
    would leave the last figuration bar with a moving bass."""
    bl: Fraction = bar_length(metre=(4, 4))
    r = _compose("pedal", seed=1000, home_key="C")
    last: int = _figuration_bars(r)[-1]
    assert len(_bass_pitches_in_bar(_bass_notes(r), last, bl)) == 1, (
        f"the last figuration bar {last} must be a drone; bass pitches "
        f"{sorted(_bass_pitches_in_bar(_bass_notes(r), last, bl))}"
    )


def check_pedal_has_no_interior_cadence() -> None:
    """continuous_flow (law D017) + a single home key: only the final PAC closes.
    Falsifiable: an interior cadence stamp would push the count above one."""
    r = _compose("pedal", seed=1000, home_key="C")
    assert len(r.plan.cadences) == 1, (
        f"a continuous-flow pedal piece must have exactly ONE cadence (the final "
        f"PAC); got {len(r.plan.cadences)} at bars {[c.bar for c in r.plan.cadences]}"
    )


def check_pedal_composes_hard_fault_clean() -> None:
    """0 hard-fault ERRORS across major and minor. The single continuous figure closes
    imperfect every bar (so no seam is a parallel perfect), the walk bars veto parallels
    at source, and the drone's dissonances are pedal-exempt. Soft strong-beat warnings
    (inherent to the arpeggio family, esp. minor keys) are allowed. Falsifiable: the
    independent-block predecessor threw parallel_perfect / literal_repeat here."""
    for key in ("C", "Am", "Em", "F#m", "Bb"):
        r = _compose("pedal", seed=1000, home_key=key)
        errors = [f for f in r.faults if f.severity == "error"]
        assert errors == [], f"the pedal prelude in {key} must be hard-fault clean, got {errors}"


def check_pedal_openings_vary_across_seeds() -> None:
    """Different seeds open with a DIFFERENT arpeggiation (the seed-drawn opening figure
    peak + section layout) -- not the identical opening every deterministic figuration
    piece used to give. Falsifiable: a seed-invariant figure makes every opening equal."""
    bl: Fraction = bar_length(metre=(4, 4))
    openings: set[tuple[int, ...]] = {
        _opening_figure(_compose("pedal", seed=s, home_key="C"), bl)
        for s in (1000, 1001, 1002, 1003, 1004)
    }
    assert len(openings) > 1, (
        f"the openings must vary across seeds; all five were identical: {openings}"
    )


def check_pedal_composes_in_a_minor_key() -> None:
    """The idiom holds up in a minor key: drone AND walk bars, hard-fault clean. A smoke
    test that the section split is key-agnostic."""
    bl: Fraction = bar_length(metre=(4, 4))
    r = _compose("pedal", seed=1001, home_key="Am")
    assert [f for f in r.faults if f.severity == "error"] == [], "minor pedal not clean"
    bass: list[Note] = _bass_notes(r)
    fig: list[int] = _figuration_bars(r)
    drone: list[int] = [b for b in fig if len(_bass_pitches_in_bar(bass, b, bl)) == 1]
    walk: list[int] = [b for b in fig if len(_bass_pitches_in_bar(bass, b, bl)) > 1]
    assert drone and walk, f"minor pedal must alternate drone/walk; drone={drone} walk={walk}"
