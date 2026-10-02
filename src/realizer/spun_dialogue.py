"""The spun_dialogue figuration family: the spun cell as a lead figure over a MOVING
peer counter-line -- genuine two-voice dialogue, not a soloist over a held drone.

The two-voice dialogue texture used by the device-schedule spin policy (operator 2026-07-13),
grounded in the real Bach 2-part inventions (docs/Tier3_Design/dialogue_texture_grounding.md):
the LEAD voice tiles the drawn cell per chord exactly as spun_gesture does, but the second
voice is no longer one held chord tone per strong beat -- it MOVES at a DRAWN density (the
per-piece peer:figure onset ratio mined from Bach's two-voice bars, peer_rhythm_grammar.md) as
a consonant, non-crossing, contrary-motion counter-line, so the two voices run near the
corpus's own density relationship instead of a 16-vs-2 figure-over-drone. The carrier-swap
(``spec.lead_part``) still trades which voice leads, so across the piece BOTH voices take
turns running the figure -- the invention's dialogue of peers.

Everything except the second voice is shared with the other spun families (A007): the seating, the cell tiling, the
carrier-swap register frame, the spelling and the range guard. Only the counter-line differs, and it is PLANNED
(docs/Tier3_Design/figure_memory.md S4, S6): fill 2 walks it per onset (`planner.spun_line_span`). The peer is the
span's WALK voice, so it reads the walk voice's planned lane for each chord window (S1.0 C14), carried on the window's
seat (`spun_window.second_window` reads it off the lane door). This module binds the piece's DRAWN peer grammar onto
each window (``peer_window``) and states the peer's onsets in it (``_window_onsets``, the family's onsets, S6);
`spun_peer` and `spun_peer_rank` are the line. Determinism (A005): every pitch is a pure function of the drawn
cell, the grid and the plan; no RNG.
"""
from fractions import Fraction

from common.peer_grammar import PeerBarGrammar
from realizer.spun_approach_grid import approach_grid
from realizer.spun_peer_grid import figure_grid
from realizer.spun_peer import peer_onsets_in_bar
from realizer.spun_request import PeerWindow, SpunWindow


def peer_window(*, grammar: PeerBarGrammar, targets: tuple[int, ...], bar: int, ends_bar: bool) -> PeerWindow:
    """The moving peer's planned rhythm in a chord window of 1-based *bar*: the bar's DRAWN slots (a bar past the
    drawn schedule, never in a well-formed piece, draws none -- the peer then sounds only the mandatory strong-beat
    accents), the metre's slot rates, and -- on the window that ENDS a hand-over bar (*ends_bar*) -- today's
    APPROACH target (#0333 Part 2): the peer, which BECOMES the figure next bar, leads its final onset toward that
    bar's PLANNED figure entry, read from `register_targets` where it already lives (never copied, A007). Off a
    hand-over bar the approach is None and the peer is byte-identical."""
    pattern: tuple[int, ...] = grammar.patterns[bar - 1] if bar - 1 < len(grammar.patterns) else ()
    if bar not in grammar.handover_bars or not ends_bar:
        return PeerWindow(pattern=pattern, rates=grammar.rates, approach=None)
    assert bar < len(targets), (
        f"hand-over bar {bar}'s entry bar {bar + 1} has no planned figure "
        f"target: register_targets spans {len(targets)} bars. handover_bars only marks a "
        f"bar whose adjacent successor spun span exists, so its entry IS planned -- fix the "
        f"stamp (span_frame.handover_bars / stamp_figure_register), never default here.")
    return PeerWindow(pattern=pattern, rates=grammar.rates, approach=targets[bar])


def _window_onsets(window: SpunWindow) -> list[Fraction]:
    """The peer's onsets in *window* (`_drawn_onsets`) on the figure's own grid (`spun_peer_grid`, stage M1w's C3 S17),
    none over a phrase breath's approach finer than the approach rhythm (`spun_approach_grid`, C3 S5.4)."""
    return approach_grid(window=window, onsets=figure_grid(window=window, onsets=_drawn_onsets(window)))


def _drawn_onsets(window: SpunWindow) -> list[Fraction]:
    """The peer's drawn onsets in *window* (over ``window.peer``). A whole bar is
    `peer_onsets_in_bar` exactly. A window of a split bar (prelude_break_plan.md S5.3 B3) keeps the bar's drawn slots
    that fall inside it, bounds them by the window's own figure, and always attacks the window's
    start: the new chord is struck where it begins, by a line onset onto one of its tones (the B3
    refit: no root obligation there, never a tritone into it)."""
    peer = window.peer
    assert peer is not None, f"window {window.key}: the moving peer's onsets need its planned rhythm (peer None)"
    bar_start, bar_end = window.bar_span
    win_start, win_end = window.bounds
    if window.bounds == window.bar_span:
        return peer_onsets_in_bar(
            bar_start=bar_start, bar_end=bar_end, metre=window.metre,
            fig_notes=window.runner_notes, pattern=peer.pattern, rates=peer.rates)
    slot_length: Fraction = (bar_end - bar_start) / len(peer.rates)   # the profile's grid spans the bar
    inside: tuple[int, ...] = tuple(
        slot for slot in peer.pattern if win_start <= bar_start + slot * slot_length < win_end)
    drawn: list[Fraction] = peer_onsets_in_bar(
        bar_start=bar_start, bar_end=bar_end, metre=window.metre,
        fig_notes=window.runner_notes, pattern=inside, rates=peer.rates)
    return sorted({o for o in drawn if win_start <= o < win_end} | {win_start})
