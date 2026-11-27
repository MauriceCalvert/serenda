"""Device gating and ranking for one sample per subject."""
from collections.abc import Sequence
from fractions import Fraction

import pytest

from common.note_event import NoteEvent
from counterpoint.subject_bar_density import no_single_note_bars
from subject_generator import subject_dcp_audition_choice as audition
from subject_generator.subject_dcp_melodic_audition import section_melody_legal
from subject_generator.subject_dcp_clean_audition import clean_at_every_attack, has_shaped_ending, has_varied_counterlines


def _take(name: str, *, quality: float = 0, overlap: float = 0,
          invertible: Sequence[int] = (), dovetail: int = 0, cs_notes: int = 4) -> dict:
    return {
        "stem": name, "invertible_at": list(invertible), "subject_durations": ["1/4"] * 4,
        "cs_durations": ["1/4"] * cs_notes, "cs_dovetail": dovetail,
        "stretto_offsets": [{"quality": quality, "overlap": overlap}] if quality else [],
    }


def check_direct_and_mirror_are_selected_independently() -> None:
    plain = _take("moving", dovetail=7)
    direct = _take("direct", quality=0.9, overlap=0.5)
    longer = _take("longer", quality=0.9, overlap=0.625)
    mirror = {**_take("mirror"), "inversion_stretto_offsets": [{"quality": 1.0, "overlap": 0.75}]}
    rows = [plain, direct, longer, mirror]
    assert audition.choose_audition(rows, frame={}, device="stretto") == longer
    assert audition.choose_audition(rows, frame={}, device="mirror-stretto") == mirror
    assert audition.choose_audition([direct], frame={}, device="mirror-stretto") is None


def check_a_recurring_countersubject_cell_wins_among_matching_takes() -> None:
    echo = {**_take("echo", quality=0.8), "cs_durations": ["1/8"] * 4 + ["1/2"],
            "cs_pitch_levels": [0, 1, 2, 3, 4]}
    plain = {**_take("plain", quality=0.9), "cs_durations": echo["cs_durations"],
             "cs_pitch_levels": [0, 1, 3, 2, 4]}
    frame = {"metre": [4, 4]}
    assert audition.choose_audition([plain, echo], frame=frame, device="stretto") == echo
    assert audition.choose_audition([plain, {**echo, "stretto_offsets": []}],
                                   frame=frame, device="stretto") == plain


@pytest.mark.parametrize(("pitches", "legal"), [
    ((66, 68, 69), True),    # F-sharp, G-sharp, A
    ((65, 68, 69), False),   # augmented second
    ((66, 67, 69), False),   # raised sixth without the melodic-minor ascent
    ((64, 68, 64), True),    # arpeggiated dominant
    ((60, 68, 67), False),   # unsupported leading tone
])
def check_audition_minor_inflection(pitches: tuple[int, ...], legal: bool) -> None:
    q = Fraction(1, 4)
    line = [NoteEvent(i * q, q, pitch, 0, 70) for i, pitch in enumerate(pitches)]
    assert section_melody_legal({0: line}, key="Am") is legal


def check_audition_refuses_dissonance_at_weak_attacks_and_releases() -> None:
    q = Fraction(1, 4)
    bass = NoteEvent(Fraction(0), q, 60, 0, 70)
    third = NoteEvent(Fraction(0), 2 * q, 64, 1, 70)
    sixth = NoteEvent(Fraction(0), 2 * q, 69, 2, 70)
    assert clean_at_every_attack([bass._replace(duration=2 * q), third, sixth])
    assert not clean_at_every_attack([bass, third, sixth])
    weak_second = NoteEvent(q / 2, q / 2, 61, 1, 70)
    assert not clean_at_every_attack([bass, weak_second])


def check_a_sustained_note_counts_in_each_bar_it_sounds_in() -> None:
    bar = Fraction(1, 2)
    quarter = bar / 2
    spans = [(Fraction(0), quarter), (quarter, 2 * bar)]
    assert not no_single_note_bars(spans, bar=bar)
    spans[1] = (quarter, bar + quarter)
    assert no_single_note_bars([*spans, (bar + quarter, 2 * bar)], bar=bar)
    assert no_single_note_bars([(2 * bar + start, 2 * bar + end) for start, end in
                                [*spans, (bar + quarter, 2 * bar)]], bar=bar)


def check_stretto_cannot_leave_a_single_held_dyad_in_a_partial_bar() -> None:
    bar = Fraction(1)
    half = Fraction(1, 2)
    start = [NoteEvent(Fraction(0), bar, 60, 0, 70)]
    tail = [NoteEvent(bar, half, 60, 0, 70), NoteEvent(bar, half, 64, 1, 70)]
    assert not has_shaped_ending(start + tail, last_bar=bar, bar=bar)
    moving = NoteEvent(bar + half / 2, half / 2, 67, 0, 70)
    assert has_shaped_ending(start + tail[1:] + [tail[0]._replace(duration=half / 2), moving],
                             last_bar=bar, bar=bar)
    assert has_shaped_ending(start + [ev._replace(duration=bar) for ev in tail], last_bar=bar, bar=bar)


def check_stretto_cannot_end_with_one_voice_after_the_other_releases() -> None:
    bar = Fraction(1)
    half = Fraction(1, 2)
    first = NoteEvent(Fraction(0), bar, 60, 0, 70)
    tail = [NoteEvent(bar, half, 64, 1, 70), NoteEvent(bar + half, half, 67, 1, 70)]
    assert not has_shaped_ending([first, *tail], last_bar=bar, bar=bar)


def check_audition_rejects_a_constant_pulse_and_a_straight_contour() -> None:
    cs = {"cs_degrees": [1, 2, 3, 2], "cs_durations": ["1/8", "1/8", "1/8", "1/4"],
          "cs_pitch_levels": [0, 1, 2, 1]}
    assert not has_varied_counterlines(cs)
    cs["cs_durations"][1] = "1/16"
    assert has_varied_counterlines(cs)
    cs["cs_pitch_levels"] = [0, 4, 2, 1]
    assert not has_varied_counterlines(cs)
    cs["cs_pitch_levels"] = [0, 1, 2, 3]
    assert not has_varied_counterlines(cs)


def check_general_prefers_an_audible_device() -> None:
    plain = _take("a", dovetail=8)
    exchange = _take("b", invertible=(8,))
    assert audition.choose_audition([plain, exchange], frame={}, device=None) == exchange


def check_exchange_ranks_the_weaker_position_first(monkeypatch: pytest.MonkeyPatch) -> None:
    upright_only = _take("lopsided", invertible=(8,), dovetail=7)
    steady = _take("balanced", invertible=(8,), dovetail=1)
    unqualified = _take("twelfth", invertible=(12,))
    costs = {"lopsided": ((0, -4), (1, -3)), "balanced": ((0, -2), (0, -2))}
    monkeypatch.setattr(audition, "_exchange_costs", lambda row, **kwargs: costs[row["stem"]])
    assert audition.choose_audition([unqualified, upright_only, steady], frame={}, device="octave") == steady


def check_independence_is_a_rate_and_ties_are_stable() -> None:
    dense = _take("dense", dovetail=5, cs_notes=8)
    first = _take("a", dovetail=4)
    second = _take("b", dovetail=4)
    for rows in ([second, dense, first], [first, dense, second]):
        assert audition.choose_audition(rows, frame={}, device=None) == first
