"""Rank optional ornaments against the sounding score and budget them by phrase."""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from common.domain import HarmonicGrid, Note
from common.domain_instrument import VoiceCapability
from planner.keyboard_ornament_figures import placement_figures
from playability.ornament_timing import attack_spacing_allowed
from theory.voice_line import voice_lines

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
    *, bar: Fraction, tempo_bpm: int, ornate: bool, eligible: Callable[[Note], bool],
) -> list[Placement]:
    voices = voice_lines(notes=notes)
    onsets = Counter((n.voice, n.onset) for n in notes)
    candidates = []
    for voice, line in voices.items():
        other = [n for n in notes if n.voice != voice]
        capability = capabilities[voice]
        for host, following in zip(line[1:], line[2:]):
            if onsets[voice, host.onset] != 1 or not eligible(host):
                continue
            for figure, cost, attacks, minimum_ms in placement_figures(host, following, grid, capability, ornate=ornate):
                if not all(capability.allows(n.pitch) and attack_spacing_allowed(
                    duration=n.duration, tempo_bpm=tempo_bpm, minimum_ms=minimum_ms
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
    *, rate: str, bar: Fraction, tempo_bpm: int, bars_per_phrase: int = 4,
    eligible: Callable[[Note], bool] = lambda _note: True,
    admits: Callable[[list[Note], Placement], bool] = lambda _notes, _entry: True,
    phrase_at: Callable[[Fraction], int] | None = None,
) -> tuple[list[Note], list[Placement]]:
    """Budget ranked sites per phrase, with at most one figure per bar across the two hands."""
    budget = OPTIONAL_ORNAMENT_LIMITS[rate]
    if not budget:
        return notes, []
    assert bars_per_phrase > 0 and tempo_bpm > 0 and bar > 0
    candidates = _candidates(notes, grid, capabilities, bar=bar, tempo_bpm=tempo_bpm, ornate=rate == "ornate", eligible=eligible)
    candidates.sort(key=lambda item: (-item.rank, item.host.onset, item.host.voice, item.figure))
    remaining: dict[int, int] = {}
    used_bars: set[int] = set()
    used_figures: set[tuple[int, str]] = set()
    accepted = []
    surface = notes
    for candidate in candidates:
        bar_index = candidate.host.onset // bar
        phrase = bar_index // bars_per_phrase if phrase_at is None else phrase_at(Fraction(candidate.host.onset))
        motif = (phrase, candidate.figure)
        if bar_index in used_bars or motif in used_figures or candidate.cost > remaining.get(phrase, budget):
            continue
        if not admits(surface, candidate):
            continue
        surface = [attack for note in surface for attack in (candidate.attacks if note is candidate.host else (note,))]
        remaining[phrase] = remaining.get(phrase, budget) - candidate.cost
        used_bars.add(bar_index)
        used_figures.add(motif)
        accepted.append(candidate)
    return sorted(surface, key=lambda n: (n.onset, n.voice)), sorted(accepted, key=lambda entry: entry.host.onset)
