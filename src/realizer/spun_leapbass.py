"""The spun_leapbass family: an unbroken running figure over a bass that never takes the figure, the
`praeludium` genre (docs/Tier3_Design/prelude_break_plan.md S3.5, S5.3 B1a; the opening dossier's
"fixed-division leaping-bass toccata": treble:bass about 4:1, no hand-exchange) -- except a foundation
D.solo, the one span where the bass runs the figure ALONE, unaccompanied (praeludium seeds 75 and 86 of
1-90; nvoice_parts.md S10.6, Q3, not extended). No migration runs under its contract (M2).

LIVE on every 2/4, 3/4 and 4/4 praeludium since design C, and on 9/8 by the operator's floor ruling (2026-11-25) (`output/nvoice_parts/bass/design_c.md`, 2026-10-02; Bob
preferred it to 850's strike on D_7, G_4 and D_1, blind, each "by a wide/clear margin"): **a DRAWN Bach bar** -- a
hull of three Bach keyboard-prelude bass models per piece, ONE model per run of leaping-bass bars, each bar one of its
slower units with the previous bar's rhythm restated at the model's own rate (`common.domain_leapbass`,
`planner.leapbass_rhythm`), read off ``SpunWindow.bass``; the bass strikes that bar's onsets (``drawn_onsets``: the
window's first onset always struck, none over a breath's approach finer than the approach), a detached onset
sounding half its gap (``drawn_onset``), each carrying its model's contour (``drawn_move``; an EMPTY unit, Bach's bass
holding through the bar, carries none), its pitches the planner's SOLVED line (`planner.spun_line_bass`, whose
`seesaw` tier prices a rocking bass).

On a 6/8 or 12/8 praeludium (the drawn bass's metre is under the hull floor, no ruling admitting it): **BWV 850's every-beat strike**, described below.

The 850 strike is the fifth spun second voice (A007). It differs from the held support
(spun_support) on exactly two axes: it attacks on EVERY beat, not the strong beats, and each
attack is a SHORT strike -- an eighth per quarter beat in 4/4, as 850 notates its bass (eighth,
eighth rest) -- so the bass kicks rather than holds. It chooses its pitches with the support's own
candidate authority (`spun_support.support_candidates` and `_ranked_support_positions`: compass, own side of the
figure, the applied-dominant leading-tone exclusion, imperfect consonance first, the planned RootPin on the window's
first beat)
re-ordered so a LEAP from the previous strike comes before a step, and vetoes every candidate
against the checker's parallel authority exactly as the support does (`spun_vertical.parallel_veto`,
seeded with the window's two tails) -- the design's own first follow-on fault, closed at source.

The family as per-onset functions (docs/Tier3_Design/figure_memory.md S6): ``leap_onsets``, ``leap_onset``, the
support's candidates, ``leap_ordered`` and the held state's ``held_start`` / ``held_advance``. Fill 2 walks them
(`planner.spun_line_families`): G is the line kernel's greedy walk, and a span's first strike has no previous
strike, so no move class (`held_start`). Under a drawn bar fill 2 walks ``drawn_onsets`` / ``drawn_onset`` in
`planner.spun_line_bass`'s adapter, the solved note first (figure_memory.md S4.2 "M1w").

Determinism (A005): a pure function of the figure, the seat and the grid (and the stamped drawn bar); no RNG.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.domain_leapbass import BassOnset
from realizer.spun_approach_grid import approach_grid
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_support import HeldState, _ranked_support_positions
from realizer.spun_vertical import spun_onset
from register.skeleton import PosMidi
from theory.metre_beats import beat_onsets_in_range

# A strike sounds for this share of its beat: an eighth per quarter beat in 4/4, BWV 850's own
# notation (eighth + eighth rest), so the bass articulates the beat and lets the running line
# carry the fabric between beats.
_STRIKE_SHARE: Fraction = Fraction(1, 2)
# A move of at least this many semitones is a LEAP -- the corpus reading's own boundary
# (analysis.features.feature_calc.bass_step_profile: step <= 2, leap >= 3) -- and a leap wider than
# an octave is not the idiom. Measured on BWV 850's bass (canonical.db movement 1569 since the rebuild
# renumbered it -- 1533 is now BWV 831's Sarabande -- 152 moves, 2026-09-16): a leap of a third to an octave 82%, the octave itself the single commonest move (26%),
# a step 14.5%, beyond an octave 3.3% (five seam bars), a repeated pitch never. So a strike prefers
# a leap within the octave, then a step, then a leap beyond it, and never repeats the pitch. The
# first draft ranked every leap alike and let candidate order pick the lowest octave: the bass fell
# two octaves in a bar ("a chord root in a random octave", Bob, blind, 2026-09-16).
_LEAP_SEMITONES: int = 3
_LEAP_CEILING_SEMITONES: int = 12


def _move_class(distance: int) -> int:
    """0 a leap within the octave, 1 a step, 2 a leap beyond the octave, 3 a repeat (850's order)."""
    if distance == 0:
        return 3
    if distance < _LEAP_SEMITONES:
        return 1
    return 0 if distance <= _LEAP_CEILING_SEMITONES else 2


def _strike_order(*, ranked: list[int], prev_midi: int | None, seat_midi: int, pos_midi: PosMidi) -> list[int]:
    """The support's ranked candidates re-ordered for a STRIKE: by the move from the previous strike
    (`_move_class`), then at-or-above the register authority's seat before below it -- the seat is
    the bass's FLOOR, as 850's low root is its (the bounce goes up from the low root, never under
    it) -- and stable within, so the support's own preferences (root pin, imperfect consonance,
    clearance, band) decide inside a class. The first strike of a span (no previous) keeps the
    support's order but for the floor."""
    order: dict[int, int] = {pos: i for i, pos in enumerate(ranked)}

    def key(pos: int) -> tuple[int, int, int]:
        midi: int = pos_midi(pos)
        move: int = 0 if prev_midi is None else _move_class(abs(midi - prev_midi))
        return (move, 1 if midi < seat_midi else 0, order[pos])

    return sorted(ranked, key=key)


def leap_onsets(window: SpunWindow) -> list[Fraction]:
    """The leaping bass's onsets in *window*: every beat (`theory.metre_beats`), whatever the beat's weight."""
    return beat_onsets_in_range(start=window.bounds[0], end=window.bounds[1], metre=window.metre)


def leap_onset(window: SpunWindow, j: int, onsets: Sequence[Fraction]) -> SpunOnset:
    """Beat *j*'s strike: a SHORT note, `_STRIKE_SHARE` of its beat (the next beat, or the window's end)."""
    beat_end: Fraction = onsets[j + 1] if j + 1 < len(onsets) else window.bounds[1]
    return spun_onset(window=window, j=j, onsets=onsets, end=onsets[j] + (beat_end - onsets[j]) * _STRIKE_SHARE)


def leap_ordered(onset: SpunOnset, state: HeldState) -> list[int]:
    """The leaping bass's order at a strike: the held support's ranking -- its candidates (`support_candidates`),
    the planned RootPin on the window's first beat (an upper-led figure opens on its third, so the bass owes the root
    there; #0381), and the window's FULL quality tones, never shrunk -- re-ordered for a STRIKE by the move from the
    previous strike (`_strike_order`), the seat its floor."""
    seat = onset.window.seat
    ranked: list[int] = _ranked_support_positions(
        onset=onset, prev_pos=state.prev_pos, want=onset.window.chord.quality_pcs)
    return _strike_order(
        ranked=ranked, prev_midi=None if state.prev_pos is None else seat.pos_midi(state.prev_pos),
        seat_midi=seat.pos_midi(seat.base_pos), pos_midi=seat.pos_midi)


# The drawn bar's grid: a sixteenth of a whole note per slot (`common.domain_leapbass.BassOnset.slot`).
_SLOT: Fraction = Fraction(1, 16)


def _drawn(window: SpunWindow) -> list[tuple[Fraction, BassOnset]]:
    """The window's drawn bar onsets inside it, as (time, onset), in order."""
    assert window.bass is not None, f"window {window.key}: a drawn bass onset read on a window with no drawn bar"
    lo, hi = window.bounds
    timed = ((window.bar_span[0] + _SLOT * b.slot, b) for b in window.bass)  # lawcheck: L028 a slot index on its own time grid
    return [(t, b) for t, b in timed if lo <= t < hi]


def drawn_onsets(window: SpunWindow) -> list[Fraction]:
    """The leaping bass's onsets under a DRAWN bar (stage M1w, the design C3's S6.3): the Bach model bar's onsets
    inside the window, the window's first onset always struck (its root pin, #0381), none over a breath's approach
    finer than the approach (`spun_approach_grid`). The window's breath landing is BR's (`realizer.spun_breath`)."""
    onsets: set[Fraction] = {t for t, _b in _drawn(window)} | {window.bounds[0]}
    return approach_grid(window=window, onsets=sorted(onsets))


def drawn_onset(window: SpunWindow, j: int, onsets: Sequence[Fraction]) -> SpunOnset:
    """Onset *j* under a drawn bar: a DETACHED model onset sounds half its gap to the next onset (or the window's
    end), a held one the whole gap."""
    nxt: Fraction = onsets[j + 1] if j + 1 < len(onsets) else window.bounds[1]
    detached: bool = any(t == onsets[j] and b.detached for t, b in _drawn(window))
    return spun_onset(window=window, j=j, onsets=onsets, end=onsets[j] + (nxt - onsets[j]) * _STRIKE_SHARE
                      if detached else nxt)


def drawn_move(onset: SpunOnset) -> int | None:
    """The drawn move into *onset* (semitones from the model's previous bass onset), the bass's CONTOUR: None at a
    window-start onset added for the root pin, at a drawn unit's FIRST onset (that move came from the model's own
    previous bar, never ours), and at an onset BR re-timed."""
    window = onset.window
    assert window.bass is not None, f"window {window.key}: a drawn move read on a window with no drawn bar"
    if not window.bass:
        return None             # an EMPTY drawn unit (Bach's bass holds through the bar): no drawn onset
    first: BassOnset = window.bass[0]
    return next((b.move for t, b in _drawn(window) if t == onset.onset and b is not first), None)
