"""The solo line's WOVEN SURFACE (S4e, `docs/Tier3_Design/cello_prelude.md` S21).

The two strands are PLACED at their own slots and the harmony fills what is left, so the gate is not
whether a line could be found -- under this design one always can, and `check_every_seed_draws` states
that as a law rather than a hope -- but whether the surface came out as the model's own weave: the bass
on the slots it takes, the top on the slots it takes, and a chord tone as often as the model states one
there.

THE GATE COMPARES LIKE WITH LIKE. Each realised share is held to the model's own, widened to two standard
errors at the model's OWN count (a Wilson interval), exactly as the bass's and the top's gates are. What
is measured is the share of windows in which a slot sounds the window's lowest or highest note, which is
what the mine counted to make the table.
"""
from __future__ import annotations

import functools

import pytest

from composition_model.solo_line_bass import draw_bass
from composition_model.solo_line_bass_grammar import load_bass_grammar
from composition_model.solo_line_clock import clock
from composition_model.solo_line_close import final_sonority
from composition_model.solo_line_top import draw_top
from composition_model.solo_line_top_grammar import load_top_grammar
from composition_model.solo_line_weave import draw_weave
from composition_model.solo_line_windows import apex_seat, grounds
from tests.solo_line_fixtures import (CASES, COMPASS, DRAWS, HOLD_WINDOWS, MODELS, drawn_grid,
                                      plan_of, wilson)
from composition_model.solo_line_tiles import natural, scale
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key
from theory.metre import bar_length

_PITCH_CLASSES = 12
_STEPS = 7
_WEAVE_DRAWS = 40          # the per-slot gates pool windows, so they need far fewer pieces than DRAWS


@functools.lru_cache(maxsize=None)
def _drawn(bwv: str, home_key: str, draws: int):
    """`draws` woven surfaces of one model in one key, with the plan they were drawn on.

    A surface covers every bar of the piece but its LAST, exactly as the Form composes it: the final bar
    is the stated final sonority (S6a), not a figure."""
    plan = plan_of(bwv, home_key)
    length = bar_length(plan.metre)
    bass_grammar, top_grammar = load_bass_grammar(slice_name=MODELS), load_top_grammar(slice_name=MODELS)
    out = []
    for seed in range(draws):
        grid, rng = drawn_grid(plan, seed)
        bass = draw_bass(plan=plan, grid=grid, bar_length=length, grammar=bass_grammar,
                         compass=COMPASS, rng=rng)
        drawn = clock(grounds=grounds(plan=plan, grid=grid, bass=bass[:-1], bar_length=length),
                      plan=plan, bass=bass[:-1],
                      per_bar=plan.figure.windows_per_bar(length), rng=rng)
        top = draw_top(plan=plan, grid=grid, bass=bass[:-1], bar_length=length, grammar=top_grammar,
                       compass=COMPASS, apex_midi=apex_seat(apex=plan.apex, grid=grid, bar_length=length,
                                                            band=top_grammar.band, compass=COMPASS),
                       rng=rng)
        close = final_sonority(plan=plan, grid=grid, anchor=bass[-1], bar_length=length)
        out.append((bass, top, draw_weave(plan=plan, grid=grid, bass=bass[:-1], top=top,
                                          bar_length=length, drawn=drawn, hold=HOLD_WINDOWS,
                                          rng=rng), grid))
    assert close is not None
    return plan, tuple(out)


def _windows(plan, surfaces) -> list[tuple]:
    """Every figure window of every surface, as its own notes in slot order."""
    slots = plan.weave.slots
    return [woven.notes[i:i + slots] for _bass, _top, woven, _grid in surfaces
            for i in range(0, len(woven.notes), slots)]


def _free(plan, surfaces) -> list[tuple]:
    """Every figure window that was NOT holding the piece's principal figure (#0513).

    THE PER-SLOT GATES BELOW GOVERN THE FREE DRAW AND ONLY IT. A held window does not consult the
    model's per-slot table at all -- the figure says what each slot sounds and the window re-voices it
    -- so pooling both populations reads two generators as one. That is not the gate being loosened:
    it is #0513's own finding, that reproducing the per-slot MARGINAL at every window is the defect,
    arriving at the test that used to require it. What a held window must do instead is asserted in
    `solo_line_weave_figure_test`, slot by slot and with its own refusals."""
    slots = plan.weave.slots
    return [woven.notes[index * slots:(index + 1) * slots]
            for _bass, _top, woven, _grid in surfaces
            for index, holding in enumerate(woven.held) if not holding]


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_seed_draws_a_surface(bwv: str, home_key: str) -> None:
    """THE S4e LAW. Nothing in a woven surface has to REACH anything -- the strands are placed and the
    harmony fills the rest -- so no seed can fail for want of a line. Under S4d this was the piece's
    commonest refusal: BWV 1009 in F carried no line for 102 of 200 seeds at master and 111 after S3i."""
    plan, surfaces = _drawn(bwv, home_key, DRAWS)
    assert len(surfaces) == DRAWS, f"{bwv}: {len(surfaces)} of {DRAWS} seeds drew a surface"
    per_bar = plan.figure.windows_per_bar(bar_length(plan.metre)) * plan.weave.slots
    for _bass, _top, woven, _grid in surfaces:
        assert len(woven.notes) == (plan.bars - 1) * per_bar, (
            f"{bwv}: {len(woven.notes)} notes for the {plan.bars - 1} DRAWN bars of {per_bar} slots")
        assert all(a.onset < b.onset for a, b in zip(woven.notes, woven.notes[1:])), (
            "the surface is not in time order")
        assert len(woven.held) * plan.weave.slots == len(woven.notes), (
            f"{bwv}: a hold mask of {len(woven.held)} windows over {len(woven.notes)} notes")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_every_note_sits_between_its_windows_anchors(bwv: str, home_key: str) -> None:
    """Every note of a window lies between the bar's bass anchor and that window's own roof, inclusive:
    the two strands ARE the window's register and the arpeggiation is what fits inside it."""
    plan, surfaces = _drawn(bwv, home_key, _WEAVE_DRAWS)
    length = bar_length(plan.metre)
    for bass, top, woven, grid in surfaces:
        # NATURAL pitches on both sides: the line is written on its key's own scale and the grid raises
        # what each chord declares only when the line is spelled, so a planned anchor of C#3 is seated as
        # the C3 the line writes. Comparing a natural note to a raised plan compares two alphabets.
        ground = {g.bar: g for g in grounds(plan=plan, grid=grid, bass=bass[:-1], bar_length=length)}
        for index, window in enumerate(_windows(plan, [(bass, top, woven, grid)])):
            roof, floor = top[index], ground[top[index].bar]
            ceiling = natural(roof.midi, floor.key, floor.raised)
            assert min(n.midi for n in window) >= floor.anchor, (
                f"{bwv}: bar {roof.bar} window {roof.figure} goes under its bass anchor {floor.anchor}")
            assert max(n.midi for n in window) <= ceiling, (
                f"{bwv}: bar {roof.bar} window {roof.figure} reaches "
                f"{max(n.midi for n in window)} over its roof {ceiling}")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_the_strands_sit_on_the_slots_the_model_gives_them(bwv: str, home_key: str) -> None:
    """THE S4e GATE. Per slot, how often it sounds the window's lowest note and how often its highest,
    against the model's own `weave.rows` widened to two standard errors at the model's count."""
    plan, surfaces = _drawn(bwv, home_key, _WEAVE_DRAWS)
    windows = _free(plan, surfaces)
    for row in plan.weave.rows:
        low = sum(1 for w in windows if w[row.slot].midi == min(n.midi for n in w))
        high = sum(1 for w in windows if w[row.slot].midi == max(n.midi for n in w))
        for realised, share, name in ((low, row.bass_share, "bass"), (high, row.top_share, "top")):
            band = wilson(round(share * row.notes), row.notes)
            got = realised / len(windows)
            assert band[0] <= got <= band[1], (
                f"{bwv} slot {row.slot}: the {name} sounds there {got:.3f} of the time, outside the "
                f"model's [{band[0]:.3f}, {band[1]:.3f}] read off {row.notes} of its own notes")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_a_slot_states_the_chord_as_often_as_the_model_does(bwv: str, home_key: str) -> None:
    """Per slot, the share of notes that are a chord tone of the bar's own chord, against the model's.
    Slot 3 of BWV 1007 collapses to 0.487 where its downbeat is 0.890 -- that is where the passing notes
    go, and a surface that flattened it would have lost the figure's own shape."""
    plan, surfaces = _drawn(bwv, home_key, _WEAVE_DRAWS)
    seen: list[list[bool]] = [[] for _row in plan.weave.rows]
    for _bass, _top, woven, grid in surfaces:
        for window in _free(plan, [(_bass, _top, woven, grid)]):
            for slot, note in enumerate(window):
                seen[slot].append(_states_the_chord(note=note, grid=grid))
    for row in plan.weave.rows:
        stated = sum(row.member(m) for m in ("root", "third", "fifth", "seventh"))
        band = wilson(stated, row.notes)
        got = sum(seen[row.slot]) / len(seen[row.slot])
        assert band[0] <= got <= band[1], (
            f"{bwv} slot {row.slot}: a chord tone {got:.3f} of the time, outside the model's "
            f"[{band[0]:.3f}, {band[1]:.3f}] read off {row.notes} of its own notes")


def _states_the_chord(*, note, grid) -> bool:
    """Whether the note states the triad or the seventh of the chord sounding under it.

    Read off the GRID and the note's own degree, never off the generator: the line is written in natural
    pitches, so the test is diatonic -- the note's degree against the chord root's, 0/2/4 for the triad
    and 6 for the seventh, exactly as the mine counts a slot's members."""
    found = slot_at(grid=grid, onset=note.onset)
    key = parse_key(found.local_key)
    rel = (found.root_pc - key[0]) % _PITCH_CLASSES
    root_class = scale(key).index(rel)
    return (note.degree - 1 - root_class) % _STEPS in (0, 2, 4, 6)


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_no_window_restates_its_own_last_pitch(bwv: str, home_key: str) -> None:
    """THE REPEAT LAW at the grain the deal owns it (#0491): inside a figure window, no slot sounds
    what the slot before it sounded.

    A repeat is not forbidden -- the family writes 13 runs of two in 2283 onsets -- it is forbidden
    where it is not a SEAM. A figure window is a beat (BWV 1009) or a half bar (BWV 1007), so the
    only repeat this law leaves is one that straddles the metrical boundary 11 of Bach's 13 sit on.
    The ONE exception the deal states in its own docstring is a window boxed in by two strands with
    no interior seat: it must restate one of them, and it restates the neighbour whose other side is
    inside the window, so the link cannot reach an edge."""
    plan, surfaces = _drawn(bwv, home_key, _WEAVE_DRAWS)
    windows = _windows(plan, surfaces)
    inner = [(index, a, b) for window in windows
             for index, (a, b) in enumerate(zip(window, window[1:])) if a.midi == b.midi]
    assert len(inner) <= len(windows) // 100, (
        f"{bwv}: {len(inner)} windows restate a pitch inside themselves; the deal admits only the "
        f"boxed two-seat window")
    assert all(index + 2 < plan.weave.slots for index, _a, _b in inner), (
        f"{bwv}: a within-window repeat reaches the window's last slot, where it can chain with the "
        f"boundary repeat that follows and make a run of three")


@pytest.mark.parametrize("bwv, home_key", CASES)
def check_no_pitch_sounds_three_times_running(bwv: str, home_key: str) -> None:
    """THE LAW THE CHECKER FAILS A PIECE ON (#0491), asserted on the generator: a stopped pitch
    sounds three times running 0 of 2283 onsets in BWV 1007/1008/1009, and no pitch four times.

    The weave satisfies both by construction rather than by rate, so this is stated as ZERO and not
    as a band: a window states no repeat off its own edge, and a boundary repeat joins two onsets."""
    plan, surfaces = _drawn(bwv, home_key, _WEAVE_DRAWS)
    for _bass, _top, woven, _grid in surfaces:
        midis = [n.midi for n in woven.notes]
        runs = [i for i, (a, b, c) in enumerate(zip(midis, midis[1:], midis[2:])) if a == b == c]
        assert not runs, (
            f"{bwv}: MIDI {midis[runs[0]]} sounds three times running from note {runs[0]}")
