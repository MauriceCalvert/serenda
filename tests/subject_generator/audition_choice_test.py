"""Device gating and ranking for one sample per subject."""
from collections.abc import Sequence
from fractions import Fraction

import pytest

from common.note_event import NoteEvent
from counterpoint.subject_bar_density import no_single_note_bars, no_single_note_inner_bars
from subject_generator import subject_dcp_audition_choice as audition
from subject_generator.subject_dcp_melodic_audition import section_melody_legal
from subject_generator.subject_dcp_clean_audition import is_diatonic, resolves_dissonance, has_varied_counterlines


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


def check_dissonance_is_allowed_on_a_weak_position_only_when_a_strong_beat_resolves_it() -> None:
    q = Fraction(1, 4)
    metre = (4, 4)
    bass = NoteEvent(Fraction(0), 4 * q, 60, 0, 70)

    def upper(*notes: tuple[Fraction, Fraction, int]) -> list[NoteEvent]:
        return [bass, *(NoteEvent(onset, duration, pitch, 1, 70) for onset, duration, pitch in notes)]

    # A third on beat 1, a passing second on beat 2, a third on beat 3 (strong), a third on beat 4.
    assert resolves_dissonance(upper((Fraction(0), q, 64), (q, q, 62), (2 * q, q, 64), (3 * q, q, 64)), metre=metre)
    # A second on beat 4 is the closing sonority, so nothing resolves it.
    assert not resolves_dissonance(upper((Fraction(0), q, 64), (q, q, 62), (2 * q, q, 64), (3 * q, q, 62)), metre=metre)
    # A second on the last weak beat is resolved when a consonant closing sonority follows it.
    sixteenth_ = q / 4
    assert resolves_dissonance(upper((Fraction(0), q, 64), (q, q, 64), (2 * q, q, 64), (3 * q, 3 * sixteenth_, 62),
                                     (3 * q + 3 * sixteenth_, sixteenth_, 64)), metre=metre)
    # A dissonance ON a strong beat is refused even when the next note resolves it.
    assert not resolves_dissonance(upper((Fraction(0), 2 * q, 64), (2 * q, q, 62), (3 * q, q, 64)), metre=metre)
    # A sixteenth passing note between consonant beats is free.
    sixteenth = q / 4
    assert resolves_dissonance(upper((Fraction(0), q, 64), (q, sixteenth, 62), (q + sixteenth, 3 * q - sixteenth, 64)),
                               metre=metre)


def check_an_accidental_makes_a_section_not_diatonic() -> None:
    q = Fraction(1, 4)
    natural = [NoteEvent(i * q, q, pitch, 0, 70) for i, pitch in enumerate((57, 59, 60, 64, 65, 67, 69))]
    # 560cc45b2 (2026-11-28) withdrew the natural-minor ruling: A minor now admits the melodic raises (F# and G#), so the
    # raised seventh is DIATONIC there and the accidental that must reject is the chromatic C#.
    raised_seventh = [*natural[:5], NoteEvent(5 * q, q, 68, 0, 70)]
    chromatic = [*natural[:5], NoteEvent(5 * q, q, 61, 0, 70)]
    assert is_diatonic(natural, key="Am") and is_diatonic(natural, key="C")
    assert is_diatonic(raised_seventh, key="Am") and not is_diatonic(raised_seventh, key="C")
    assert not is_diatonic(chromatic, key="Am")
    assert not is_diatonic([NoteEvent(Fraction(0), q, 66, 0, 70)], key="C")


def check_a_sustained_note_counts_in_each_bar_it_sounds_in() -> None:
    bar = Fraction(1, 2)
    quarter = bar / 2
    spans = [(Fraction(0), quarter), (quarter, 2 * bar)]
    assert not no_single_note_bars(spans, bar=bar)
    spans[1] = (quarter, bar + quarter)
    assert no_single_note_bars([*spans, (bar + quarter, 2 * bar)], bar=bar)
    assert no_single_note_bars([(2 * bar + start, 2 * bar + end) for start, end in
                                [*spans, (bar + quarter, 2 * bar)]], bar=bar)


def check_a_stretto_entry_or_tail_bar_may_hold_one_note_but_an_inner_bar_may_not() -> None:
    bar = Fraction(1)
    quarter = bar / 4
    entry_and_tail = [(bar - quarter, bar), (bar, bar + quarter / 2)]
    assert not no_single_note_bars(entry_and_tail, bar=bar)
    assert no_single_note_inner_bars(entry_and_tail, bar=bar)
    three_bars = [(Fraction(0), quarter), (quarter, 2 * quarter), (bar + quarter, 2 * bar), (2 * bar, 3 * bar)]
    assert not no_single_note_inner_bars(three_bars, bar=bar)
    assert no_single_note_inner_bars([*three_bars[:2], (bar, bar + quarter), (bar + quarter, 2 * bar),
                                      (2 * bar, 3 * bar)], bar=bar)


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
