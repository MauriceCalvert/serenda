"""Rank optional ornaments in a fixed two-voice keyboard score."""

from dataclasses import dataclass
from fractions import Fraction

from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from common.domain import HarmonicGrid, Note
from common.domain_instrument import VoiceCapability
from planner.keyboard_ornament_figures import keyboard_figures
from playability.ornament_timing import attack_spacing_allowed

_DISSONANCES = frozenset({1, 2, 5, 6, 10, 11})
_OCTAVE = 12
_ARRIVAL_REWARD = 3
_MOVING_HAND_REWARD = 2
_LONG_FIGURE_REWARD = 3
_DOWNBEAT_PENALTY = 2
_DESTINATION_REWARD = 1


@dataclass(frozen=True)
class Placement:
    host: Note
    figure: str
    cost: int
    attacks: tuple[Note, ...]
    rank: Fraction


def _rank(
    host: Note, following: Note, other: list[Note], attacks: list[Note], *, cost: int, bar: Fraction,
) -> Fraction:
    end = host.onset + host.duration
    sounding = [note for note in other if note.onset < end and note.onset + note.duration > host.onset]
    dissonant = sum(
        max(Fraction(0), min(Fraction(note.onset + note.duration), Fraction(attack.onset + attack.duration))
            - max(Fraction(note.onset), Fraction(attack.onset)))
        for attack in attacks for note in sounding
        if (attack.pitch - note.pitch if host.voice == 0 else note.pitch - attack.pitch) % _OCTAVE in _DISSONANCES
    )
    return Fraction(
        _ARRIVAL_REWARD * int(following.onset == end)
        + _MOVING_HAND_REWARD * int(len(sounding) <= 1)
        + _LONG_FIGURE_REWARD * (cost - 1)
        - _DOWNBEAT_PENALTY * int(host.onset % bar == 0)
    ) - dissonant / Fraction(host.duration)


def _candidates(
    notes: list[Note], grid: HarmonicGrid, capabilities: dict[int, VoiceCapability],
    *, bar: Fraction, tempo_bpm: int, ornate: bool,
) -> list[Placement]:
    voices = {voice: sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset) for voice in capabilities}
    candidates = []
    for voice, line in voices.items():
        other = voices[1 - voice]
        capability = capabilities[voice]
        for host, following in zip(line[1:], line[2:]):
            for figure, cost, attacks in keyboard_figures(host, following, grid, ornate=ornate):
                if not all(capability.allows(n.pitch) and attack_spacing_allowed(
                    duration=n.duration, tempo_bpm=tempo_bpm, minimum_ms=capability.turn_min_attack_ms
                ) for n in attacks):
                    continue
                rank = _rank(host, following, other, attacks, cost=cost, bar=bar)
                if figure == "Springer":
                    rank += _DESTINATION_REWARD
                if rank > 0:
                    candidates.append(Placement(host, figure, cost, tuple(attacks), rank))
    return candidates


def place_keyboard_ornaments(
    notes: list[Note], grid: HarmonicGrid, capabilities: dict[int, VoiceCapability],
    *, rate: str, bar: Fraction, bars_per_phrase: int, tempo_bpm: int,
) -> tuple[list[Note], list[Placement]]:
    """Budget ranked sites per phrase, with at most one figure per bar across the two hands."""
    budget = OPTIONAL_ORNAMENT_LIMITS[rate]
    if not budget:
        return notes, []
    assert set(capabilities) == {0, 1} and bars_per_phrase > 0
    candidates = _candidates(notes, grid, capabilities, bar=bar, tempo_bpm=tempo_bpm, ornate=rate == "ornate")
    candidates.sort(key=lambda item: (-item.rank, item.host.onset, item.host.voice, item.figure))
    remaining: dict[int, int] = {}
    used_bars: set[int] = set()
    used_figures: set[tuple[int, str]] = set()
    accepted = []
    for candidate in candidates:
        bar_index = candidate.host.onset // bar
        phrase = bar_index // bars_per_phrase
        motif = (phrase, candidate.figure)
        if bar_index in used_bars or motif in used_figures or candidate.cost > remaining.get(phrase, budget):
            continue
        remaining[phrase] = remaining.get(phrase, budget) - candidate.cost
        used_bars.add(bar_index)
        used_figures.add(motif)
        accepted.append(candidate)
    by_host = {entry.host: entry.attacks for entry in accepted}
    surface = [attack for note in notes for attack in by_host.get(note, (note,))]
    return sorted(surface, key=lambda n: (n.onset, n.voice)), sorted(accepted, key=lambda entry: entry.host.onset)
