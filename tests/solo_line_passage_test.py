"""The passage engine's SURFACE, read off the emitted notes (`docs/Tier3_Design/violin_prelude.md` S11.3, S11.5,
S11.10 step 5, S11.12), for every genre on the engine (the harness, `tests/solo_line_frame_fixtures.py`: the summits,
the registered bars and the PEDAL pieces are the genre's expectation file's).

Every gate placement composed through the Form's own hooks and render on the compose's own content stream, and its
notes read as a listener's score would be:

  * the summit: D the lowest note on slot 1 and T on the next downbeat; the summit's run rising by step to the apex
    and falling by step from it; the apex the piece's unique maximum; the bar the genre's table in every gate key
    and metre (the violin's: S11.5's);
  * the opening comes back note for note; the last bar sounds one pitch at a time, its last note held;
  * the engine states the frame's draw in the trace, which a pre-registration reads (S11.12);
  * the registered bars: each pin passage's first bar, and the openings, as the design wrote them (S11.12);
  * the grain is stated twice (the genre's `base_subdivision:`, passages.yaml's `grain`): a brief counting another
    grain than the surface lays refuses.

The Q4 opening CLASS (S11.3) is held on Bach under each genre's span and head lengths: it accepts 1009/1 bar 1 and
1006/1 bars 1-2 and rejects 1007/1 bar 1, 1010/1 bar 1, a one-octave fall, and a fall that puts T on a beat head
(condition 6 alone). Every gate head meets it, with no x-step-x.

THE PEDAL UNIT FIXTURE (no seed), under each genre declaring `pedal`: its PEDAL pieces on a fixed walk (`first_walk`),
through the real grid, the surface and the checker: error-clean, their open-string PEDALs refused by
`literal_repeat` without P1 and spared with it; the stopped piece's departure PEDAL a semitone down, on a stopped
string, refused by the checker and by the surface's own backstop (the violin's: G and B minor; G's departure on a
stopped G#4).
"""
from __future__ import annotations

import functools
import random
from dataclasses import replace
from fractions import Fraction

import pytest


from checker.pair_scope import formation_scope
from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults
from common.domain import DramaturgicArc, FramePlan, Note
from common.formation_load import load_formation
from common.note_event import midi_name
from composition_model.solo_line_passage import backstop
from composition_model.solo_line_passage_gesture import head_bars, head_faults
from composition_model.solo_line_frame_walk import realised_triad
from tests.solo_line_frame_fixtures import (GENRES, Combination, PassageGenre, Registered, combination_draw,
                                            declarers, declaring, drawn_placements, each_genre, each_placement,
                                            gate_placements, place, placement_of)
from tests.solo_line_passage_fixtures import (FORM, EngineLine, compose_stream, engine_line, fixed_line, rules,
                                              scoring_of)
from theory.harmony_scale import parse_key
from theory.metre import bar_length
from tracer import NullTracer

_STEP = (1, 2)                     # semitones: a scale step


@functools.lru_cache(maxsize=None)
def _composed(genre: PassageGenre, index: int) -> tuple[str, FramePlan, EngineLine]:
    key, draw, plan = drawn_placements(genre)[index]
    return key, plan, engine_line(genre, draw=draw, home_key=key, content=compose_stream(draw))


def _bars(plan: FramePlan, notes: list[Note]) -> list[list[Note]]:
    bar = bar_length(metre=plan.draw.metre)
    return [[n for n in notes if n.onset // bar == number] for number in range(plan.walk.bars)]


def _phase(plan: FramePlan, name: str) -> tuple[int, int]:
    return next((p.first_bar, p.last_bar) for p in plan.walk.phases if p.name == name)


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_summit_is_a_run_to_the_apex_over_d_resolving_to_v(genre: PassageGenre, index: int) -> None:
    key, plan, line = _composed(genre, index)
    bars = _bars(plan, line.notes)
    summit, _last = _phase(plan, "summit")
    pitches = [n.pitch for n in bars[summit - 1]]
    peak = 1 + genre.expected.surface.summit_run[plan.draw.metre]   # the apex's index: the run climbs from slot 2
    assert pitches[0] == plan.dominant == min(pitches) and bars[summit][0].pitch == plan.tonic == min(
        n.pitch for n in bars[summit]), f"{key}: D is not lowest on the summit's slot 1, or T on the next downbeat"
    assert all(b - a in _STEP for a, b in zip(pitches[1:peak + 1], pitches[2:peak + 1])) and (
        pitches[peak] - pitches[peak + 1] in _STEP)
    assert pitches[peak] == plan.apex and [n.pitch for n in line.notes].count(plan.apex) == 1 and max(
        n.pitch for n in line.notes) == plan.apex, f"{key}: the apex {midi_name(plan.apex)} is not the unique maximum"
    assert tuple(midi_name(p) for p in pitches) == genre.expected.summits[key][plan.draw.metre]


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_opening_returns_and_the_last_bar_rises_one_pitch_at_a_time(genre: PassageGenre, index: int) -> None:
    key, plan, line = _composed(genre, index)
    bars = _bars(plan, line.notes)
    head, ret = _phase(plan, "head"), _phase(plan, "return")
    assert [[n.pitch for n in b] for b in bars[head[0] - 1:head[1]]] == [
        [n.pitch for n in b] for b in bars[ret[0] - 1:ret[1]]], f"{key}: the return is not the opening"
    last = bars[-1]
    assert len({n.onset for n in last}) == len(last) and all(
        n.duration == genre.expected.surface.grain for n in last[:-1]) and (
        last[-1].onset + last[-1].duration == bar_length(metre=plan.draw.metre) * plan.walk.bars)
    assert last[0].pitch == plan.tonic and last[-1].pitch == plan.tonic + rules(genre).span


@pytest.mark.parametrize("genre, index", each_placement())
def check_the_engine_states_its_frame_in_the_trace(genre: PassageGenre, index: int) -> None:
    _key, plan, line = _composed(genre, index)
    draws = [t for t in line.trace if t.startswith("L1 Frame draw:")]
    assert len(draws) == 1 and f"seed {plan.draw.seed} {plan.draw.mode}," in draws[0]
    assert any(t.startswith("L1 Frame placed:") for t in line.trace) and any(
        t.startswith("L1 Surface:") for t in line.trace)


@pytest.mark.parametrize("genre", each_genre())
def check_a_brief_at_a_grain_the_surface_does_not_lay_refuses(genre: PassageGenre) -> None:
    """The grain is stated twice, the genre's `base_subdivision:` and passages.yaml's `grain`: a brief counting any
    other grain than the one the surface lays refuses before a walk is drawn (A007 held by assert)."""
    _key, plan, line = _composed(genre, 0)
    assert rules(genre).surface.grain * line.brief.base_subdivision == 1, (
        "the committed genre and surface state one grain")
    brief = replace(line.brief, base_subdivision=line.brief.base_subdivision * 2)
    bars = plan.walk.bars
    with pytest.raises(AssertionError, match="one grain is stated twice"):
        FORM.build_spans(brief=brief, pair=None, scoring=scoring_of(genre),
                         arc=DramaturgicArc(climax_bar=1, tension_curve=[0.0] * bars, register_apex={}),
                         cadences=[], key_journey=[], total_bars=bars, content_rng=random.Random(0),
                         tracer=NullTracer(), register_frame=None)


def _each_registered() -> list[object]:
    return [pytest.param(genre, registered, id=f"{genre.stem}-combination{i}") for genre in GENRES
            for i, registered in enumerate(genre.expected.registered)]


@pytest.mark.parametrize("genre, registered", _each_registered())
def check_the_registered_bars_are_s11_12s(genre: PassageGenre, registered: Registered) -> None:
    """S11.12's pre-registered bars: what a seed composed when the seed drew only its frame's pools. A slice that
    now draws its lengths and figures too composes each seed differently, which ruling V2-3 accepted
    (violin_prelude.md S13.7: a seed is not a promise of a piece), so it holds no registered bars to check."""
    frame = rules(genre)
    if frame.surface.figure_rules is not None or frame.lengths:
        pytest.skip(f"{genre.slice} draws its lengths and figures (V2-3): S11.12's registered bars are V1's record")
    draw = combination_draw(genre, registered.combination)
    plan = place(genre, draw=draw, home_key=registered.key)
    bars = _bars(plan, engine_line(genre, draw=draw, home_key=registered.key, content=compose_stream(draw)).notes)
    for number, notes in registered.bars.items():
        assert tuple(midi_name(n.pitch) for n in bars[number - 1]) == notes, f"{registered.key} bar {number}"


# ------------------------------------------------------------------------------------------ the Q4 opening class
def _line(first: Fraction, spans: list[tuple[int, Fraction]]) -> list[tuple[Fraction, Fraction, int]]:
    out, onset = [], first
    for pitch, length in spans:
        out.append((onset, length, pitch))
        onset += length
    return out


_SIXTEENTH, _EIGHTH = Fraction(1, 16), Fraction(1, 8)


def _sixteenths(pitches: list[int], first: Fraction = Fraction(0)) -> list[tuple[Fraction, Fraction, int]]:
    return _line(first, [(p, _SIXTEENTH) for p in pitches])


_C, _E, _G, _EB, _B = (0, 4, 7), (4, 8, 11), (7, 11, 2), (3, 7, 10), (11, 3, 6)
# Bach's own openings (canonical.db, one line; `scratchpad/build/step5/extract_heads.py`): (notes, T, triad, metre,
# the next bar's first pitch).
_BACH = {
    "1009/1 bar 1": (_line(Fraction(0), [(60, _EIGHTH)]) + _sixteenths([59, 57, 55, 53, 52, 50, 48, 43, 40, 43],
                                                                      _EIGHTH), 36, _C, (3, 4), 36),
    "1006/1 bars 1-2": (_line(_EIGHTH, [(88, _SIXTEENTH), (87, _SIXTEENTH), (88, _EIGHTH), (83, _EIGHTH),
                                        (80, _EIGHTH), (83, _EIGHTH), (76, _SIXTEENTH), (78, _SIXTEENTH),
                                        (76, _SIXTEENTH), (75, _SIXTEENTH), (76, _EIGHTH), (71, _EIGHTH),
                                        (68, _EIGHTH), (71, _EIGHTH)]), 64, _E, (3, 4), 64),
    "1007/1 bar 1": (_sixteenths([43, 50, 59, 57, 59, 50, 59, 50] * 2), 43, _G, (4, 4), 43),
    "1010/1 bar 1": (_line(Fraction(0), [(p, _EIGHTH) for p in (39, 63, 58, 55, 58, 51, 55, 46)]), 39, _EB, (4, 4), 39),
    "a one-octave fall": (_sixteenths([71, 68, 66, 64, 63, 61, 59, 61, 63, 64, 66, 68]), 59, _B, (3, 4), 59),
    "T on a beat head": (_sixteenths([83, 78, 75, 71, 59, 63, 66, 63, 59, 63, 66, 63]), 59, _B, (3, 4), 59),
}
_ACCEPTED = ("1009/1 bar 1", "1006/1 bars 1-2")
_CONDITION_SIX = "T on a beat head"          # S11.3: it fails condition 6 and nothing else
_LENGTH = 5                                  # S11.3 condition 5: the head lasts one of the drawn lengths


def _each_bach() -> list[object]:
    return [pytest.param(genre, name, id=f"{genre.stem}-{name}") for genre in GENRES for name in sorted(_BACH)]


@pytest.mark.parametrize("genre, name", _each_bach())
def check_the_opening_class_accepts_and_rejects_bach(genre: PassageGenre, name: str) -> None:
    notes, tonic, triad, metre, following = _BACH[name]
    lengths = rules(genre).heads.get(metre, ())       # a metre the genre does not draw has no head length in the class
    faults = head_faults(notes=notes, tonic=tonic, triad=frozenset(triad), span=rules(genre).span, metre=metre,
                         lengths=lengths, following=following)
    if name in _ACCEPTED:
        assert not faults, f"{name} must be accepted, but fails conditions {faults}"
        return
    drawn = metre in rules(genre).heads                # a metre the genre does not draw fails condition 5 anyway
    assert faults and (drawn or set(faults) - {_LENGTH}), (
        f"{name} must be rejected by the opening class on more than its length, fails {faults}")
    assert name != _CONDITION_SIX or faults == [6], f"{name} must fail condition 6 alone, fails {faults}"


def _each_gate_head() -> list[object]:
    """Each gate key x each (metre, head) of the genre's head pool; id `<stem>-<head>-<key>`, the metre added where
    the genre draws more than one."""
    params: list[object] = []
    for genre in GENRES:
        heads = genre.expected.rules.heads
        params += [pytest.param(genre, metre, head, key, id=f"{genre.stem}-{head}-{key}" + (
            "" if len(heads) == 1 else f"-{metre[0]}{metre[1]}")) for key in genre.expected.gate
            for metre, lengths in heads.items() for head in lengths]
    return params


@pytest.mark.parametrize("genre, metre, head, key", _each_gate_head())
def check_every_gate_head_is_the_class_with_no_x_step_x(genre: PassageGenre, metre: tuple[int, int], head: int,
                                                        key: str) -> None:
    combination: Combination = next(c for c in genre.expected.combinations
                                    if c.mode == parse_key(key)[1] and c.metre == metre and c.head == head)
    plan = place(genre, draw=combination_draw(genre, combination), home_key=key)
    bar, grain = bar_length(metre=plan.draw.metre), rules(genre).surface.grain
    pitches = [p for b in head_bars(key=key, tonic=plan.tonic, span=rules(genre).span,
                                    figure=rules(genre).surface.heads[metre][head], grain=grain, bar=bar) for p in b]
    triad = realised_triad(key=key, root=plan.tonic % 12)
    assert not head_faults(notes=_line(Fraction(0), [(p, grain) for p in pitches]), tonic=plan.tonic, triad=triad,
                           span=rules(genre).span, metre=plan.draw.metre, lengths=rules(genre).heads[metre],
                           following=plan.tonic)
    assert not [i for i in range(len(pitches) - 2) if pitches[i] == pitches[i + 2] and
                0 < abs(pitches[i + 1] - pitches[i]) <= 2], f"{key} h{head}: an x-step-x in {pitches}"


# ------------------------------------------------------------------------------------------ the PEDAL unit fixture
def _plan(genre: PassageGenre, placement: object) -> FramePlan:
    key, combination = placement_of(placement)
    return place(genre, draw=combination_draw(genre, combination), home_key=key)


def _each_pedal_piece() -> list[object]:
    return [pytest.param(genre, piece, id=f"{genre.stem}-{key}-{combination.timing}-{combination.head}")
            for genre in declarers("pedal") for piece in genre.expected.must_reject["pedal"]["pieces"]
            for key, combination in (placement_of(piece),)]


@pytest.mark.parametrize("genre, piece", _each_pedal_piece())
def check_the_pedal_pieces_on_a_fixed_walk_pass_the_checker_with_p1(genre: PassageGenre, piece: str) -> None:
    plan, scoring = _plan(genre, piece), scoring_of(genre)
    key = plan.home_key
    notes, grid = fixed_line(genre, plan)
    kwargs = dict(notes=notes, metre=plan.draw.metre, voice_ranges=scoring.voice_compass(), harmonic_grid=grid,
                  pairs=formation_scope(load_formation("solo_1")), cadence_onsets=())
    assert not [f for f in _check_piece(open_strings=scoring.voice_open_strings(), **kwargs) if f.severity == "error"]
    assert any(f.kind == "literal_repeat" for f in _check_piece(open_strings=None, **kwargs)), (
        f"{key}: without P1 the open-string PEDAL is a literal repeat -- if it is not, the fixture tests nothing")


@pytest.mark.parametrize("genre", declaring("pedal"))
def check_the_stopped_pedal_is_refused_by_the_checker_and_the_backstop(genre: PassageGenre) -> None:
    plan, scoring = _plan(genre, genre.expected.must_reject["pedal"]["stopped"]), scoring_of(genre)
    notes, _grid = fixed_line(genre, plan)
    first, last = _phase(plan, "M2")
    bar = bar_length(metre=plan.draw.metre)
    pedal = [n for n in notes if first - 1 <= n.onset // bar < last]
    assert {n.pitch for n in pedal} & genre.open_strings, "the departure's PEDAL is on an open string"
    backstop(notes=pedal, metre=plan.draw.metre, open_strings=genre.open_strings)
    stopped = [replace(n, pitch=n.pitch - 1) for n in pedal]
    assert not {n.pitch for n in stopped} & genre.open_strings
    faults = _check_piece(notes=stopped, metre=plan.draw.metre, voice_ranges=scoring.voice_compass(),
                         pairs=formation_scope(load_formation("solo_1")), open_strings=scoring.voice_open_strings(),
                         cadence_onsets=())
    assert any(f.kind == "literal_repeat" and f.severity == "error" for f in faults)
    with pytest.raises(AssertionError, match="closed a loop the literal-repeat gate refuses"):
        backstop(notes=stopped, metre=plan.draw.metre, open_strings=genre.open_strings)
