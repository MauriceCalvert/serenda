"""The passage engine's SURFACE, bar by bar, and the line it writes (`docs/Tier3_Design/violin_prelude.md`
S11.3-S11.5, S11.9; `cello_prelude_passage.md` S5.4).

Every bar of a placed frame is written by what covers it (`bar_parts`): its section's GESTURE, or its PASSAGE,
whose figure -- the cycle the draw drew for that section where the slice generates its own (`violin_prelude.md`
S13.10), else the one the slice states for the draw's metre (G1) -- is laid over its ranks once they are
re-fitted to the bar's chord from the bar before by the slice's passage rules (`solo_line_passage_ranks`: the
other rank's rule, a fall's spacing and its `fall` voicing, the departure bass's entry); a passage's first bar
enters afresh. The RANK STATE a bar hands the next is its own ranks and the STRANDS the piece's fall bars have
sounded (each voicing's three upper ranks), kept only under a fall re-fit that remembers (`FALL_REFITS`): under
`least_motion_fresh_entry` a fall passage's FIRST bar may not sound strands an earlier fall bar sounded, over any
bass (`_barred`), except over the HOME DOMINANT; under `least_motion` nothing is kept and every bar is V1's
(`cello_prelude_passage.md` S12).
`bar_surface` is that one step -- a pure function of the bar, its chord and the rank state it inherits -- so the
compose (`surface`, over the grid's chords) and the surface census (over every walk's realised chords) run the
same code (A007). Nothing is drawn: the walk and its applied dominants chose the chords, and the surface follows
them.

`passage_line` writes the line over the grid: each bar's chord is its slot's (`chord_pcs`, the raised leading
tone and an applied dominant's third included), every note is laid in time by accumulation and written as its
NATURAL pitch (the Form's line contract: the grid raises what its chord declares when the line is spelled).
Two design-fault asserts close it, never filters: every opening is the Q4 class once the bar after it is known
(`head_faults`), and THE BACKSTOP -- the checker's own literal-repeat judgement with P1
(`piece_checker_repetition._check_literal_repeats`, one definition), over the line as it will sound (spelled by
the emission's own `spell_and_emit`), finds nothing. Two identical fall bars need a walk hold, which the guard
allows once; a pin bar's walker moves every bar; so a loop here is a design fault, not a draw to retry.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate

from checker.piece_checker_repetition import _check_literal_repeats
from common.domain import HarmonicGrid, LineNote, Note
from common.domain_frame import FIGURES, FramePlan, Passage
from common.domain_frame_rules import FrameRules
from common.domain_passage_rules import GESTURES
from composition_model.solo_line_frame_view import section_spans
from composition_model.solo_line_frame_walk import realised_triad
from composition_model.solo_line_passage_figure import fall_ranks, laid, pin_ranks, timed
from composition_model.solo_line_passage_gesture import gesture, head_faults
from composition_model.solo_line_passage_ranks import FALL_REFITS, Strands, fall_voicing, other_rank
from composition_model.solo_line_pitch import degree, natural
from composition_model.solo_line_walk_anchors import natural_scale
from composition_model.solo_line_walk_grid import SOLO_VOICE
from emission.emit import spell_and_emit
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key
from theory.metre import bar_length

Local = tuple[int, ...] | int | None           # a fall's voicing, a pin passage's other rank, or nothing
RankState = tuple[Local, frozenset[Strands]]   # a bar's own ranks, and the strands the piece's fall bars sounded
START: RankState = (None, frozenset())         # the state the first bar inherits
_FALL = FIGURES[0]
_HEAD = GESTURES[0]


@dataclass(frozen=True)
class BarPart:
    """What writes bar `bar`: a `passage` or a `gesture`, and the bar's index (0-based) in its section."""
    bar:     int
    passage: Passage | None
    gesture: str | None
    index:   int

    def __post_init__(self) -> None:
        assert (self.passage is None) != (self.gesture is None), f"bar {self.bar} is written by one thing: {self}"


def bar_parts(*, plan: FramePlan, rules: FrameRules) -> tuple[BarPart, ...]:
    """Every bar of the plan, in order, with what writes it."""
    passages = {p.role: p for p in plan.passages}
    return tuple(BarPart(bar=b, passage=passages.get(s.role), gesture=s.gesture, index=b - first)
                 for s, first, last in section_spans(draw=plan.draw, rules=rules) for b in range(first, last + 1))


def bar_surface(*, plan: FramePlan, rules: FrameRules, part: BarPart, members: frozenset[int],
                before: RankState) -> tuple[tuple[int, ...], RankState]:
    """One bar's pitches under a chord of `members`, and the rank state it hands the next bar: its own ranks, and
    the strands the piece's fall bars sounded -- a fall bar's added only under a re-fit that remembers."""
    local, heard = before
    if part.gesture is not None:
        return gesture(name=part.gesture, plan=plan, rules=rules, index=part.index, members=members), (None, heard)
    passage = part.passage
    held = None if part.bar == passage.first_bar else local
    if passage.figure == _FALL:
        voicing = fall_voicing(members=members, passage=passage, floor=plan.compass[0], apex=plan.apex,
                               entry=plan.tonic + rules.passages.departure_near, spacing=rules.passages.spacing,
                               member=rules.passages.departure_member, fall=rules.passages.fall, before=held,
                               heard=_barred(plan=plan, rules=rules, passage=passage, first=held is None, heard=heard))
        kept = heard | {voicing[1:]} if FALL_REFITS[rules.surface.fall_refit] else heard
        cycle = plan.draw.figure(role=passage.role, kind=_FALL) or rules.surface.fall[plan.draw.metre]
        return laid(cycle=cycle, ranks=fall_ranks(voicing=voicing)), (voicing, kept)
    other = other_rank(members=members, passage=passage, bar=part.bar, floor=plan.compass[0], apex=plan.apex,
                       other=rules.passages.other, before=held)
    cycle = (plan.draw.figure(role=passage.role, kind=passage.pin_kind)
             or rules.surface.pins[passage.pin_kind][plan.draw.metre])
    return laid(cycle=cycle, ranks=pin_ranks(passage=passage, bar=part.bar, other=other)), (other, heard)


def _barred(*, plan: FramePlan, rules: FrameRules, passage: Passage, first: bool,
            heard: frozenset[Strands]) -> frozenset[Strands]:
    """The strands a fall bar may not sound: on a passage's FIRST bar under a re-fit that remembers, every one an
    earlier fall bar of the piece sounded, over any bass -- none on a later bar, under `least_motion`, or over the
    HOME DOMINANT (the approach's fresh entry leaps from the bar before, and Bach's one literal return inside a held
    run is over it, 1009/1 57 = 55; `cello_prelude_passage.md` S12)."""
    if not (FALL_REFITS[rules.surface.fall_refit] and first) or passage.bass == plan.dominant:
        return frozenset()
    return heard


def surface(*, plan: FramePlan, rules: FrameRules,
            chords: Sequence[frozenset[int]]) -> tuple[tuple[tuple[int, ...], ...], tuple[Local, ...]]:
    """Every bar's pitches, one chord per bar, and the ranks each bar ends on (the trace's `L1 Surface`)."""
    bars: list[tuple[int, ...]] = []
    states: list[Local] = []
    state: RankState = START
    for part, members in zip(bar_parts(plan=plan, rules=rules), chords, strict=True):
        pitches, state = bar_surface(plan=plan, rules=rules, part=part, members=members, before=state)
        bars.append(pitches)
        states.append(state[0])
    return tuple(bars), tuple(states)


def passage_line(*, plan: FramePlan, rules: FrameRules, grid: HarmonicGrid,
                 open_strings: frozenset[int]) -> tuple[tuple[LineNote, ...], tuple[Local, ...]]:
    """The whole line over `grid`, as natural pitches laid in time, and each bar's ranks."""
    bar = bar_length(metre=plan.draw.metre)
    starts = accumulate((bar for _bar in range(plan.walk.bars - 1)), initial=Fraction(0))
    bars, states = surface(plan=plan, rules=rules,
                           chords=[frozenset(slot_at(grid=grid, onset=start).chord_pcs) for start in starts])
    triad = realised_triad(key=plan.home_key, root=natural_scale(parse_key(plan.home_key))[0])
    for s, first, last in section_spans(draw=plan.draw, rules=rules):
        faults = [] if s.gesture != _HEAD else head_faults(
            notes=timed(bars=bars[first - 1:last], grain=rules.surface.grain, bar=bar), tonic=plan.tonic,
            triad=triad, span=rules.span, metre=plan.draw.metre, lengths=rules.heads[plan.draw.metre],
            following=bars[last][0])
        assert not faults, f"the {s.role} (bars {first}-{last}) breaks Q4 condition(s) {faults}: {bars[first - 1:last]}"
    line = tuple(_written(onset=onset, length=length, pitch=pitch, grid=grid)
                 for onset, length, pitch in timed(bars=bars, grain=rules.surface.grain, bar=bar))
    backstop(notes=spell_and_emit(raw={SOLO_VOICE: [(n.onset, n.duration, n.midi, n.degree) for n in line]},
                                  harmonic_grid=grid), metre=plan.draw.metre, open_strings=open_strings)
    return line, states


def backstop(*, notes: Sequence[Note], metre: tuple[int, int], open_strings: frozenset[int]) -> None:
    """Refuse a line -- its notes as they sound -- that the checker's literal-repeat gate (with P1) would refuse:
    a design fault, never a filter."""
    found = _check_literal_repeats(by_voice={SOLO_VOICE: list(notes)}, metre=metre,
                                   open_strings={SOLO_VOICE: open_strings})
    assert not found, (
        f"the passage surface closed a loop the literal-repeat gate refuses ({[f.detail for f in found]}): a held "
        f"figure repeats only on a walk hold, which the guard allows once, and a pin passage's walker moves every "
        f"bar -- so this is a design fault in the frame or its figures, never a draw to retry")


def _written(*, onset: Fraction, length: Fraction, pitch: int, grid: HarmonicGrid) -> LineNote:
    """A sounding pitch as the line writes it: the natural its slot raises to it, and its degree there."""
    slot = slot_at(grid=grid, onset=onset)
    key = parse_key(slot.local_key)
    written = natural(pitch, key, frozenset(slot.raised_natural_pcs))
    return LineNote(onset=onset, duration=length, midi=written, degree=degree(written, key))
