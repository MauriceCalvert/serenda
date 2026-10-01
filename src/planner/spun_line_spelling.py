"""What the render's speller can re-spell around each onset of G's principal over one spun span (docs/Tier3_Design/
figure_memory.md A.0 R33b): the facts L's spelling-neutral departures read (`line_kernel_types.Spelling`), which the
kernel's pruning judges (`spelling_neutral`, the filter's one home).

The span is read as the render spells it (`spun_line_span.span_raw`: one `spell_lines` per span), so no fact crosses
a span start, nor therefore a carrier swap. On G's surface:
- X(s), per slot: its `raised_natural_pcs` (pass 1) with every natural pitch class G's FIRST-PASS spelling raises at a
  note in that slot, over every line of the span (`spell_line`'s passes 1-2). Pass 2 raises a natural sixth against a
  raised seventh in the NEXT note's slot, so a slot's own raises do not bound what sounds raised in it;
- per note of the principal: whether its previous note in the span lies on a pitch class its own slot raises (pass
  1's stepwise-descent exception reads the next note), and its next note's natural MIDI where the first pass raises it.
A departure `spelling_neutral` admits is natural in both passes and moves no other note's first-pass spelling, so no
suppression or revert can tell the two surfaces apart off the departure. The post-solve assert
(`spun_line_solve.assert_sounding`) still refuses, never repairs, a surface that disagrees (L030).
"""
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import FigurationSpec, HarmonicGrid
from common.domain_line_plan import RawNote
from planner.line_kernel_types import Spelling
from planner.spun_line_span import Sounded, span_raw
from theory.grid_harmony import slot_at, spell_line


def _lifted(lines: dict[int, list[RawNote]], first: dict[int, list[int]], grid: HarmonicGrid
            ) -> dict[Fraction, frozenset[int]]:
    """Per slot (by its start, as the speller keys a slot), the natural pitch classes G's first pass raises there."""
    found: dict[Fraction, set[int]] = {}
    for part, notes in lines.items():
        for (onset, _d, midi, _g), heard in zip(notes, first[part], strict=True):
            if heard != midi:
                found.setdefault(slot_at(grid=grid, onset=onset).start, set()).add(
                    midi % PIECE_OCTAVE_SEMITONES)  # lawcheck: L028 midi -> pitch class
    return {start: frozenset(pcs) for start, pcs in found.items()}


def span_spelling(*, spec: FigurationSpec, part: int, sounded: Sounded, grid: HarmonicGrid
                  ) -> dict[Fraction, Spelling]:
    """Per onset of *part*'s line over *spec* -- G's principal, as *sounded* holds it -- the speller's facts there
    (module docstring)."""
    lines: dict[int, list[RawNote]] = {p: sorted(notes, key=lambda n: n[0])
                                       for p, notes in span_raw(spec=spec, sounded=sounded).items()}
    first: dict[int, list[int]] = {p: spell_line(midis=[m for _o, _d, m, _g in notes],
                                                 onsets=[o for o, _d, _m, _g in notes], grid=grid)
                                   for p, notes in lines.items()}
    lifted: dict[Fraction, frozenset[int]] = _lifted(lines, first, grid)
    own: list[RawNote] = lines[part]
    assert len({o for o, _d, _m, _g in own}) == len(own), (
        f"span at bar {spec.start_bar}: part {part} sounds two notes at one onset -- a line sounds one note per onset")
    facts: dict[Fraction, Spelling] = {}
    for i, (onset, _d, _midi, _g) in enumerate(own):
        slot = slot_at(grid=grid, onset=onset)
        before: RawNote | None = own[i - 1] if i else None
        raised_next: bool = i + 1 < len(own) and first[part][i + 1] != own[i + 1][2]
        facts[onset] = Spelling(
            raised=slot.raised_natural_pcs | lifted.get(slot.start, frozenset()),
            follows_raisable=before is not None and before[2] % PIECE_OCTAVE_SEMITONES in slot_at(  # lawcheck: L028 midi -> pitch class
                grid=grid, onset=before[0]).raised_natural_pcs,
            raised_next=own[i + 1][2] if raised_next else None)
    return facts
