"""The solo line's TOP ANCHORS (S3e): one planned roof per bar (`docs/Tier3_Design/cello_prelude.md` S13).

The answer to the operator's question of 2026-09-18 -- compound melody. `solo_line_bass` plans the floor
each bar stands on; this plans the roof it reaches, so the walk hands the line a BAND rather than a bound.
S13.1 measured why: the lower strand is an object and moves like Bach's (bass leap 0.512 against BWV 1007's
0.390), the upper strand is not and does not (top leap 0.634 against his 0.341, four semitones at the
median against his one). Nothing here is a voice mapped onto the figure's slots -- S2.10 refutes that, 0 of
81 re-fits keep their slot-to-member map -- it is one PITCH per bar, exactly as the bass anchor is.

The chain is the bass's, drawn AFTER it and conditioned on it, so S3d is untouched and the gap never has to
be repaired. One bar is one link; the apex bars are fixed at the seat the architecture names, every other
bar is drawn. A bar line factorises as the measurements do and no further (S13.3): the model says what the
top's move class was when the BASS moved that way (`by_bass_move`, the table that INVERTS between models --
five preludes leap both strands together, BWV 1007's bass leaps while its top steps); the family then says
which direction that class took, which member it reached, and how far it went.

The class is drawn FIRST, at its measured share, and the pitch within it second -- the same order in which
`solo_line_line` draws a move and then the cell that fills it. Weighing every pitch on its own instead lets
FILTERING decide the class: a repeat offers exactly one pitch and it is always writable and in band, while
a step offers four, each of which must be diatonic here, inside this model's gap over this bar's bass, and
on a member the model's tops take. Measured that way the roof repeated 0.389 of the time against BWV 1007's
0.195. Weights are rescaled bar by bar; only their ratios matter.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, ModelPlan
from common.domain_bass import BassAnchor
from common.domain_top import TOP_MEMBERS, TopAnchor
from composition_model.solo_line_bass import bar_chord
from composition_model.solo_line_bass_rules import Chord, member_of
from composition_model.solo_line_tiles import writable
from composition_model.solo_line_draw import pick
from composition_model.solo_line_top_grammar import TopGrammar
from composition_model.solo_line_top_tables import TopTables, classes_of, coarse_of, tables_of
from common.domain_top import COARSE_MOVES
from rng import RngSource
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key

_FREE, _APEX = "free", "apex"
# One bar's offer: a pitch, its emission weight, and the member of that bar's chord it sounds.
Offer = tuple[tuple[int, float, str], ...]


def draw_top(*, plan: ModelPlan, grid: HarmonicGrid, bass: tuple[BassAnchor, ...], bar_length: Fraction,
             grammar: TopGrammar, compass: tuple[int, int], apex_midi: int,
             rng: RngSource) -> tuple[TopAnchor, ...]:
    """One roof per bar, inside the family band, the instrument's compass and the model's own gap."""
    assert compass[0] <= grammar.band[0] and grammar.band[1] <= compass[1], (
        f"the slice's top band {grammar.band} leaves the instrument's compass {compass}; a solo line's "
        f"grammar belongs to the instrument its family was written for")
    assert len(bass) == plan.bars, f"{plan.model}: {len(bass)} bass anchors for {plan.bars} bars"
    chords = tuple(bar_chord(grid=grid, onset=(bar - 1) * bar_length) for bar in range(1, plan.bars + 1))
    spellings = tuple(_spelling(grid=grid, onset=(bar - 1) * bar_length) for bar in range(1, plan.bars + 1))
    offers = tuple(_offer(plan=plan, grammar=grammar, anchor=anchor, chord=chord, spelling=spelling,
                          apex_midi=apex_midi)
                   for anchor, chord, spelling in zip(bass, chords, spellings))
    pitches = draw_pitches(offers=offers, bass=bass, tables=tables_of(grammar=grammar, top=plan.top), rng=rng)
    return tuple(TopAnchor(bar=anchor.bar, midi=pitch, member=member_of(pitch=pitch, chord=chord),
                           kind=_APEX if anchor.bar in plan.apex.bars else _FREE)
                 for anchor, chord, pitch in zip(bass, chords, pitches))


def _spelling(*, grid: HarmonicGrid, onset: Fraction) -> tuple[tuple[int, str], frozenset[int]]:
    """The bar's key and the naturals its slot raises: what decides which pitches the line can write."""
    found = slot_at(grid=grid, onset=onset)
    return parse_key(found.local_key), frozenset(found.raised_natural_pcs)


def _offer(*, plan: ModelPlan, grammar: TopGrammar, anchor: BassAnchor, chord: Chord,
           spelling: tuple[tuple[int, str], frozenset[int]], apex_midi: int) -> Offer:
    """One bar's pitches with their emission weights: the apex bars take the seat the architecture names,
    every other bar every pitch of the family's band that sits inside the model's own gap above its bass,
    weighted by how often the model's own tops take the member it sounds.

    Two measured weights, not one. The MODEL says how often its own tops take each member; the FAMILY says
    how often the two anchors sat that far apart, which is a histogram rather than a range -- a gap of 3
    semitones once in 179 bars against 29 at 12. Admitting the model's band uniformly instead crowded the
    line into registers Bach barely used: a bar of three diatonic seats must still sound both its anchors
    and land where the chain asks, and 12 seeds of 200 had no line at all.

    The member's weight is spread over the pitches that sound it, never given to each of them, for the same
    reason the class's is (`onward`): `members` counts MEMBERS, and a diatonic window holds four non-chord
    degrees against the triad's three, so a per-pitch weight hands the count to whichever member happens to
    have most seats here. Measured that way the roof was a non-chord tone 0.486 of the time against this
    model's own 0.195, and a leap into it then missed the chord.

    Only a pitch the LINE CAN WRITE is offered -- a natural of the bar's key, or a natural its slot raises
    -- because the line reads natural pitches and lets the grid raise what each chord declares. A roof off
    that scale would be a roof the line cannot spell, which is not a narrowing of the measurement: Bach's
    25 non-chord tops in 179 body bars are diatonic passing and neighbour notes, never free chromatics.

    An apex bar is NOT held to the gap: the apex is the piece's highest note and the architecture places it
    (S2.4), so a bass drawn low under it would otherwise contradict the plan. The gate reports those bars'
    gaps rather than refusing them.

    Every OTHER bar is held strictly below the apex seat, which is the one property S4a's constant ceiling
    gave for free and a drawn roof does not: the apex pitch sits inside the family's own band, so a free bar
    could otherwise draw it and the architecture's placing would mean nothing. BWV 1009 places its apex at
    bar 48 and a free roof reached it at bar 6, which is exactly what a reader hears -- the piece bumps the
    same ceiling eight more times and stops believing in its own ascents."""
    key, raised = spelling
    if anchor.bar in plan.apex.bars:
        return ((apex_midi, 1.0, member_of(pitch=apex_midi, chord=chord)),)
    low = max(grammar.band[0], anchor.midi + plan.top.gap_band[0])
    high = min(grammar.band[1], anchor.midi + plan.top.gap_band[1], apex_midi - 1)
    assert low <= high, (
        f"bar {anchor.bar}: the bass anchor {anchor.midi} leaves no roof below the apex seat {apex_midi} "
        f"inside the model's gap {plan.top.gap_band} and the family band {grammar.band}")
    members = tuple((pitch, member_of(pitch=pitch, chord=chord)) for pitch in range(low, high + 1)
                    if writable(pitch, key, raised))
    within = {pitch: grammar.gap_sizes.get(pitch - anchor.midi, 0.0) for pitch, _member in members}
    mass = {m: sum(within[pitch] for pitch, member in members if member == m) for m in TOP_MEMBERS}
    found = tuple((pitch, plan.top.member(member) * within[pitch] / mass[member], member)
                  for pitch, member in members if mass[member] > 0 and plan.top.member(member) > 0
                  and within[pitch] > 0)
    assert found, (
        f"bar {anchor.bar}: no top anchor sits between MIDI {low} and {high} -- the bass anchor "
        f"{anchor.midi} with the model's gap {plan.top.gap_band} leaves the family band {grammar.band} "
        f"no writable pitch at a gap the family wrote whose member this model's tops ever take")
    return found


def within_class(*, tables: TopTables, move: int, member: str) -> float:
    """What one bar line is worth INSIDE its own class: the family's direction within the class, how often
    a line reaching THIS member was classed that way, and the size it takes. The class's own share is
    applied by `onward`, over the pitches that survive this bar's filters, so a class never gains mass by
    losing fewer of them."""
    _coarse, fine = classes_of(move)
    return (tables.direction[fine] * tables.class_of[member][fine] * tables.size(move))


def onward(*, tables: TopTables, offer: Offer, prev: int, bass_move: int,
           beta: dict[int, float]) -> list[tuple[float, int]]:
    """Every pitch the next bar can take from `prev`, with its weight: the model's share of its CLASS given
    what the bass did, spread over that class's live pitches in proportion to what each is worth inside it.

    A class whose pitches are all dead ends contributes nothing and keeps its share -- the draw renormalises
    what is left -- so a bar never borrows weight from a move the model did not make."""
    rows: dict[str, list[tuple[int, float]]] = {c: [] for c in COARSE_MOVES}
    for pitch, seat, member in offer:
        rows[coarse_of(pitch - prev)].append(
            (pitch, seat * within_class(tables=tables, move=pitch - prev, member=member)))
    found: list[tuple[float, int]] = []
    for coarse, live in rows.items():
        mass = sum(w for _pitch, w in live)
        share = tables.given_bass[coarse_of(bass_move)][coarse]
        if mass <= 0 or share <= 0:
            continue
        found.extend((share * w / mass * beta.get(pitch, 0.0), pitch) for pitch, w in live)
    return [(w, pitch) for w, pitch in found if w > 0]


def draw_pitches(*, offers: tuple[Offer, ...], bass: tuple[BassAnchor, ...], tables: TopTables,
                 rng: RngSource) -> list[int]:
    """One pitch per bar, drawn forward through the backward weights."""
    beta = backward(offers=offers, bass=bass, tables=tables)
    first = [(w * beta[0][m], m) for m, w, _member in offers[0] if m in beta[0]]
    assert first, ("no upper strand runs from bar 1 to the last bar: the model's top counts or its gap "
                   "band contradict the bass this seed drew")
    out = [pick(options=first, rng=rng)]
    for index in range(1, len(offers)):
        options = onward(tables=tables, offer=offers[index], prev=out[-1],
                         bass_move=bass[index].midi - bass[index - 1].midi, beta=beta[index])
        assert options, f"bar {index + 1}: nothing continues a live upper strand; the passes disagree"
        out.append(pick(options=options, rng=rng))
    return out


def backward(*, offers: tuple[Offer, ...], bass: tuple[BassAnchor, ...],
             tables: TopTables) -> list[dict[int, float]]:
    """For every bar, the (rescaled) weight of finishing the piece from each of its pitches."""
    beta: list[dict[int, float]] = [{} for _ in offers]
    beta[-1] = {m: 1.0 for m, _w, _member in offers[-1]}
    for index in range(len(offers) - 2, -1, -1):
        step = bass[index + 1].midi - bass[index].midi
        weights = {m: sum(w for w, _pitch in onward(tables=tables, offer=offers[index + 1], prev=m,
                                                    bass_move=step, beta=beta[index + 1]))
                   for m, _w, _member in offers[index]}
        live = {m: v for m, v in weights.items() if v > 0}
        assert live, (
            f"bar {index + 1}: every top the bar offers is a dead end -- nothing the family plays leaves "
            f"it for bar {index + 2}")
        top = max(live.values())
        beta[index] = {m: v / top for m, v in live.items()}
    return beta
