"""The solo line's TOP ANCHORS: one planned roof per FIGURE WINDOW (`docs/Tier3_Design/cello_prelude.md` S19; S3e was S13).

The answer to the operator's redirection of 2026-09-19 -- *"two melodies, a soprano and a bass, played as
a series of rolling chords... maybe we should model this as two separate voices which are woven by the
rolling chords"*. `solo_line_bass` plans the floor each bar stands on; this plans the roof the line
reaches, so the walk hands it a BAND rather than a bound.

S3e made that roof an object and got the grain wrong: ONE pitch a bar, for a strand whose top strikes
4.048 times a bar in BWV 1007. A four-note-a-bar melody modelled as a ceiling is exactly what the operator
heard as "still only one voice jumping around, not 2 in harmony", and no work on the floor's clock could
reach it. The soprano's pitch changes once per FIGURE WINDOW -- the mine measures its motion there and
nowhere else, 83 moves over 84 windows in 1007 -- so that is the grain this draws at: two roofs a bar for
1007's half-bar figure, three for 1009's beat. The extra strikes are re-articulations of the same pitch,
which the figure already writes; what was missing was a LINE for them to re-articulate.

Nothing here is a voice mapped onto the figure's slots -- S2.10 refutes that, 0 of 81 re-fits keep their
slot-to-member map -- it is one PITCH per window, exactly as the bass anchor is one per bar.

The chain is the bass's, drawn AFTER it and conditioned on it, so S3d is untouched and the gap never has
to be repaired. One window is one link; the apex bars are fixed at the seat the architecture names, every
other window is drawn. A window factorises as the measurements do and no further (S13.3, S19): inside a
bar the model's own window-to-window line says the class, at a bar line the model says what the top's move
was when the BASS moved that way (`by_bass_move`, the table that INVERTS between models); the model's own
signed classes then say which direction and interval class it took, and the family says which member it
reached and how far it went inside that class.

The class is drawn FIRST, at its measured share, and the pitch within it second -- the same order in which
`solo_line_line` draws a move and then the cell that fills it. Weighing every pitch on its own instead lets
FILTERING decide the class: a repeat offers exactly one pitch and it is always writable and in band, while
a step offers four, each of which must be diatonic here, inside this model's gap over this bar's bass, and
on a member the model's tops take. Measured that way the roof repeated 0.389 of the time against BWV
1007's 0.195. Weights are rescaled window by window; only their ratios matter.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, ModelPlan
from common.domain_bass import BassAnchor
from common.domain_top import TOP_MEMBERS, TopAnchor
from composition_model.solo_line_bass import bar_chord
from composition_model.solo_line_bass_rules import Chord, member_of
from composition_model.solo_line_tiles import natural, to_midi, to_pos, writable
from composition_model.solo_line_draw import pick
from composition_model.solo_line_top_grammar import TopGrammar
from composition_model.solo_line_top_tables import TopTables, tables_of
from composition_model.solo_line_windows import BarGround, grounds
from common.domain_top import COARSE_MOVES
from rng import RngSource
from theory.melodic_motion import coarse_class

_FREE, _APEX = "free", "apex"
# One window's offer: a pitch, its emission weight, and the member of its bar's chord it sounds.
Offer = tuple[tuple[int, float, str], ...]


def draw_top(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...], bar_length: Fraction,
             grammar: TopGrammar, compass: tuple[int, int], apex_midi: int,
             rng: RngSource) -> tuple[TopAnchor, ...]:
    """One roof per figure window, inside the family band, the instrument's compass and the model's own
    window gap. The anchors come back in time order, `plan.figure.windows_per_bar` of them to each bar.

    Nothing asks whether the line can REACH the roof, because under S4e (S21) the surface does not have
    to: `solo_line_weave` PLACES the roof at its own slots. S19.4 filtered this offer by what the family's
    cells could span, which was a patch on the hole the weave removes.

    `bass` is the anchors of the bars the LINE is drawn for -- the piece's own less its last. The final
    bar is not a figure at all but one held chord the model states (S6a), so it has no figure window and
    therefore no window roof: its highest note is the sonority's own, which `solo_line_close` states. A
    roof planned there would be a pitch the soprano is made to reach in a bar it never plays."""
    assert compass[0] <= grammar.band[0] and grammar.band[1] <= compass[1], (
        f"the slice's top band {grammar.band} leaves the instrument's compass {compass}; a solo line's "
        f"grammar belongs to the instrument its family was written for")
    assert len(bass) == plan.bars - 1, (
        f"{plan.model}: {len(bass)} bass anchors for the {plan.bars - 1} DRAWN bars of {plan.bars}; the "
        f"last bar is the stated final sonority (S6a), which has no figure window to roof")
    per_bar = plan.figure.windows_per_bar(bar_length)
    chords = tuple(bar_chord(grid=grid, onset=(a.bar - 1) * bar_length) for a in bass)
    seats = tuple((ground, chord, index)
                  for ground, chord in zip(grounds(plan=plan, grid=grid, bass=bass,
                                                   bar_length=bar_length), chords)
                  for index in range(per_bar))
    offers = tuple(_offer(plan=plan, grammar=grammar, ground=ground, chord=chord, apex_midi=apex_midi)
                   for ground, chord, _index in seats)
    moves = tuple(None if index else _bass_move(bass=bass, bar=ground.bar)
                  for ground, _chord, index in seats)
    pitches = draw_pitches(offers=offers, moves=moves,
                           tables=tables_of(grammar=grammar, top=plan.top), rng=rng)
    return tuple(TopAnchor(bar=ground.bar, figure=index, midi=pitch,
                           member=member_of(pitch=pitch, chord=chord),
                           kind=_APEX if ground.bar in plan.apex.bars else _FREE)
                 for (ground, chord, index), pitch in zip(seats, pitches))


def _bass_move(*, bass: tuple[BassAnchor, ...], bar: int) -> int | None:
    """What the BASS did at the bar line this window opens; None at the piece's own first window, which
    has no bar line behind it to be read against."""
    if bar == 1:
        return None
    return bass[bar - 1].midi - bass[bar - 2].midi


def _offer(*, plan: ModelPlan, grammar: TopGrammar, ground: BarGround, chord: Chord,
           apex_midi: int) -> Offer:
    """One window's pitches with their emission weights: the apex bars take the seat the architecture
    names, every other window every pitch of the family's band that sits inside the model's own WINDOW gap
    above its bar's bass, weighted by how often the model's own tops take the member it sounds.

    Two measured weights, not one. The MODEL says how often its own tops take each member; it also says
    how often its two strands sat that far apart in ONE WINDOW, which is a histogram rather than a range.
    That histogram must be the window's and never the bar's (S19): a bar's top is the MAX over its
    windows, so the bar's gap sits a fourth higher -- median 16 semitones against 12 in BWV 1007, 15
    against 8 in BWV 1009 -- and seating every window there is what forced one cell to span nine diatonic
    seats. The family's bar-grain `gap_sizes` is kept, promoted and checked, but not read here. The
    window histogram is read over the weave's own NO-ADJACENCY windows (#0491): in BWV 1007 every window
    narrower than a fourth restates a pitch inside itself (4 of 4), a figure the weave's repeat law cannot
    write, so offering those gaps planned windows whose only interior seat is a non-chord step.

    The member's weight is spread over the pitches that sound it, never given to each of them, for the
    same reason the class's is (`onward`): `members` counts MEMBERS, and a diatonic window holds four
    non-chord degrees against the triad's three, so a per-pitch weight hands the count to whichever member
    happens to have most seats here. Measured that way the roof was a non-chord tone 0.486 of the time
    against this model's own 0.195.

    Only a pitch the LINE CAN WRITE is offered -- a natural of the bar's key, or a natural its slot raises
    -- because the line reads natural pitches and lets the grid raise what each chord declares. A roof off
    that scale would be a roof the line cannot spell, which is not a narrowing of the measurement: Bach's
    25 non-chord tops in 179 body bars are diatonic passing and neighbour notes, never free chromatics.

    An apex bar is NOT held to the gap: the apex is the piece's highest note and the architecture places it
    (S2.4), so a bass drawn low under it would otherwise contradict the plan. Every window of an apex bar
    takes it, which is S3e's own rule read at this grain -- the bar's roof IS the apex -- and the gate
    reports those bars' gaps rather than refusing them.

    Every OTHER window is held strictly below the apex seat, which is the one property S4a's constant
    ceiling gave for free and a drawn roof does not: the apex pitch sits inside the family's own band, so a
    free window could otherwise draw it and the architecture's placing would mean nothing. BWV 1009 places
    its apex at bar 48 and a free roof reached it at bar 6, which is exactly what a reader hears -- the
    piece bumps the same ceiling eight more times and stops believing in its own ascents."""
    key, raised, anchor = ground.key, ground.raised, ground.planned
    if ground.bar in plan.apex.bars:
        return ((apex_midi, 1.0, member_of(pitch=apex_midi, chord=chord)),)
    gap = plan.top.window_gap
    floor = _floor(ground=ground)
    low = max(anchor + gap.band[0], floor)
    high = min(grammar.band[1], anchor + gap.band[1], apex_midi - 1)
    assert low <= high, (
        f"bar {ground.bar}: the bass anchor {anchor} leaves no roof below the apex seat {apex_midi} "
        f"inside the model's window gap {gap.band} and under the family's ceiling {grammar.band[1]}")
    members = tuple((pitch, member_of(pitch=pitch, chord=chord)) for pitch in range(low, high + 1)
                    if writable(pitch, key, raised) and natural(pitch, key, raised) >= floor)
    within = {pitch: gap.share(pitch - anchor) for pitch, _member in members}
    mass = {m: sum(within[pitch] for pitch, member in members if member == m) for m in TOP_MEMBERS}
    found = tuple((pitch, plan.top.member(member) * within[pitch] / mass[member], member)
                  for pitch, member in members if mass[member] > 0 and plan.top.member(member) > 0
                  and within[pitch] > 0)
    assert found, (
        f"bar {ground.bar}: no top anchor sits between MIDI {low} and {high} -- the bass anchor {anchor} "
        f"with the model's window gap {gap.band} leaves the family's ceiling {grammar.band[1]} no "
        f"writable pitch at a gap the model wrote whose member its tops take")
    return found


def _floor(*, ground: BarGround) -> int:
    """The lowest roof that leaves its window a REGISTER: one diatonic step above the bar's own bass
    anchor, read as the line WRITES both (#0491).

    A roof at or under this folds onto the anchor and the window offers ONE seat
    (`solo_line_cell_offer.positions`), so the weave sounds one pitch for every slot of it -- four or
    eight onsets running, the dead repeat the checker's repeat-run law refuses. The family never
    sounds a STOPPED pitch even three times in 2283 onsets, so a zero window gap is not a window Bach
    filled: the model histogram carries one at 1 of BWV 1009's 252, and that is the mine reading a
    window whose TOP STRAND never sounded -- which the weave already models as the top's own zero
    strike row, not as a window with no register. Offering it seated 23 windows of 522 on one pitch.
    The comparison is on NATURALS because that is the alphabet the line is seated in: a roof a
    semitone above the anchor is the anchor's own seat."""
    return to_midi(to_pos(ground.anchor, ground.key) + 1, ground.key)


def onward(*, tables: TopTables, offer: Offer, prev: int, bass_move: int | None,
           beta: dict[int, float]) -> list[tuple[float, int]]:
    """Every pitch the next window can take from `prev`, with its weight: the model's share of its COARSE
    class, spread over that class's live pitches in proportion to what each is worth inside it.

    `bass_move` is the bass's move where this window opens a BAR, and None where it opens a window inside
    one -- there the bass has not moved and the model's own window-to-window line says the class instead.

    A class whose pitches are all dead ends contributes nothing and keeps its share -- the draw renormalises
    what is left -- so a window never borrows weight from a move the model did not make."""
    rows: dict[str, list[tuple[int, float]]] = {c: [] for c in COARSE_MOVES}
    for pitch, seat, member in offer:
        rows[coarse_class(pitch - prev)].append(
            (pitch, seat * tables.move_weight(move=pitch - prev, member=member)))
    found: list[tuple[float, int]] = []
    for coarse, live in rows.items():
        mass = sum(w for _pitch, w in live)
        share = tables.coarse_share(coarse=coarse, bass_move=bass_move)
        if mass <= 0 or share <= 0:
            continue
        found.extend((share * w / mass * beta.get(pitch, 0.0), pitch) for pitch, w in live)
    return [(w, pitch) for w, pitch in found if w > 0]


def draw_pitches(*, offers: tuple[Offer, ...], moves: tuple[int | None, ...], tables: TopTables,
                 rng: RngSource) -> list[int]:
    """One pitch per figure window, drawn forward through the backward weights."""
    beta = backward(offers=offers, moves=moves, tables=tables)
    first = [(w * beta[0][m], m) for m, w, _member in offers[0] if m in beta[0]]
    assert first, ("no upper strand runs from the first window to the last: the model's top counts or its "
                   "window gap contradict the bass this seed drew")
    out = [pick(options=first, rng=rng)]
    for index in range(1, len(offers)):
        options = onward(tables=tables, offer=offers[index], prev=out[-1],
                         bass_move=moves[index], beta=beta[index])
        assert options, f"window {index}: nothing continues a live upper strand; the passes disagree"
        out.append(pick(options=options, rng=rng))
    return out


def backward(*, offers: tuple[Offer, ...], moves: tuple[int | None, ...],
             tables: TopTables) -> list[dict[int, float]]:
    """For every window, the (rescaled) weight of finishing the piece from each of its pitches."""
    beta: list[dict[int, float]] = [{} for _ in offers]
    beta[-1] = {m: 1.0 for m, _w, _member in offers[-1]}
    for index in range(len(offers) - 2, -1, -1):
        weights = {m: sum(w for w, _pitch in onward(tables=tables, offer=offers[index + 1], prev=m,
                                                    bass_move=moves[index + 1], beta=beta[index + 1]))
                   for m, _w, _member in offers[index]}
        live = {m: v for m, v in weights.items() if v > 0}
        assert live, (
            f"window {index}: every top the window offers is a dead end -- nothing the model plays leaves "
            f"it for the window after it")
        top = max(live.values())
        beta[index] = {m: v / top for m, v in live.items()}
    return beta
