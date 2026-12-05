"""The manual/pedal form through the driver and the actual actuator limits."""

from collections import Counter
from fractions import Fraction

import pytest
import yaml

from brief.brief_resolver import resolve
from common.yaml_cache import read_yaml
from subject_generator.subject_dcp_frame import LIBRARY_ROOT
from common.constants import INSTRUMENTS_DIR
from common.domain_chordal import ChordalPlan, ChordalStrike
from common.section_parts import section_parts
from composition_model.manual_opening_release import validate_opening_release
from composition_model.manual_handoff_rules import parse_body_entry
from driver import compose
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from mix.consort_loader import load_consort_binding
from playability.playability_schema_loader import load_instrument_reach
from tests.genre_fixture import roster_genres_of
from theory.metre import bar_length


def _committed_minor_stems(count: int) -> tuple[str, ...]:
    """The first *count* distinct minor-mode stems of the committed 4/4 one-bar three-line frame, the frame an organ
    toccata draws from: a stem is read from the library, never written into a test (the library is re-swept)."""
    manifest = read_yaml(LIBRARY_ROOT / "4-4_1bar_bar_3v" / "subject_prizes.yaml", yaml.CSafeLoader)
    stems = dict.fromkeys(row["stem"] for row in (*manifest.get("subjects", ()), *manifest.get("prizes", ()))
                          if row.get("home_mode") == "minor")
    assert len(stems) >= count, f"the committed frame holds only {len(stems)} minor stems, the test needs {count}"
    return tuple(stems)[:count]


_STEMS: tuple[str, ...] = _committed_minor_stems(3)


def _frame_rows() -> list[dict]:
    manifest = read_yaml(LIBRARY_ROOT / "4-4_1bar_bar_3v" / "subject_prizes.yaml", yaml.CSafeLoader)
    return [row for row in (*manifest.get("subjects", ()), *manifest.get("prizes", ()))
            if row.get("home_mode") == "minor"]


def _head_notes(stem: str) -> int:
    """How many notes the stem's head (kopfmotiv) holds, read from the manifest row."""
    return next(int(row["kopfmotiv_notes"]) for row in _frame_rows() if row["stem"] == stem)


def _stem_with_cell(cell: tuple[str, ...]) -> str:
    """The first committed minor stem whose subject carries *cell* as consecutive durations."""
    for row in _frame_rows():
        durations = tuple(row["subject_durations"])
        if any(durations[i:i + len(cell)] == cell for i in range(len(durations))):
            return row["stem"]
    raise AssertionError(f"no committed minor stem carries the duration cell {cell}")


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
@pytest.mark.parametrize("subject", (None, _STEMS[1], _STEMS[2]))
def check_the_organist_can_play_every_phase_and_its_close(genre: str, subject: str | None) -> None:
    result = compose({"genre": genre, "idiom": "call", "home_key": "Dm", "seed": 1000, "subject_stem": subject},
                     trace=False)
    assert result.drawn_subject
    assert subject is None or result.drawn_subject == subject
    assert result.brief is not None and result.brief.consort is not None
    binding = load_consort_binding(result.brief.consort, voice_count=result.brief.voice_count)
    assert len(binding.formation.bodies) == 1
    roles = binding.formation
    spans = result.plan.figurations
    assert len(spans) == 3
    assert [len(span.chordal.lines) for span in spans] == [1, 2, 4]
    pedal = roles.foundation()
    bar = bar_length(metre=result.brief.metre)
    assert min(n.onset for n in result.notes if n.voice == pedal) == (spans[1].start_bar - 1) * bar

    # The manual answer is the head fragment on the second manual (the lower inner part). Since 0bc532dc9 (2026-11-21,
    # the prize-toccata rewrite) the chordal span opens with the pedal answering alone, so the fragment no longer
    # enters half a bar into the span: find it where it sounds, and the pedal must have released by then.
    lower_manual = section_parts(scoring=result.scoring).inner[-1]
    answer = min(n.onset for n in result.notes
                 if n.voice == lower_manual and n.onset >= (spans[2].start_bar - 1) * bar)
    assert answer > (spans[2].start_bar - 1) * bar, "the pedal's solo answer precedes the manual fragment"
    assert not any(n.voice == pedal and n.onset <= answer < n.onset + n.duration for n in result.notes)

    for stem in set(binding.instruments):
        for actuator in load_instrument_reach(INSTRUMENTS_DIR / f"{stem}.yaml").actuators:
            voices = {i for i, row in enumerate(binding.rows)
                      if row.instrument == stem and actuator.name in row.actuators}
            notes = [n for n in result.notes if n.voice in voices]
            for onset in {n.onset for n in notes}:
                pitches = tuple(n.pitch for n in notes if n.onset <= onset < n.onset + n.duration)
                assert len(pitches) == len(set(pitches))
                assert actuator.can_hold(pitches), (actuator.name, onset, pitches)


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_sweep_changes_only_the_opening_and_has_no_gaps(genre: str) -> None:
    brief = {"genre": genre, "home_key": "Dm", "seed": 1002}
    call = compose(brief, trace=False)
    sweep = compose({**brief, "variant": "sweep"}, trace=False)
    opening = sweep.plan.figurations[0]
    end = opening.bars
    run = [n for n in sweep.notes if n.onset < end]
    assert len(run) > len([n for n in call.notes if n.onset < end])
    assert len({n.voice for n in run}) == 1
    assert run[0].onset == 0 and run[-1].onset + run[-1].duration == end
    assert all(a.onset + a.duration == b.onset for a, b in zip(run, run[1:]))
    assert [n for n in sweep.notes if n.onset >= end] == [n for n in call.notes if n.onset >= end]


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_pedal_entrance_is_solo_and_has_a_four_part_answer(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "pedal_entrance"}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    pedal = result.scoring.formation.foundation()
    reply = result.plan.figurations[1].start_bar - 1
    solo = [n for n in result.notes if n.onset < reply]
    assert solo and all(n.voice == pedal for n in solo)
    assert solo[0].onset == 0 and solo[-1].onset + solo[-1].duration == reply
    assert {n.voice for n in result.notes if n.onset == reply} == set(result.scoring.assignments)


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_the_seed_changes_opening_chord_placement_with_one_subject(genre: str) -> None:
    brief = {"genre": genre, "home_key": "Dm", "variant": "chord_flourish", "subject_stem": _STEMS[0]}
    layouts, forms, progressions, handoffs = [], [], [], []
    for seed in (1002, 1003):
        result = compose({**brief, "seed": seed}, trace=False)
        assert result.drawn_subject == brief["subject_stem"]
        assert result.scoring is not None and result.scoring.formation is not None
        lead = result.scoring.formation.first_in_order()
        end = result.plan.figurations[0].bars
        inner_attacks = Counter((n.onset, n.duration) for n in result.notes if n.voice != lead and n.onset < end)
        chords = {attack for attack, parts in inner_attacks.items() if parts == 2}
        pedal = result.scoring.formation.foundation()
        first_pedal = min(n.onset for n in result.notes if n.voice == pedal)
        arrival_parts = {n.voice for n in result.notes if end <= n.onset < end + 1}
        handoffs.append((first_pedal - end, pedal in arrival_parts))
        assert len(chords) == end - 1
        layouts.append(chords)
        forms.append(tuple(s.bars for s in result.plan.figurations))
        progressions.append(tuple(root for s in result.plan.figurations for root in s.progression))
    assert layouts[0] != layouts[1]
    assert set(handoffs) == {(0, True), (1, False)}
    assert forms[0] != forms[1]
    assert progressions[0][:min(map(len, progressions))] != progressions[1][:min(map(len, progressions))]


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_running_manuals_echo_the_head_before_pedal_entry(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "running_imitation",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    pedal = formation.foundation()
    upper = formation.first_in_order()
    start = result.plan.figurations[1].start_bar - 1
    assert min(n.onset for n in result.notes if n.voice == pedal) == start
    opening = [n for n in result.notes if n.onset < 1]
    call = [n for n in opening if n.voice == upper]
    answer = [n for n in opening if n.voice != upper]
    assert call[0].onset == 0 < answer[0].onset
    head = _head_notes(_STEMS[0])
    assert all(a.pitch - b.pitch == 12 and a.duration == b.duration
               for a, b in zip(call[:head], answer[:head], strict=True))
    assert any(n.onset == answer[0].onset for n in call)


def check_the_arrival_rejects_a_leader_listed_as_support() -> None:
    with pytest.raises(AssertionError, match="exclude the lead"):
        parse_body_entry({"operation": "pedal_fragment_run", "degree": 1, "lead": "pedal", "companions": ["pedal"]},
               "invalid test arrival")


def check_the_release_contract_refuses_a_note_carried_into_the_body() -> None:
    opening = ChordalPlan(witness="held-note fixture", strikes=(ChordalStrike(
        onset=Fraction(0), duration=Fraction(1), bass=48, opens_slot=True),),
        lines={0: ((Fraction(0), Fraction(1), 60),)}, suspensions=(), cost=0, tried=0, fallbacks=())
    validate_opening_release(opening=opening, boundary=Fraction(1))
    with pytest.raises(AssertionError, match="release every voice"):
        validate_opening_release(opening=opening, boundary=Fraction(1, 2))


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_prepared_suspension_sounds_once_and_resolves_after_the_boundary(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "prepared_suspension",
                      "subject_stem": _STEMS[0]}, trace=False)
    plan = result.plan.figurations[0].chordal
    assert plan is not None
    held, = plan.suspensions
    line = [note for note in result.notes if note.voice == held.part]
    sounding, = [note for note in line if note.onset <= held.onset < note.onset + note.duration]
    assert sounding.onset < held.onset and sounding.pitch == held.held
    resolution, = [note for note in line if note.onset == sounding.onset + sounding.duration]
    assert resolution.pitch == held.resolution and held.held - held.resolution in (1, 2)


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_pedal_ostinato_repeats_through_a_change_of_manual_harmony(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "pedal_ostinato",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    pedal = result.scoring.formation.foundation()
    body = result.plan.figurations[1]
    first, second = body.start_bar - 1, body.start_bar
    figures = [tuple((note.onset - start, note.duration, note.pitch) for note in result.notes
                     if note.voice == pedal and start <= note.onset < start + 1) for start in (first, second)]
    assert len(figures[0]) == 3 and figures[0] == figures[1]
    assert body.progression[:2] == (1, 6)
    upper = result.scoring.formation.first_in_order()
    lines = [tuple(note.pitch for note in result.notes if note.voice == upper and start <= note.onset < start + 1)
             for start in (first, second)]
    assert all(lines) and lines[0] != lines[1]


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_contrary_expansion_widens_before_pedal_entry(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "contrary_expansion",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    start = result.plan.figurations[1].start_bar - 1
    opening = [note for note in result.notes if start <= note.onset < start + 1]
    upper = formation.first_in_order()
    high = [n for n in opening if n.voice == upper]
    low = [n for n in opening if n.voice != upper]
    assert len(high) == len(low) == 4
    assert [n.onset for n in high] == [n.onset for n in low]
    assert all(a.pitch < b.pitch for a, b in zip(high, high[1:]))
    assert all(a.pitch > b.pitch for a, b in zip(low, low[1:]))
    assert min(n.onset for n in result.notes if n.voice == formation.foundation()) == start + 1


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_manual_echo_passes_the_subject_before_the_pedal_reply(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "echo_dialogue",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    start = result.plan.figurations[1].start_bar - 1
    upper = formation.first_in_order()
    notes = [note for note in result.notes if start <= note.onset < start + 1]
    call = [note for note in notes if note.voice == upper]
    answer = [note for note in notes if note.voice != upper]
    assert len(call) == len(answer) >= 2
    delay = answer[0].onset - call[0].onset
    assert delay == Fraction(1, 2)
    assert call[-1].onset + call[-1].duration <= answer[0].onset
    assert all(b.onset - a.onset == delay and b.duration == a.duration and a.pitch - b.pitch == 12
               for a, b in zip(call, answer, strict=True))
    assert min(n.onset for n in result.notes if n.voice == formation.foundation()) == start + 1


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
@pytest.mark.parametrize("seed", (1002, 1003))
def check_manual_sequence_transposes_a_running_model_before_pedal_entry(genre: str, seed: int) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": seed, "variant": "manual_sequence",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    body = result.plan.figurations[1]
    start = body.start_bar - 1
    first, second = ([note for note in result.notes if bar <= note.onset < bar + 1]
                     for bar in (start, start + 1))
    assert len(first) == len(second) > 3
    assert body.progression[0] == 1 and body.progression[2] == 5
    step = {2: 1, 7: -1}[body.progression[1]]
    for a, b in zip(first, second, strict=True):
        assert a.voice == b.voice == formation.first_in_order()
        assert a.duration == b.duration and b.onset == a.onset + 1
        assert (b.pitch - a.pitch) * step in (1, 2)
    assert min(note.onset for note in result.notes if note.voice == formation.foundation()) == start + 2


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_pedal_sweep_opens_alone_and_lands_before_the_manuals(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "pedal_solo",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    pedal = result.scoring.formation.foundation()
    opening, body, _ = result.plan.figurations
    seam = body.start_bar - 1
    solo = [note for note in result.notes if note.onset < seam]
    assert opening.lead_part == pedal
    assert opening.progression[-1] == body.progression[0] == 1
    assert solo[0].onset == 0 and {note.voice for note in solo} == {pedal}
    eighth, quarter = Fraction(1, 8), Fraction(1, 4)
    assert solo[0].duration == quarter
    assert {note.duration for note in solo} == {eighth, quarter}
    assert any(note.duration == quarter and 1 <= note.onset < seam - 1 for note in solo)
    assert len({note.pitch for note in solo}) > 5
    assert solo[-1].pitch == solo[0].pitch and solo[-1].duration == Fraction(1, 4)
    assert solo[-1].onset + solo[-1].duration == seam
    assert len({note.voice for note in result.notes if note.onset == seam}) == 4


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_tonic_pedal_sounds_once_under_accelerating_manuals(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "tonic_pedal",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    opening, body, _ = result.plan.figurations
    pedal = formation.foundation()
    seam = body.start_bar - 1
    held, = [note for note in result.notes if note.voice == pedal and note.onset < seam]
    assert held.onset == 0 and held.duration == 2
    assert opening.progression[:2] == (1, 1)
    first, second = ([note for note in result.notes if note.voice == formation.first_in_order()
                      and bar <= note.onset < bar + 1] for bar in (0, 1))
    assert len(first) == 8 and len(second) == 10
    assert min(note.duration for note in second) < min(note.duration for note in first)
    assert len({note.voice for note in result.notes if note.onset == seam}) == 4


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_rhetorical_pause_releases_every_voice_before_the_subject(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "rhetorical_pause",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    chord = [note for note in result.notes if note.onset < 1]
    assert len({note.voice for note in chord}) == 4 and len(chord) == 4
    assert {note.onset for note in chord} == {0}
    duration, = {note.duration for note in chord}
    assert duration in (Fraction(1, 4), Fraction(1, 2))
    restart = [note for note in result.notes if 1 <= note.onset < 2]
    assert restart[0].onset == 1
    assert {note.voice for note in restart} == {result.scoring.formation.first_in_order()}
    assert len(restart) > 4


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_repeated_notes_launch_the_subject_on_beat_two(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "repeated_note",
                      "subject_stem": _stem_with_cell(("1/8", "1/16", "1/16"))}, trace=False)
    first_bar = [note for note in result.notes if note.onset < 1]
    assert len({note.voice for note in first_bar}) == 1
    first, second, third, subject, next_note = first_bar[:5]
    assert first.onset == 0
    assert [first.duration, second.duration, third.duration] == [Fraction(1, 8), Fraction(1, 16), Fraction(1, 16)]
    assert subject.onset == Fraction(1, 4)
    assert first.pitch == second.pitch == third.pitch == subject.pitch
    assert next_note.pitch < subject.pitch


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_trill_opens_the_subject_with_its_upper_neighbour(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "trill_opening",
                      "subject_stem": _STEMS[0]}, trace=False)
    trill = [note for note in result.notes if note.onset < 1]
    assert len(trill) == 7 and len({note.voice for note in trill}) == 1
    principal, neighbour = trill[0].pitch, trill[1].pitch
    assert neighbour - principal in (1, 2)
    assert [note.pitch for note in trill] == [principal, neighbour] * 3 + [principal]
    assert [note.duration for note in trill] == [Fraction(1, 16)] * 4 + [Fraction(1, 8)] * 2 + [Fraction(1, 4)]
    assert trill[-1].onset + trill[-1].duration == Fraction(3, 4)
    subject, = [note for note in result.notes if note.onset == 1]
    assert subject.pitch == principal and subject.voice == trill[0].voice


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_register_opposition_answers_low_before_the_middle_register_run(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "register_opposition",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    high, low, middle = ([n for n in result.notes if bar <= n.onset < bar + 1] for bar in range(3))
    assert {n.voice for n in high + middle} == {formation.first_in_order()}
    assert len({n.voice for n in low}) == 1 and low[0].voice not in (high[0].voice, formation.foundation())
    assert [a.pitch - b.pitch for a, b in zip(high, low, strict=True)] == [24] * len(high)
    assert [a.duration for a in high] == [b.duration for b in low]
    assert low[0].pitch < middle[0].pitch < high[0].pitch
    assert len(middle) > len(high)


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_antiphonal_chords_trade_manuals_before_the_pedal(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "antiphonal_chords",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    start = result.plan.figurations[1].start_bar - 1
    notes = [note for note in result.notes if start <= note.onset < start + 1]
    attacks = sorted({note.onset for note in notes})
    groups = [[note for note in notes if note.onset == at] for at in attacks]
    assert [len(group) for group in groups] == [3, 3, 2]
    upper = formation.first_in_order()
    assert {note.voice for note in groups[0] + groups[-1]} == {upper}
    assert len({note.voice for note in groups[1]}) == 1
    assert groups[1][0].voice not in (upper, formation.foundation())
    assert all(note.onset + note.duration <= next_attack
               for group, next_attack in zip(groups, attacks[1:]) for note in group)
    assert min(note.onset for note in result.notes if note.voice == formation.foundation()) == start + 1


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_proclamation_sustains_the_tonic_until_the_solo_sweep(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "chordal_proclamation",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    chord = [n for n in result.notes if n.onset < 1]
    assert len(chord) == len({n.voice for n in chord}) == 4
    assert all(n.onset == 0 and n.duration == 1 for n in chord)
    assert result.plan.figurations[0].progression[0] == 1
    sweep = [n for n in result.notes if 1 <= n.onset < 2]
    assert len(sweep) > 4 and sweep[0].onset == 1
    assert {n.voice for n in sweep} == {result.scoring.formation.first_in_order()}


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_parallel_flourish_moves_in_thirds_before_the_pedal(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "parallel_flourish",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    start = result.plan.figurations[1].start_bar - 1
    notes = [note for note in result.notes if start <= note.onset < start + 1]
    high = [n for n in notes if n.voice == formation.first_in_order()]
    low = [n for n in notes if n.voice != formation.first_in_order()]
    assert len(high) == len(low) > 3 and len({n.voice for n in low}) == 1
    assert all(a.onset == b.onset and a.duration == b.duration and a.pitch - b.pitch in (3, 4)
               for a, b in zip(high, low, strict=True))
    assert min(n.onset for n in result.notes if n.voice == formation.foundation()) == start + 1


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_fragmented_gestures_exchange_clipped_subject_answers(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "fragmented_gestures",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    seam = result.plan.figurations[1].start_bar - 1
    upper = formation.first_in_order()
    lengths = set()
    for bar in range(seam):
        midpoint = bar + Fraction(1, 2)
        call = [n for n in result.notes if bar <= n.onset < midpoint]
        answer = [n for n in result.notes if midpoint <= n.onset < bar + 1]
        assert (call[0].voice == upper) == (bar % 2 == 0)
        assert call[0].voice != answer[0].voice and answer[0].onset == midpoint
        assert len(call) >= len(answer) >= 2
        assert all(a.duration == b.duration for a, b in zip(call, answer))
        lengths.add(len(answer))
    head = _head_notes(_STEMS[0])
    assert max(lengths) <= head and (len(lengths) > 1 or head == 2), (
        f"answers clip the {head}-note head to lengths {sorted(lengths)}: a head longer than two notes "
        f"must be clipped to more than one length")
    assert {n.voice for n in result.notes if seam <= n.onset < seam + 1} == {formation.foundation()}


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_cadential_feint_diverts_the_dominant_before_the_tonic_run(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "cadential_feint",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    pedal = result.scoring.formation.foundation()
    body = result.plan.figurations[1]
    start = body.start_bar - 1
    assert body.progression[:3] == (5, 6, 1)
    attacks = [[n for n in result.notes if n.onset == start + offset] for offset in range(3)]
    assert [len({n.voice for n in bar}) for bar in attacks] == [4, 4, 1]
    assert {n.voice for n in attacks[-1]} == {pedal}
    assert [n.pitch % 12 for bar in attacks for n in bar if n.voice == pedal] == [9, 10, 2]
    upper = result.scoring.formation.first_in_order()
    before = max((n for n in result.notes if n.voice == upper and start <= n.onset < start + 1),
                 key=lambda n: n.onset)
    after, = [n for n in attacks[1] if n.voice == upper]
    assert before.pitch % 12 == 1 and after.pitch == before.pitch + 1


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_scale_and_chord_alternation_frames_a_single_full_reply(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "scale_chord_alternation",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    body = result.plan.figurations[1]
    start = body.start_bar - 1
    before, chord, after = ([n for n in result.notes if bar <= n.onset < bar + 1]
                             for bar in range(start, start + 3))
    assert body.progression[:3] == (1, 5, 1)
    assert {n.voice for n in before + after} == {formation.first_in_order()}
    assert len(before) == len(after) > 3
    assert len({n.voice for n in chord if n.onset == start + 1}) == 4


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
@pytest.mark.parametrize(("key", "tonic", "fifth"), (("Dm", 2, 9), ("C", 0, 7)))
def check_chromatic_descent_derives_its_endpoints_from_the_key(
    genre: str, key: str, tonic: int, fifth: int,
) -> None:
    result = compose({"genre": genre, "home_key": key, "seed": 1002, "variant": "chromatic_descent",
                      "subject_stem": _STEMS[0]}, trace=False)
    line = [n for n in result.notes if n.onset < 1]
    first, last = line[0], line[-1]
    assert first.onset == 0 and len({n.voice for n in line}) == 1
    assert first.pitch % 12 == tonic and last.pitch % 12 == fifth
    assert all(a.pitch - b.pitch == 1 for a, b in zip(line, line[1:]))
    assert last.duration > first.duration and last.onset + last.duration == 1
    assert any(n.onset == 1 and n.voice == first.voice for n in result.notes)


@pytest.mark.parametrize("genre", roster_genres_of(form="manual_pedal"))
def check_recitative_changes_the_order_of_chord_and_utterance(genre: str) -> None:
    result = compose({"genre": genre, "home_key": "Dm", "seed": 1002, "variant": "recitative_declamation",
                      "subject_stem": _STEMS[0]}, trace=False)
    assert result.scoring is not None and result.scoring.formation is not None
    formation = result.scoring.formation
    seam = result.plan.figurations[1].start_bar - 1
    tonic = [n for n in result.notes if n.onset < 1]
    attacks = {n.onset for n in tonic if n.voice == formation.foundation()}
    assert attacks and min(attacks) > 0
    assert max(n.onset + n.duration for n in tonic if n.onset < min(attacks)) < min(attacks)
    assert any(n.voice == formation.foundation() and n.onset in range(1, seam) for n in result.notes)
    assert {n.voice for n in result.notes if seam <= n.onset < seam + 1} == {formation.foundation()}


@pytest.mark.parametrize("metre", ([12, 16], [3, 4]))
def check_pedal_entrance_refuses_a_metre_other_than_four_four(metre: list[int]) -> None:
    with pytest.raises(AssertionError, match="this form composes in 4/4"):
        resolve(GENRES_DIR, AFFECTS_DIR,
                {"genre": "toccata", "variant": "pedal_entrance", "seed": 1384, "metre": metre})
