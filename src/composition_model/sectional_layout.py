"""The SECTIONAL Form's LAYOUT (docs/Tier3_Design/toccata.md S6d.2, S6h.3): the piece's draws and the sections they
make, one pure function of the brief (A005), read alike by `SectionalModel.body_bars`, its `plan_spine` (the key
journey) and `build_spans` (the spans).

- **Draws.** The free opening's two (`planner.opening_draw`: the sweep, and the Adagio opening's support) from the
  genre slice's `t1.yaml`; the Adagio body's one (`planner.body_draw`) from its `t2.yaml`.
- **Sections.** The sweep over the free line's bars; the Adagio opening over its row's; the BODY's key areas
  (`composition_model.sectional_body`), the last home area ending in the APPROACH where the drawn row's top runs faster
  into the close. The body is their sum, and the base spine appends the engine's close after it. The `fast_arioso`
  idiom's body opens with a FAST area in the home key (`planner.fast_plan.fast_bars`, toccata.md S6s.2), the arioso's
  areas after it from `slow_start`.
- **Spans** (`section_specs`): the sweep and the opening as T1 built them; one CHORDAL span per key area (the approach's
  bars cut from the last); the approach, a struck support. Each span's `from_key` is its area's key; the grid keys its
  slots from the key journey, and the plan asserts the two agree.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (FIGURE_FAMILY_CHORDAL, FIGURE_FAMILY_STRUCK_SUPPORT, FIGURE_FAMILY_SWEEP,
                              SECTIONAL_IDIOM_FAST_ARIOSO, SECTIONAL_IDIOM_IMITATION, SECTIONAL_IDIOM_SEQUENCE,
                              SECTIONAL_IDIOMS)
from common.domain import FigurationSpec, ResolvedBrief
from common.domain_sequence import SequenceRow
from common.domain_support import SupportDraw
from common.domain_sweep import SweepDraw
from composition_model.sectional_body import (APPROACH_BARS, BodyArea, approach_value, body_areas, body_journey,
                                             tonic_area)
from composition_model.sectional_sequence import home_area, sequence_specs
from planner.body_draw import body_cells, draw_body, fast_cells, recit_cells
from planner.body_witnesses import BodyRow
from planner.fast_plan import fast_bars
from planner.cell_rows import CellRow
from planner.opening_draw import draw_opening
from planner.sequence_draw import draw_sequence
from theory.metre import bar_length

# The slice's witness files under data/mined/<plan_models>/: the free opening's (tools/mine_toccata_openings.py) and
# the Adagio body's (tools/mine_toccata_adagios.py).
_OPENING_FILE: str = "t1.yaml"
_BODY_FILE: str = "t2.yaml"
_SEQUENCE_FILE: str = "seq.yaml"        # the sequence body's (tools/mine_toccata_sequences.py, S6q.2)


@dataclass(frozen=True)
class Layout:
    sweep: SweepDraw
    opening: SupportDraw
    row: BodyRow
    areas: tuple[BodyArea, ...]
    approach: Fraction | None               # the top's value in the approach; None where the body runs to the close
    journey: list[tuple[int, str]]          # the key journey, real bars
    cells: tuple[CellRow, ...]              # the body's cell vocabulary (S6i.3): its ideas draw from it
    recit: tuple[CellRow, ...]              # the RECIT kind's vocabulary, 903/1's Recitativ (S6l)
    fast: tuple[CellRow, ...]               # the COUNTER kind's vocabulary, the fast sections' counterpoint (S6n)
    sequence: SequenceRow | None = None     # the SEQUENCE body's row (S6q.2); None on a chordal body
    slow_start: int | None = None           # the arioso's first bar after a FAST section (S6s.2); None without one

    @property
    def body_start(self) -> int:
        return self.sweep.bars + self.opening.bars + 1

    @property
    def arioso_start(self) -> int:
        """The arioso's first bar: after the fast section where there is one (S6s.2), else the body's."""
        return self.body_start if self.slow_start is None else self.slow_start

    @property
    def body_bars(self) -> int:
        return self.sweep.bars + self.opening.bars + sum(a.bars for a in self.areas)

    @property
    def chordal_end(self) -> int:
        """The first bar after the chordal body: the approach's first, else the close's."""
        return self.body_bars + 1 - (APPROACH_BARS if self.approach is not None else 0)

    @property
    def links(self) -> int:
        """The sequence body's links: its bars before the approach (S6q.2)."""
        assert self.sequence is not None, "the links are a sequence body's; this body is chordal"
        return self.chordal_end - self.body_start


def _slice(brief: ResolvedBrief) -> str:
    assert brief.plan_models, (
        f"genre {brief.genre!r} names no `plan_models:`; the sectional Form draws its sections from a mined witness "
        f"slice (e.g. toccata: data/mined/toccata/t1.yaml, t2.yaml)")
    return brief.plan_models


def opening_draws(*, brief: ResolvedBrief) -> tuple[SweepDraw, SupportDraw]:
    """The free opening's two draws."""
    return draw_opening(named=f"{_slice(brief)}/{_OPENING_FILE}", genre=brief.genre, metre=tuple(brief.metre),
                        seed=brief.seed)


def piece_layout(*, brief: ResolvedBrief) -> Layout:
    """The piece's draws and sections (module docstring)."""
    sweep, opening = opening_draws(brief=brief)
    row: BodyRow = draw_body(named=f"{_slice(brief)}/{_BODY_FILE}", genre=brief.genre, metre=tuple(brief.metre),
                             seed=brief.seed)
    assert brief.idiom in SECTIONAL_IDIOMS, (
        f"genre {brief.genre!r}: the sectional Form's idiom names the body's process, one of "
        f"{sorted(SECTIONAL_IDIOMS)}, got {brief.idiom!r} (the genre file's `idiom:` or --idiom)")
    sequence: SequenceRow | None = draw_sequence(
        named=f"{_slice(brief)}/{_SEQUENCE_FILE}", genre=brief.genre, metre=tuple(brief.metre),
        seed=brief.seed) if brief.idiom == SECTIONAL_IDIOM_SEQUENCE else None
    start: int = sweep.bars + opening.bars + 1
    # The IMITATION idiom's body is the suite's next movement (toccata_implement.md S4e): its own, the tonic and the
    # approach.
    # The FAST_ARIOSO idiom's body (toccata.md S6s.2 item 1): a fast section in the home key, then the arioso's areas.
    lead_bars: int = fast_bars(seed=brief.seed) if brief.idiom == SECTIONAL_IDIOM_FAST_ARIOSO else 0
    lead_in: tuple[BodyArea, ...] = (
        (BodyArea(key=brief.home_key, start_bar=start, bars=lead_bars),) if lead_bars else ())
    areas = (home_area(row=row, home=brief.home_key, start_bar=start) if sequence is not None
             else tonic_area(home=brief.home_key, start_bar=start) if brief.idiom == SECTIONAL_IDIOM_IMITATION
             else lead_in + body_areas(row=row, home=brief.home_key, start_bar=start + lead_bars))
    run: Fraction | None = approach_value(row=row, bar=bar_length(metre=brief.metre))
    assert run is None or areas[-1].bars >= APPROACH_BARS, (
        f"{row.work}: the last home area has {areas[-1].bars} bars, under the approach's {APPROACH_BARS}")
    cells: tuple[CellRow, ...] = body_cells(named=f"{_slice(brief)}/{_BODY_FILE}", genre=brief.genre)
    return Layout(sweep=sweep, opening=opening, row=row, areas=areas, approach=run, cells=cells,
                  recit=recit_cells(named=f"{_slice(brief)}/{_BODY_FILE}", genre=brief.genre),
                  fast=fast_cells(named=f"{_slice(brief)}/{_BODY_FILE}", genre=brief.genre),
                  journey=body_journey(areas=areas, home=brief.home_key), sequence=sequence,
                  slow_start=start + lead_bars if lead_bars else None)


def section_specs(*, layout: Layout, roots: tuple[int, ...], home: str, lead: int) -> list[FigurationSpec]:
    """The piece's spans, each with its bars' roots (module docstring); the plans are stamped later."""
    s, o = layout.sweep.bars, layout.opening.bars
    out: list[FigurationSpec] = [
        FigurationSpec(start_bar=1, bars=s, from_key=home, progression=roots[:s], figure_family=FIGURE_FAMILY_SWEEP),
        FigurationSpec(start_bar=s + 1, bars=o, from_key=home, progression=roots[s:s + o],
                       figure_family=FIGURE_FAMILY_STRUCK_SUPPORT, lead_part=lead)]
    if layout.sequence is not None:
        out.extend(sequence_specs(row=layout.sequence, start_bar=layout.body_start, links=layout.links, roots=roots,
                                  home=home, lead=lead))
    for a in ([] if layout.sequence is not None else layout.areas):
        bars: int = min(a.bars, layout.chordal_end - a.start_bar)
        if bars > 0:
            out.append(FigurationSpec(start_bar=a.start_bar, bars=bars, from_key=a.key,
                                      progression=roots[a.start_bar - 1:a.start_bar - 1 + bars],
                                      figure_family=FIGURE_FAMILY_CHORDAL, lead_part=lead))
    if layout.approach is not None:
        first: int = layout.chordal_end
        out.append(FigurationSpec(start_bar=first, bars=APPROACH_BARS, from_key=home,
                                  progression=roots[first - 1:first - 1 + APPROACH_BARS],
                                  figure_family=FIGURE_FAMILY_STRUCK_SUPPORT, lead_part=lead))
    assert sum(f.bars for f in out) == layout.body_bars, (
        f"the spans take {sum(f.bars for f in out)} bars, the layout {layout.body_bars}")
    return out
