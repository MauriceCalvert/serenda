"""The TERMS of the second voice's solve (stage M1w, the design C's S2.2, C3's S2, S5.2, S6.3, S17; figure_memory.md
S4.2) and their WEIGHTS: one finite weighted sum in ONE unit, "one checker warning" (the out-of-the-rut rulings,
2026-10-07; workflow/todo.md "Gather the generators' COST terms"). No term is a veto: the only hard rules left in the
solve are BR's breath roles (`spun_line_gates.breath_refused`), the family's candidates (compass, own side) and the
co-run's ORDER (his ruling 3, `spun_corun_tiers`).

The weights -- the unit, Bach's rates, the ONE leap cost -- are `planner.spun_line_weights`'s; the
terms they price:

| term | counts |
|---|---|
| `pinned` | a pinned onset off its pinned pick (the note it takes then pays the skeleton's chord terms, as any) |
| `role` | a breath onset off its role's preferred class (BR's in-filter preference; 0 off a breath) |
| `clear` | a note short of the figure clearance |
| `rub` | a semitone off a figure note under its sustain |
| `apex` | an UPPER second voice above its part's planned apex (`RegisterFrame.breaks_apex`, through the profile) |
| `d013` | a parallel perfect with the runner across an attack (`spun_line_moves`), at the seeded first onset, across a known seam, and the co-run's close into the following shadow (`LineProfile.exits`) |
| `pdiss` | a PARALLEL dissonance with the runner: the same second / seventh class at the line's previous onset and at this one, against the runner notes sounding there (`SpanFacts.attack`), both moving -- the lexicographic `diss` kept it out by accident; Bach 2 consecutive struck sevenths in 2,446 common attacks |
| `tritone` | a melodic tritone: the PEER INTO a change onset (`spun_peer_change`'s first key, Bach 0 of 106; C3 S17), the CO-RUN on every move (`LineProfile`) |
| `class` | a metric-class member arriving on this note, from ANY grid point (the memo), a carried breath note's too |
| `leap` | a move wider than the family's cap (a hand-over: an eleventh), graded by Bach's move sizes |
| `sits` | a skeleton note off its chord; a fill NCT not stepped into and out of, or its own bare fourth |
| `attack` | the CO-RUN only: a dissonance against a runner note STRUCK at the same onset (A3b.3; `corun_attack`) |
| `hidden` | a perfect entered by similar motion at the attack |
| `repeat` | a note on the previous note's pitch |
| `floor` | the BASS only: a note under its planned low root |
| `seesaw` | a ROCKING note -- a pitch-class see-saw (x-y-x-y) or pivot (x-y-x-z-x) -- the bass's unless its model rocks there, and the peer's (`spun_line_rock.rock_step`; Bob's churn, C3 S17) |
| `contour` | the BASS only: a move off its drawn move's class or direction |
| `persist` | a move reversing the previous move, as the family's TURN rule reads it |
| `shape` | a weak-beat fill note off its chord; a lone subdivision NCT not passing |
| `diss` / `perf` | a dissonant / perfect attack (skeleton or chord-tone fill note) |
| `want` | a non-pinned skeleton note not stating the window's unstated quality tone |
| `lane` | the PEER only: a skeleton note outside its planned lane |
| `step` | the diatonic size of each move |
| `contrary` | a move not contrary to the figure |
| `seat` | distance from the seat |

**Bob's churn (C3 S17, 2026-10-02)** -- the line turning two or three chord tones over and over -- was cured by
ranking `persist` above the consonance preferences. Measured, Bach reverses on 54% of his moves, so a reversal is
cheap; the churn itself is a ROCK (prelude 14 b2 A2-C3-A2-C3: a see-saw, then a pivot), which `seesaw` prices on the
peer as on the bass since this conversion.
"""
from __future__ import annotations

from collections.abc import Sequence

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.constants_piece import PIECE_FOURTH_SEMITONE_CLASS, PIECE_OCTAVE_SEMITONES
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_facts import LEVEL_BEAT, ROW_CHANGE, ROW_PINNED, ROW_WEAK, SpanFacts
from planner.spun_line_gates import role_rank
from planner.spun_line_profile import TURN_EVERY, TURN_LEAP, LineProfile
from planner.spun_line_weights import HAND_OVER_MAX_STEP, LEAP, W
from realizer.spun_request import SpunOnset, unstated_quality
from realizer.spun_vertical import _consonance_rank, clears_the_figure

# `_consonance_rank`'s ranks.
_DISSONANT: int = 2
_PERFECT: int = 1

BARE_FOURTH: int = PIECE_FOURTH_SEMITONE_CLASS
# A melodic augmented fourth / diminished fifth.
_TRITONE: int = 6


def leap_cost(*, steps: int, profile: LineProfile, hand_over: bool) -> int:
    """The ONE leap cost (module docstring): a move of *steps* diatonic positions beyond its family's cap -- beyond an
    eleventh at a *hand_over*, where a hand takes a new role (Bob: a ninth there beat Bb_1010 b25's two tritones
    against the figure, an eleventh beat prelude_Bb_8 b12's rocking struck ninth; two octaves, prelude_Bb_3 b10-11,
    were NOT FIT) -- pays Bach's graded price for its size."""
    cap: int = HAND_OVER_MAX_STEP if hand_over else profile.max_step
    return LEAP[min(steps, len(LEAP) - 1)] if steps > cap else 0


def reversal(*, direction: int, move: int, steps: int, profile: LineProfile) -> int:
    """The `persist` charge of a move of sign *move* and diatonic size *steps* after a move of state *direction*: a
    reversal, as the family's TURN rule reads it (`LineProfile.turn`: every one, one by leap, or none)."""
    reverses: bool = direction != 0 and move != 0 and move != direction
    counted: bool = profile.turn == TURN_EVERY or (profile.turn == TURN_LEAP and steps > 1)
    return int(reverses and counted) * W["persist"]


def sign(x: int) -> int:
    return (x > 0) - (x < 0)


def free_cost(*, facts: SpanFacts, i: int, pos: int, midi: int, pin: int | None, walk: BreathAdapter,
              profile: LineProfile, struck: tuple[int, bool] | None = None) -> int:
    """The state-free terms of note *i* at *pos* (*midi*); *struck* the runner note attacked at the same onset and
    whether the runner treats it (the co-run's `attack` and `diss`, read only where its profile prices them)."""
    onset = facts.onsets[i]
    window = onset.window
    cost: int = int(pin is not None and pos != pin) * W["pinned"] + role_rank(walk=walk, onset=onset, pos=pos) * W["role"]
    cost += int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above)) * W["clear"]
    cost += int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs) * W["rub"]  # lawcheck: L028 midi -> pitch class
    cost += int(profile.above_apex(onset, pos)) * W["apex"] + int(profile.exits(onset, pos)) * W["d013"]
    nct: bool = midi % PIECE_OCTAVE_SEMITONES not in window.chord.chord_pcs  # lawcheck: L028 midi -> pitch class
    skeleton: bool = facts.rows[i] != ROW_WEAK
    if facts.rows[i] != ROW_PINNED or pos != pin:
        want: frozenset[int] = unstated_quality(window) if skeleton else frozenset()
        cost += int(skeleton and nct) * W["sits"]
        cost += int(bool(want) and midi % PIECE_OCTAVE_SEMITONES not in want) * W["want"]  # lawcheck: L028 midi -> pitch class
        cost += int(facts.level[i] == LEVEL_BEAT and nct) * W["shape"]
        rank: int = _consonance_rank(onset.fig_midi - midi) if not nct else 0
        cost += int(rank == _DISSONANT) * W["diss"] + int(rank == _PERFECT) * W["perf"]
    if profile.floor:
        cost += int(midi < window.seat.pos_midi(window.seat.base_pos)) * W["floor"]
    if profile.lane:
        cost += int(skeleton and not window.seat.lane[0] <= midi <= window.seat.lane[1]) * W["lane"]
    if profile.attack and struck is not None:
        cost += corun_attack(struck=struck, midi=midi, nct=nct, chord_pcs=window.chord.chord_pcs, profile=profile)
    return cost + abs(pos - window.seat.base_pos) * W["seat"]


def corun_attack(*, struck: tuple[int, bool], midi: int, nct: bool, chord_pcs: frozenset[int],
                 profile: LineProfile) -> int:
    """A co-run note's charge against the runner note STRUCK with it (A3b.3): `attack` for a dissonant co-run chord
    tone the runner does not treat (spared, in an OUTLINE, where the struck note is a chord tone too: the chord's own
    dissonance); `diss`, the weak consonance preference, for a dissonant co-run NON-CHORD tone, treated or not -- its
    in-and-out is `sits`', its density is this (Eb_23 b20/b22, 10 of 18 common attacks dissonant; Bach's stepwise
    members 18% at most). A dissonant chord tone the runner treats pays `diss` through the figure's own read."""
    pitch, treated = struck
    if _consonance_rank(pitch - midi) != _DISSONANT:
        return 0
    if nct:
        return W["diss"]
    chordal: bool = profile.chordal_free and pitch % PIECE_OCTAVE_SEMITONES in chord_pcs  # lawcheck: L028 midi -> pitch class
    return int(not treated and not chordal) * W["attack"]


def move_cost(*, facts: SpanFacts, i: int, prev_pos: int, pos: int, prev_midi: int, midi: int,
              profile: LineProfile) -> int:
    """The terms a move into note *i* charges (`hidden`, `tritone`, `leap`, `repeat`, `contour`, `step`, `contrary`);
    `d013`, the breath's roles and the class are the solve's."""
    move: int = pos - prev_pos
    at: int | None = facts.attack[i]
    hidden: bool = (at is not None and abs(at - midi) % PIECE_OCTAVE_SEMITONES in PIECE_PERFECT_SEMITONE_CLASSES and move != 0  # lawcheck: L028 interval class
                    and sign(midi - prev_midi) == facts.figdir[i])
    tritone: bool = (abs(midi - prev_midi) % PIECE_OCTAVE_SEMITONES == _TRITONE  # lawcheck: L028 interval class
                     and (profile.tritone_every or (profile.tritone_change and facts.rows[i] == ROW_CHANGE)))
    drawn: int | None = facts.drawn[i]
    off: bool = drawn is not None and (_move_class(midi - prev_midi) != _move_class(drawn)
                                       or sign(midi - prev_midi) != sign(drawn))
    contrary: bool = facts.figdir[i] == 0 or sign(move) != -facts.figdir[i]
    return (int(hidden) * W["hidden"] + int(tritone) * W["tritone"] + int(move == 0) * W["repeat"]
            + int(off) * W["contour"] + leap_cost(steps=abs(move), profile=profile, hand_over=False) + abs(move) * W["step"]
            + int(contrary) * W["contrary"])


def resolve(*, flag: int, move: int) -> int:
    """The fill rule's charge when a pending NCT (flag +-1 stepped into, +-2 a lone subdivision NCT) is left by
    *move*: `sits` unless by a step; `shape` where a lone one does not continue its own way (a passing note)."""
    if flag == 0:
        return 0
    cost: int = 0 if abs(move) == 1 else W["sits"]
    return cost + (W["shape"] if abs(flag) == 2 and move != sign(flag) else 0)


def _move_class(semitones: int) -> int:
    """The drawn contour's class (C3 S6.3): 0 a repeat, 1 a step (<= 2), 2 a third (3-4), 3 a leap (>= 5)."""
    size: int = abs(semitones)
    return 0 if size == 0 else 1 if size <= 2 else 2 if size <= 4 else 3


def midis_of(*, onsets: Sequence[SpunOnset], cands: Sequence[Sequence[int]]) -> list[dict[int, int]]:
    """Each onset's candidates' MIDI pitches."""
    return [{p: n.window.seat.pos_midi(p) for p in c} for n, c in zip(onsets, cands)]


