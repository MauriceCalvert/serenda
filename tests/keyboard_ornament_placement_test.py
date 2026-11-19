"""Automatic ornament budgets, determinism, and playability."""

from dataclasses import replace
from fractions import Fraction

from common.domain_instrument import VoiceCapability
from common.testing.dto_builders import a_grid, a_note, a_slot
from planner.keyboard_ornament_placement import place_keyboard_ornaments
from weave.weave_rest_window import clip_window


def check_automatic_keyboard_respects_phrase_budget_and_preserves_signed_notes() -> None:
    bar = Fraction(3, 4)
    grid = a_grid(slots=(a_slot(end=4 * bar),))
    notes = [a_note(pitch=pitch, degree=degree, onset=i * bar + Fraction(beat, 4), duration=Fraction(1, 4), voice=0)
             for i in range(4) for beat, (pitch, degree) in enumerate(((72, 1), (76, 3), (79, 5)))]
    signed = replace(a_note(pitch=60, degree=1, onset=Fraction(0), duration=bar, voice=1), ornament="turn")
    notes.append(signed)
    bounds = (48, 84)
    caps = {voice: VoiceCapability(bounds, bounds, None, 1, turn_min_attack_ms=36) for voice in (0, 1)}
    kwargs = dict(bar=bar, bars_per_phrase=2, tempo_bpm=92)
    plain, plain_plan = place_keyboard_ornaments(notes, grid, caps, rate="plain", **kwargs)
    assert plain == notes and plain_plan == []
    moderate, modest_plan = place_keyboard_ornaments(notes, grid, caps, rate="moderate", **kwargs)
    ornate, ornate_plan = place_keyboard_ornaments(notes, grid, caps, rate="ornate", **kwargs)
    assert len(modest_plan) == 2 and all(entry.cost == 1 for entry in modest_plan)
    assert any(entry.cost == 2 for entry in ornate_plan)
    for phrase in range(2):
        assert sum(entry.cost for entry in ornate_plan if entry.host.onset // (2 * bar) == phrase) <= 3
    assert signed in moderate and signed in ornate
    assert len(ornate) > len(moderate) > len(plain)
    assert place_keyboard_ornaments(notes, grid, caps, rate="ornate", **kwargs) == (ornate, ornate_plan)
    impossible = {voice: VoiceCapability(bounds, bounds, None, 1, turn_min_attack_ms=800) for voice in caps}
    unadorned, rejected = place_keyboard_ornaments(notes, grid, impossible, rate="ornate", **kwargs)
    assert not rejected and set(unadorned) == set(notes)


def check_local_checker_window_keeps_the_whole_adjacent_chord() -> None:
    bar = Fraction(3, 4)
    line = a_note(pitch=72, onset=4 * bar, duration=Fraction(1, 4), voice=0, degree=1)
    chord = [line, replace(line, pitch=67, degree=5, grip=True)]
    host = a_note(pitch=76, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=3)
    assert clip_window([host, *chord], (Fraction(0), Fraction(1, 4)), bar) == [host, *chord]
