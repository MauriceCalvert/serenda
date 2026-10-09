# Duration convention: whole-note units.

"""The ANSWERING rhythm of a walking line (docs/Tier3_Design/partite_genre.md S11.2): beat by beat, the attacks Bach's
countersubjects answer the tune's rhythm with (`countersubject_figures.yaml` `beat_attacks`, two to four per beat),
SYNCOPATED against it -- where the tune strikes a beat the line ties over and enters after it, where the tune holds
the line strikes (`answering_weights`; the operator, 2026-10-05: steady semiquavers were
"too dense, needs rhythmic variety", then "try syncopation?"). Or STRUCK: the same answering attack counts, every
beat striking -- a second figure, so the variation after the syncopated one does not repeat its cell (S12.1).

Drawn by stable hash (`common.hashdraw`), not by an RNG: realisation stays deterministic in the brief's seed.
"""
from fractions import Fraction

from accompany.accompany_frame import KeyArea
from accompany.accompany_line import AreaGrid
from common.domain import GeneratedSubjectPair, HarmonicGrid
from common.hashdraw import weighted_choice
from counterpoint.cs_build_rhythm import CELL, subject_attack_buckets
from counterpoint.cs_build_table import CsFigureTable, cs_figure_table
from theory.grid_harmony import slot_at

_CROTCHET: int = 4
# An answering beat strikes two to four times: the line keeps moving through the tune's held notes.
_ANSWER_ATTACKS: range = range(2, 5)


def answering_weights(*, tune_row: int, strike: bool, table: CsFigureTable) -> dict[tuple[int, ...], float]:
    """A beat's 16th-slot patterns ANSWERING the tune's, at the mine's joint weight (the attack count, two to four,
    from the row for the tune's *tune_row* attacks in the beat; the pattern from that count's patterns), keeping only
    those that strike the beat's downbeat when *strike*, only those that do not otherwise."""
    row: dict[int, int] = table.beat_attacks[tune_row]
    weights: dict[tuple[int, ...], float] = {}
    for k in _ANSWER_ATTACKS:
        patterns: dict[tuple[int, ...], int] = table.beat_patterns[k]
        for pattern, n in patterns.items():
            if row[k] > 0 and n > 0 and (pattern[0] == 0) == strike:
                weights[pattern] = row[k] * n / sum(patterns.values())
    assert weights, f"the mine offers no {'struck' if strike else 'syncopated'} pattern of 2-4 attacks"
    return weights


def answering_attacks(*, pair: GeneratedSubjectPair, metre: tuple[int, int], start: Fraction,
                      seed: int, syncopated: bool) -> list[Fraction]:
    """The line's attack onsets over one statement of the tune from *start*: *syncopated*, tied over every beat
    the tune strikes; otherwise STRUCK, every beat striking (the struck answering rhythm: its own figure, not the
    syncopated cell again -- Bob 2026-10-06, "the syncopated cell recurs for sixteen bars"). Drawn per beat of the
    statement, so two variations of one rhythm would copy each other: the ladder holds each once."""
    assert metre[1] == _CROTCHET, f"the answering rhythm is the mine's CROTCHET-beat rhythm; a {metre} tune has none"
    beat: Fraction = Fraction(1, _CROTCHET)
    beats: int = int(sum(pair.subject_durations, Fraction(0)) / beat)  # lawcheck: L028 time over time, a same-unit conversion
    struck: set[Fraction] = {sum(pair.subject_durations[:i], Fraction(0)) for i in range(len(pair.subject_durations))}
    rows: list[int] = subject_attack_buckets(tuple(pair.subject_durations), beats)
    table = cs_figure_table()
    out: list[Fraction] = []
    for b in range(beats):
        weights = answering_weights(tune_row=rows[b], strike=not syncopated or b == 0 or beat * b not in struck,
                                    table=table)
        patterns: list[tuple[int, ...]] = sorted(weights)
        pattern = weighted_choice(f"{seed}|cantus.answer|{b}", patterns, [weights[p] for p in patterns])
        out += [start + beat * b + CELL * s for s in pattern]
    return out


def answering_grid(*, area: KeyArea, grid: HarmonicGrid, beat: Fraction, attacks: list[Fraction]) -> AreaGrid:
    """The walk's grid over *area* at *attacks*: each note held to the next attack; a hard chord tone on every attack
    that falls on a beat, and a pull to the root where a harmony begins (its ties are prepared by
    `cantus_beat_harmony.tune_harmony`)."""
    onsets: tuple[Fraction, ...] = tuple(a for a in attacks if area.start <= a < area.end)
    assert onsets and onsets[0] == area.start, f"an answering span must open on an attack, not at {area.start}"
    changes: tuple[bool, ...] = tuple(slot_at(grid=grid, onset=o).start == o for o in onsets)
    durations: tuple[Fraction, ...] = tuple(b - a for a, b in zip(onsets, onsets[1:] + (area.end,)))
    return AreaGrid(onsets=onsets, durations=durations, pulls=changes,
                    hard=tuple(o % beat == 0 or c for o, c in zip(onsets, changes)),  # lawcheck: L028 time over time, a same-unit coordinate test
                    sounds=(True,) * len(onsets))
