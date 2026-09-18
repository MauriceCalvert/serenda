"""The solo line's BASS ANCHORS (S3d): one planned bass per bar (`docs/Tier3_Design/cello_prelude.md` S8.13).

An anchor is the lowest chord tone a bar stands on -- the note the line re-strikes and lands on (S4). The
anchors are one chain over the segments of `solo_line_bass_rules` (a pedal run, the close, a bar), drawn
by EXACT conditioned sampling, as the walk is: a backward pass weighs every way of finishing the piece
from each pitch, and the forward draw takes each next anchor in proportion to its weight times that. So
every fixed anchor holds on every draw and the free ones follow the model as far as those let them.

A bar line's weight depends on what it reaches. Into a FREE anchor: the family's share of the line's move
class among the lines reaching that member (a falling step lands on an inversion, a root is reached by a
leap), times the model's count of that member (the segment's own weight). Into a FIXED anchor: the family's
share of the class among the lines entering one. Either way, times the family's share of the line's size
within its class; the same pitch across a segment boundary weighs nothing -- a repeated bass is a pedal,
and the pedals are the model's -- and so does a size the family never moved. Weights are rescaled segment by
segment; only their ratios matter.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import BassAnchor, HarmonicGrid, ModelPlan
from composition_model.solo_line_bass_grammar import BassGrammar
from composition_model.solo_line_bass_rules import Chord, Segment, member_of, segments
from rng import RngSource
from theory.grid_harmony import slot_at

_FREE = "free"


def draw_bass(*, plan: ModelPlan, grid: HarmonicGrid, bar_length: Fraction, grammar: BassGrammar,
              compass: tuple[int, int], rng: RngSource) -> tuple[BassAnchor, ...]:
    """One anchor per bar, inside the family's band, which must lie inside the instrument's compass."""
    assert compass[0] <= grammar.band[0] and grammar.band[1] <= compass[1], (
        f"the slice's bass band {grammar.band} leaves the instrument's compass {compass}; a solo line's "
        f"grammar belongs to the instrument its family was written for")
    chords = tuple(bar_chord(grid=grid, onset=(bar - 1) * bar_length) for bar in range(1, plan.bars + 1))
    found = segments(plan=plan, chords=chords, grammar=grammar)
    pitches = draw_pitches(found=found, grammar=grammar, rng=rng)
    return tuple(BassAnchor(bar=bar, midi=pitch, member=member_of(pitch=pitch, chord=chords[bar - 1]),
                            kind=segment.kind)
                 for segment, pitch in zip(found, pitches) for bar in range(segment.first_bar, segment.last_bar + 1))


def bar_chord(*, grid: HarmonicGrid, onset: Fraction) -> Chord:
    slot = slot_at(grid=grid, onset=onset)
    return slot.root_pc, frozenset(slot.chord_pcs)


def line_weight(*, grammar: BassGrammar, leap: int, reaching: str | None) -> float:
    """The weight of a bar line moving the anchor by `leap` semitones into a free anchor on the member
    `reaching`, or into a fixed anchor (`reaching` None)."""
    size = abs(leap)
    kind, table = ("step", grammar.steps) if size in grammar.steps else ("leap", grammar.leaps)
    move = f"{kind}_{'up' if leap > 0 else 'down'}"
    share = grammar.into_fixed[move] if reaching is None else grammar.into_free[reaching][move]
    return share * table.get(size, 0.0)


def draw_pitches(*, found: tuple[Segment, ...], grammar: BassGrammar, rng: RngSource) -> list[int]:
    """One pitch per segment, drawn forward through the backward weights."""
    beta = backward(found=found, grammar=grammar)
    first = [(w * beta[0][m], m) for m, w, _member in found[0].options if m in beta[0]]
    assert first, (f"no bass honours every fixed anchor from bar 1 to the close: the model's bass counts or "
                   f"the family's band contradict its pedals (bars {found[0].first_bar}-{found[-1].last_bar})")
    out = [_pick(options=first, rng=rng)]
    for index in range(1, len(found)):
        options = [(_arrive(grammar=grammar, segment=found[index], leap=m - out[-1], member=member) * w
                    * beta[index][m], m) for m, w, member in found[index].options if m in beta[index]]
        options = [(w, m) for w, m in options if w > 0]
        assert options, f"bar {found[index].first_bar}: nothing continues a live bass; the passes disagree"
        out.append(_pick(options=options, rng=rng))
    return out


def backward(*, found: tuple[Segment, ...], grammar: BassGrammar) -> list[dict[int, float]]:
    """For every segment, the (rescaled) weight of finishing the piece from each of its pitches."""
    beta: list[dict[int, float]] = [{} for _ in found]
    beta[-1] = {m: 1.0 for m, _w, _member in found[-1].options}
    for index in range(len(found) - 2, -1, -1):
        ahead = found[index + 1]
        weights = {m: sum(_arrive(grammar=grammar, segment=ahead, leap=n - m, member=member) * w * beta[index + 1][n]
                          for n, w, member in ahead.options if n in beta[index + 1])
                   for m, _w, _member in found[index].options}
        live = {m: v for m, v in weights.items() if v > 0}
        top = max(live.values(), default=1.0)
        beta[index] = {m: v / top for m, v in live.items()}
    return beta


def _arrive(*, grammar: BassGrammar, segment: Segment, leap: int, member: str) -> float:
    return line_weight(grammar=grammar, leap=leap, reaching=member if segment.kind == _FREE else None)


def _pick(*, options: list[tuple[float, int]], rng: RngSource) -> int:
    pick = rng.random() * sum(w for w, _m in options)
    for weight, pitch in options:
        pick -= weight
        if pick < 0:
            return pitch
    return options[-1][1]
