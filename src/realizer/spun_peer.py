"""The spun dialogue's MOVING peer counter-line: a second voice that runs near the
figure's own density and interlocks with it, instead of holding under it.

Split out of spun_cell (M008). Where spun_support holds one chord
tone per strong beat (melody + accompaniment), the peer attacks on its own per-bar rhythm
pattern, steps by 2nds and 3rds within a register band, prefers CONTRARY motion to the
figure, and admits stepwise passing tones on weak 8ths -- free two-part counterpoint.

It stays on its own side of the figure (L004) and every candidate is vetoed by the shared
D013 authority (spun_vertical.parallel_veto), seeded with the window's two tails (figure_memory.md S4.2 change 3), so
a sustained peer note over the moving figure cannot slide into hidden octaves/fifths, across a seam either.

The family as per-onset functions (docs/Tier3_Design/figure_memory.md S6): this module keeps the peer's onsets
(``peer_onsets_in_bar``; a chord window's are `spun_dialogue._window_onsets`), its per-onset context
(``spun_vertical.sustained_onset``: each note sustains to its next onset) and its state's ``peer_start`` and
``peer_advance``; the candidates and their order are `spun_peer_rank`'s (M008). Fill 2 walks them
(`planner.spun_line_families`): G is the line kernel's greedy walk, L the planned line.

Determinism (A005): the peer's rhythm is DRAWN in the planner -- one per-piece density off the
mined population -- and REALISED here as a pure function of that density, the bar's figure and
the metre's mined slot-weight profile (V001), never by render-time RNG.

On a HAND-OVER bar (its successor spun span rides the figure in the OTHER voice, stamped as
``PeerBarGrammar.handover_bars``) the peer carries ONE seam gesture (#0333 Part 2): its FINAL
onset leans toward the next bar's PLANNED figure entry, because the peer BECOMES that figure and
leads its close into its own register -- Bach's prelude seam-rise. It reads a planned target
(``register_targets``, carried as ``PeerWindow.approach``), never a rendered pitch (L025), and ranks UNDER the
safety keys, so it only ever chooses which SAFE octave to approach by. Off a hand-over bar the term is absent and
the peer is byte-identical.
"""

from collections.abc import Sequence
from fractions import Fraction

from common.domain_line_plan import RawNote
from realizer.spun_peer_rank import PeerState
from realizer.spun_request import SpunOnset, SpunWindow, unstated_quality
from theory.metre import is_strong_beat_onset

# The peer attacks on the bar-relative 16th grid the mined metre profile is measured on
# (extract_peer_rhythm._SLOT): slot i is the onset at bar_start + i * _SLOT.
_SLOT: Fraction = Fraction(1, 16)


def peer_onsets_in_bar(
    *, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int],
    fig_notes: Sequence[RawNote], pattern: tuple[int, ...], rates: tuple[float, ...],
) -> list[Fraction]:
    """The peer voice's onsets across one bar, from the planner's STOCHASTIC per-bar draw rather
    than an authored shape (peer_rhythm_grammar.md, ruling 2026-08-14; the old `_PEER_SHAPE_CYCLE`
    on a 7-bar clock at `_peer_step`'s 8th floor is gone).

    `pattern` is this bar's drawn 16th slots -- an independent weighted coin per slot, thrown in
    the planner (A005), a later bar of a dialogue span restating its first bar's draw at the piece's drawn
    restatement rate (his Q2 ruling, 2026-10-02: a rhythmic unit per span), and the
    peer runs at the corpus's ABSOLUTE per-slot rate. That absolute rate is SPARSER than a dense
    running figure, so the peer CONTRASTS it (a real two-voice texture) instead of doubling it --
    the fault the fraction-of-figure draw made audible (operator ear 2026-08-14, "one rhythm
    repeated ad nauseam"). `rates[i]` is slot i's corpus attack rate, kept only to prioritise the
    cap below.

    Two figure-dependent bounds are applied here (they need this bar's figure, which the planner
    draw is blind to). It ARTICULATES THE METRE: every figure onset on a STRONG beat is a
    MANDATORY peer attack (R015), so a sustained peer note never ties across an accent the figure
    moved under. And the peer NEVER out-moves the figure (`<= figure onsets`): where a sparse
    figure would be out-run, the drawn slots are trimmed lowest-rate-first to fit. A note is held
    to its next onset."""
    fig_onsets: list[Fraction] = sorted(
        {o for o, _d, _m, _g in fig_notes if bar_start <= o < bar_end})
    if not fig_onsets:
        return [bar_start]
    assert len(rates) * _SLOT == bar_end - bar_start, (
        f"the peer profile has {len(rates)} slots but the bar spans "
        f"{(bar_end - bar_start) / _SLOT} sixteenths; the drawn grammar's metre disagrees with "
        f"the bar it is realising. Fix the planner's metre lookup, never the grid here.")
    # Mandatory: re-attack every figure onset on a strong beat (R015 metre articulation).
    onsets: set[Fraction] = {o for o in fig_onsets if is_strong_beat_onset(o, metre)}
    # Add the planner's drawn slots, highest-rate first, until the peer would out-move the figure
    # (the trim only bites when a sparse figure is fewer than the drawn slots -- rare).
    for slot in sorted(pattern, key=lambda s: (-rates[s], s)):
        if len(onsets) >= len(fig_onsets):
            break
        onsets.add(bar_start + slot * _SLOT)
    assert len(onsets) <= len(fig_onsets), (
        f"the peer drew {len(onsets)} onsets against a figure of {len(fig_onsets)}: the "
        f"accompaniment is out-moving the melody. The mandatory accents are figure onsets and "
        f"the drawn slots stop at the figure's count, so an exceedance means the grammar was "
        f"looked up against a different bar than the notes came from.")
    return sorted(onsets) or [bar_start]


def peer_start(window: SpunWindow, prev_pos: int | None) -> PeerState:
    """The peer's ranker state at *window*'s start: *prev_pos* threaded from the span's previous window (None at a
    span start, where it ranks from its seat), its own direction restarted -- so the window's first onset chooses
    freely and the rest continue the line it starts -- and ``want``, the window's mandatory quality tones (7th,
    dim/aug 5th) the FIGURE did not sound (`spun_request.unstated_quality`), which the peer is biased to reach for so
    a planned seventh/altered chord is actually heard. Empty on a triad, so the peer is byte-unchanged there."""
    assert window.peer is not None, (
        f"window {window.key}: the moving peer was handed a window with no planned rhythm (peer None) -- the "
        f"dialogue binds one on every window it renders (spun_dialogue)")
    return PeerState(prev_pos=prev_pos, prev_dir=0, want=unstated_quality(window))


def peer_advance(state: PeerState, onset: SpunOnset, pos: int) -> PeerState:
    """The state after the peer sounds *pos* at *onset*: the position threads on, the direction is the move just
    made (0 from no previous note), and a quality tone now stated leaves ``want`` -- it is grabbed once, never
    doubled."""
    prev: int | None = state.prev_pos
    stated: int = onset.window.seat.pos_midi(pos) % 12  # lawcheck: L028 midi -> pitch class
    return PeerState(prev_pos=pos, prev_dir=0 if prev is None else (pos > prev) - (pos < prev),
                     want=state.want - {stated})
