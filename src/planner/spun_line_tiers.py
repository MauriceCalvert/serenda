"""The TIERS of the second voice's solve (stage M1w, the design C's S2.2, C3's S2, S5.2, S6.3, S17; figure_memory.md
S4.2): lexicographic, most significant first, each a count summed over the span.

| tier | counts |
|---|---|
| `pinned` | a pinned onset off its pinned pick |
| `role` | a breath onset off its role's preferred class (BR's in-filter preference; 0 off a breath) |
| `clear` | a note short of the figure clearance |
| `rub` | a semitone off a figure note under its sustain |
| `tritone` | a melodic tritone: the PEER INTO a change onset (`spun_peer_change`'s first key, Bach 0 of 106; C3 S17), the CO-RUN on every move (`LineProfile`) |
| `class` | a metric-class member arriving on this note, from ANY grid point (the memo) |
| `compound` | the PEER only: a line move beyond an octave, a hand-over beyond an eleventh (M1w.3), one pitch class carried a second octave |
| `sits` | a skeleton note off its chord; a fill NCT not stepped into and out of, or its own bare fourth |
| `attack` | the CO-RUN only: a dissonance (a second, seventh, tritone or fourth above it) against a runner note STRUCK at the same onset, at EVERY common attack (A3b.3); not where the runner's note is its own passing or neighbour note (`spun_line_problem._struck`), the co-run's is a non-chord tone (`sits` prices its treatment), or both are chord tones in an OUTLINE (`chordal_free`: the chord's own dissonance, 860's arpeggio) |
| `hidden` | a perfect entered by similar motion at the attack |
| `repeat` | a note on the previous note's pitch |
| `floor` | the BASS only: a note under its planned low root (the plan's register fact for the family) |
| `seesaw` | the BASS only: a ROCKING note -- a pitch-class see-saw (x-y-x-y) or pivot (x-y-x-z-x) -- unless its model rocks there (`spun_line_rock.rock_step`) |
| `contour` | the BASS only: a move off its drawn move's class or direction (the co-run draws none since A3b.3) |
| `tier` | a move wider than a sixth (the bass: beyond an octave) |
| `persist` | a move reversing the previous move, as the family's TURN rule reads it (`reversal`: every one, by leap only, or none) |
| `shape` | a weak-beat fill note off its chord; a lone subdivision NCT not passing |
| `diss` / `perf` | a dissonant / perfect attack (skeleton or chord-tone fill note) |
| `want` | a non-pinned skeleton note not stating the window's unstated quality tone |
| `lane` | the PEER only: a skeleton note outside its planned lane |
| `step` | the diatonic size of each move |
| `contrary` | a move not contrary to the figure |
| `seat` | distance from the seat |

**Bob's cure (C3 S17, 2026-10-02).** Bob refused the first build's line as CHURNING (W1: two or three chord tones turned
over and over, prelude 14 b2 A2-C3-A2-C3-D3-C3-A2). Measured over the Q1 spun set, the churn is the consonance
preferences (`diss`, `perf`) choosing among a window's few chord tones; `persist` (a reversal), today's own guard
against "the two-pitch metronome" (`spun_peer_rank`), therefore ranks above them, under `tier`; and `class` ranks above
`sits`, so a line that now keeps its direction never buys a metric-class member with it.

**The encoding.** A cost is one integer whose base-`TIER_BASE` digits are the tiers' span totals in this order, so
integer order IS the lexicographic order exactly as long as no tier's span total reaches `TIER_BASE` -- which
`assert_encodable` asserts before a solve from the span's onset count and the largest per-onset charge. (C3 S2.1 asked
for tuples; the integer is the same order, kept for the solve's speed, and exact by that precondition.)

The APEX CAP (C3 S2.2) lives here as the peer's candidate filter: an UPPER second voice never sounds above its part's
planned apex (`RegisterFrame.breaks_apex`, the plan's own predicate), at any onset; G, the solve and L read the same
filtered set. A filter that empties an onset refuses (L030).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_FOURTH_SEMITONE_CLASS, PIECE_OCTAVE_SEMITONES
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_facts import LEVEL_BEAT, ROW_CHANGE, ROW_PINNED, ROW_WEAK, SpanFacts
from planner.spun_line_gates import role_rank
from planner.spun_line_profile import TURN_EVERY, TURN_LEAP, LineProfile
from realizer.spun_request import SpunOnset, unstated_quality
from realizer.spun_vertical import _consonance_rank, clears_the_figure

TIERS: tuple[str, ...] = ("pinned", "role", "clear", "rub", "tritone", "class", "compound", "sits", "attack",
                          "hidden", "repeat", "floor", "seesaw", "contour", "tier", "persist", "shape", "diss",
                          "perf", "want", "lane", "step", "contrary", "seat")
# One tier's digit in the encoded cost (module docstring).
TIER_BASE: int = 1 << 16
W: dict[str, int] = {name: TIER_BASE ** (len(TIERS) - 1 - k) for k, name in enumerate(TIERS)}
# `tier`: a peer move wider than a sixth (diatonic positions), #0278's near tier; the bass: beyond an octave.
PEER_MAX_STEP: int = 5
BASS_MAX_STEP: int = 7
# `compound` at a hand-over: beyond an eleventh (a line move: beyond an octave, `DIATONIC_DEGREE_COUNT`).
HAND_OVER_MAX_STEP: int = 10
# The solve state's direction marks an exact-octave move (one pitch class re-struck an octave away) by this
# multiple of its sign, so the next move can tell an octave carried on from one turned back (`octave_move`).
OCTAVE_MOVE: int = 2
# `_consonance_rank`'s ranks.
_DISSONANT: int = 2
_PERFECT: int = 1

BARE_FOURTH: int = PIECE_FOURTH_SEMITONE_CLASS
# A melodic augmented fourth / diminished fifth.
_TRITONE: int = 6
# The largest charge one onset adds to any tier: a move's or a seat distance's diatonic size inside the band.
_MAX_CHARGE: int = 4 * DIATONIC_DEGREE_COUNT


def assert_encodable(*, onsets: int) -> None:
    """The integer cost is the lexicographic tuple only while no tier's span total reaches `TIER_BASE`."""
    assert (onsets + 1) * _MAX_CHARGE < TIER_BASE, (
        f"a span of {onsets} onsets could carry a tier total of {(onsets + 1) * _MAX_CHARGE}, past the cost's digit "
        f"{TIER_BASE}: widen TIER_BASE (spun_line_tiers) -- never let a tier carry into the next")


def leap_cost(*, steps: int, profile: LineProfile, hand_over: bool) -> int:
    """A move of *steps* diatonic positions: `tier` past the part's step cap, and for the PEER `compound` past the
    octave in a line, past an eleventh at a *hand_over* (M1w.3; `compound` ranks under `class`, over `sits`). Bob's
    verdicts set both lines: in a line a thirteenth and a ninth into B_006's cadence were faults (`tier` alone priced
    them as a sixth, below a repeated note); at a hand-over -- the part taking up the figure at a carrier swap, or
    entering from it, a hand moving to a new role -- a ninth was better than Bb_1010 b25's two tritones against the
    figure bought to shorten it, and an eleventh better than prelude_Bb_8 b12's rocking struck ninth, while two
    octaves (prelude_Bb_3 b10-11) were NOT FIT."""
    cap: int = HAND_OVER_MAX_STEP if hand_over else DIATONIC_DEGREE_COUNT
    return int(steps > profile.max_step) * W["tier"] + int(profile.compound and steps > cap) * W["compound"]


def octave_move(*, direction: int, prev_midi: int, midi: int, carry: bool) -> tuple[int, int]:
    """(the `compound` charge, the next state direction) of a move *prev_midi* -> *midi* after a move of state
    *direction*: an exact-octave move in the same way as an exact-octave move before it carries one pitch class a
    second octave -- `compound` where the family's profile prices it (*carry*, `LineProfile.octave_carry`: the PEER;
    Bach's one-pitch-class octave bars turn back, 12 of 12; B_006 b28's C#3-C#2-C#3-C#4 does not). The direction
    state is the move's sign, times `OCTAVE_MOVE` for an exact octave."""
    nd: int = sign(midi - prev_midi)
    octave: bool = nd != 0 and (midi - prev_midi) % PIECE_OCTAVE_SEMITONES == 0  # lawcheck: L028 interval class
    carried: bool = carry and octave and direction == OCTAVE_MOVE * nd
    return int(carried) * W["compound"], nd * (OCTAVE_MOVE if octave else 1)


def reversal(*, direction: int, move: int, steps: int, profile: LineProfile) -> int:
    """The `persist` charge of a move of sign *move* and diatonic size *steps* after a move of state *direction*: a
    reversal, as the family's TURN rule reads it (`LineProfile.turn`: every one, one by leap, or none)."""
    reverses: bool = direction != 0 and move != 0 and move != sign(direction)
    counted: bool = profile.turn == TURN_EVERY or (profile.turn == TURN_LEAP and steps > 1)
    return int(reverses and counted) * W["persist"]


def sign(x: int) -> int:
    return (x > 0) - (x < 0)


def free_cost(*, facts: SpanFacts, i: int, pos: int, midi: int, pin: int | None, walk: BreathAdapter,
              profile: LineProfile, struck: tuple[int, bool] | None = None) -> int:
    """The state-free tiers of note *i* at *pos* (*midi*); *struck* the runner note attacked at the same onset and
    whether the runner treats it (the co-run's `attack` and `diss`, read only where its profile prices them)."""
    onset = facts.onsets[i]
    window = onset.window
    cost: int = int(pin is not None and pos != pin) * W["pinned"] + role_rank(walk=walk, onset=onset, pos=pos) * W["role"]
    cost += int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above)) * W["clear"]
    cost += int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs) * W["rub"]  # lawcheck: L028 midi -> pitch class
    nct: bool = midi % PIECE_OCTAVE_SEMITONES not in window.chord.chord_pcs  # lawcheck: L028 midi -> pitch class
    skeleton: bool = facts.rows[i] != ROW_WEAK
    if facts.rows[i] != ROW_PINNED:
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
    """The tiers a move into note *i* charges (`hidden`, `tritone`, `compound`, `repeat`, `contour`, `tier`, `step`,
    `contrary`); D013, the breath's veto and the class are the solve's."""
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


def tier_totals(cost: int) -> Mapping[str, int]:
    """The span totals of an encoded *cost*, per tier."""
    return {name: (cost // W[name]) % TIER_BASE for name in TIERS}


def midis_of(*, onsets: Sequence[SpunOnset], cands: Sequence[Sequence[int]]) -> list[dict[int, int]]:
    """Each onset's candidates' MIDI pitches."""
    return [{p: n.window.seat.pos_midi(p) for p in c} for n, c in zip(onsets, cands)]
