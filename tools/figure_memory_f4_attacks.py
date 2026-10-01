"""figure_memory_f4_attacks -- F4's statistic: the slower voice's weak attacks (figure_memory.md sec 2.1 F4).

Harvested from the beat-parallels archive's (a) (`_archive/beat-parallels/c2b_bach/gcore.py:159-244`, the
top-note convention, the slower voice chosen per bar) and its tallies (`report.py:27-61`, `report2.py:23-31`):
  * THE SLOWER VOICE of a bar is the one with FEWER distinct onsets in it; a bar where the two tie has none and
    contributes no attack (`gcore.py:220-234`);
  * an ATTACK is an onset t of the slower voice (in a bar where it is slower) while the faster voice sounds; it is
    WEAK unless `theory.metre.is_strong_beat_onset(t)`, and AT A WEAK BEAT when t also lies on the beat grid
    (`theory.metre.beat_length`);
  * its RANK is the interval class of the slower voice's top attacked note s against the faster voice's top
    sounding note f: imperfect, perfect ({0, 7}) or dissonant (outside the consonant classes);
  * a dissonant attack is HELD when s still sounds at the faster voice's next onset t_n (the stored inter-onset
    length), and RESOLVED when, held, the faster voice STEPS there (f -> f_n moves 1..2 semitones) into a
    consonance with s. Held and not resolved is the refused shape (`report.py:57-61`).
A pure function of the surface (`figure_memory_f4_surface`), so the M1.1 reporter reads ours through it unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable

from common.constants_piece import (PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_OCTAVE_SEMITONES,
                                    PIECE_PERFECT_SEMITONE_CLASSES, PIECE_STEP_MAX_SEMITONES)
from figure_memory_f4_surface import Surface
from theory.metre import bar_length, beat_length, is_strong_beat_onset

IMPERFECT, PERFECT, DISSONANT = "imperfect", "perfect", "dissonant"
RANKS = (IMPERFECT, PERFECT, DISSONANT)
COUNTS = ("weak",) + RANKS + ("held", "held_unresolved")    # the tally's keys, in staging order


@dataclass(frozen=True)
class Attack:
    t: Fraction
    strong: bool
    at_beat: bool     # on the beat grid
    rank: str         # RANKS
    held: bool        # dissonant, and the slower note still sounds at the faster voice's next onset
    resolved: bool    # held, and the faster voice steps there into a consonance


def rank(interval_class: int) -> str:
    if interval_class in PIECE_PERFECT_SEMITONE_CLASSES:
        return PERFECT
    return IMPERFECT if interval_class in PIECE_CONSONANT_SEMITONE_CLASSES else DISSONANT


def slower_by_bar(s: Surface) -> dict[int, int]:
    """0-based bar -> the index (0 upper, 1 lower) of the voice with fewer distinct onsets there; ties absent."""
    bl = bar_length(metre=s.metre)
    counts: dict[int, list[int]] = {}
    for k, v in enumerate(s.voices):
        for t in v.onsets:
            counts.setdefault(int(t // bl), [0, 0])[k] += 1
    return {bar: (0 if c[0] < c[1] else 1) for bar, c in counts.items() if c[0] != c[1]}


def _resolved(s: Surface, fast: int, slow_midi: int, f: int, t_n: Fraction) -> bool:
    f_n = s.voices[fast].top_at(t_n)
    assert f_n is not None, f"the faster voice strikes at {t_n} and sounds nothing there: a zero-length note"
    step = 0 < abs(f_n - f) <= PIECE_STEP_MAX_SEMITONES
    return step and abs(slow_midi - f_n) % PIECE_OCTAVE_SEMITONES in PIECE_CONSONANT_SEMITONE_CLASSES


def attack(s: Surface, slow: int, t: Fraction) -> Attack | None:
    """Voice `slow`'s attack at t against the other voice, or None when the other is silent (`gcore.attack_rec`)."""
    fast = 1 - slow
    f = s.voices[fast].top_at(t)
    if f is None:
        return None
    note = max(s.voices[slow].attack(t), key=lambda r: r.midi)
    r = rank(abs(note.midi - f) % PIECE_OCTAVE_SEMITONES)
    t_n = s.voices[fast].next_onset(t)
    held = r == DISSONANT and t_n is not None and note.end > t_n
    return Attack(t=t, strong=is_strong_beat_onset(t, s.metre), at_beat=t % beat_length(metre=s.metre) == 0,
                  rank=r, held=held, resolved=held and _resolved(s, fast, note.midi, f, t_n))


def attacks(s: Surface) -> list[Attack]:
    """Every slower-voice attack with the faster voice sounding, strong and weak."""
    slower = slower_by_bar(s)
    bl = bar_length(metre=s.metre)
    found = (attack(s, k, t) for k, v in enumerate(s.voices) for t in v.onsets if slower.get(int(t // bl)) == k)
    return [a for a in found if a is not None]


def tally(found: Iterable[Attack]) -> dict[str, int]:
    """The weak attacks counted: all, by rank, held, and held and not resolved (keys `COUNTS`)."""
    weak = [a for a in found if not a.strong]
    ranks = {r: sum(1 for a in weak if a.rank == r) for r in RANKS}
    held = [a for a in weak if a.held]
    return {"weak": len(weak), **ranks, "held": len(held), "held_unresolved": sum(1 for a in held if not a.resolved)}


def weak_tallies(s: Surface) -> dict[str, dict[str, int]]:
    """`tally` over every weak attack, and over those at a weak BEAT."""
    found = attacks(s)
    return {"all": tally(found), "at_weak_beat": tally(a for a in found if a.at_beat)}
