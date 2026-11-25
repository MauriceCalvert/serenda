"""The figure's SECTIONAL RHYTHM (`data/grammars/device_schedule/figure_rhythms/<name>.yaml`, named by the texture
preset's `figure_rhythm`): the device walk's blocks are grouped into sections of at least `min_section_bars`, the first
states the cell as the grammar's `opening`, and every later section draws one treatment the cell can carry, by
weight (a weight-0 treatment is never drawn), never the cell the previous section played; a head that carries no
other drawable treatment continues the previous section's. A treatment restates the piece's HEAD cell in a one-beat
rhythm pattern (planner.cell_beat_rhythm), so every consumer downstream -- the register trajectory, the relief
gate, fill 1, the echo stamp -- reads the treated cell off the span. A span carrying another cell (the companion,
a climax diminution, a liquidation augment) is left as it is: it is already its own rhythmic event.

A treatment the cell cannot carry is not a candidate: a statement of whole beats each holding the pattern's notes,
a currency `planner.peer_rhythm_source.serves_figure` admits over the section's spans (the one currency authority:
it refuses only over a moving-peer dialogue), and an attack at every chord window of every bar of the section
(`theory.cell_attack`). A texture that names no grammar is untouched. Drawn on its own seed stream (A005), so no
other draw moves."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from axis_draw.axis_streams import axis_rng
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.domain_figure_rhythm import FigureRhythmGrammar, FigureRhythmTreatment
from common.figure_currency import cell_currency
from planner.cell_beat_rhythm import beat_rhythm_cell, beat_rhythm_kept
from planner.figure_rhythm_load import load_figure_rhythm
from planner.peer_rhythm_source import serves_figure
from theory.cell_attack import attacks_every_chord
from theory.metre import bar_length, beat_length

_FIGURE_RHYTHM_SALT: int = 0xF1E7A   # the section-treatment stream, distinct from every other planner salt


def stamp_figure_rhythm(
    *, spans: list[FigurationSpec], blocks: list[tuple[int, int, str]], grammar: str, metre: tuple[int, int],
    seed: int, grid: HarmonicGrid,
) -> list[FigurationSpec]:
    """*spans* with each section's head-cell spans restated in the section's drawn rhythm; unchanged without a
    *grammar* or a spun span."""
    spun = sorted((s for s in spans if s.spun_cell is not None), key=lambda s: s.start_bar)
    if not grammar or not spun:
        return spans
    g: FigureRhythmGrammar = load_figure_rhythm(name=grammar)
    head: GestureCell = spun[0].spun_cell
    rng = axis_rng(seed=seed, salt=_FIGURE_RHYTHM_SALT)
    plan: list[tuple[int, int, str, GestureCell]] = []
    for first, last in _sections(blocks=blocks, spun=spun, min_bars=g.min_section_bars):
        section = [s for s in spun if s.spun_cell == head and first <= s.start_bar <= last]
        bars = [b for s in section for b in range(s.start_bar, s.start_bar + s.bars)]
        assert all(b <= last for b in bars), f"a head span crosses the section b{first}-{last}: sections are blocks"
        options = [(t.name, t.weight, c) for t in g.treatments
                   if (c := _carried(t=t, head=head, beat=Fraction(beat_length(metre=metre)))) is not None
                   and serves_figure(spans=section, metre=metre, currency=cell_currency(c))
                   and all(attacks_every_chord(cell=c, bar=b, bar_length=bar_length(metre=metre), grid=grid)
                           for b in bars)]
        if not plan:   # the opening is stated, never drawn
            opening = [o for o in options if o[0] == g.opening]
            assert opening, f"figure rhythm {g.name!r}: the opening {g.opening!r} cannot carry the head cell {head}"
            plan.append((first, last, opening[0][0], opening[0][2]))
            continue
        chosen = [o for o in options if o[1] > 0 and o[2] != plan[-1][3]]
        if not chosen:   # the head carries no other drawable treatment: the section continues the previous one
            plan.append((first, last, plan[-1][2], plan[-1][3]))
            continue
        name, _w, cell = rng.choices(chosen, weights=[o[1] for o in chosen])[0]
        plan.append((first, last, name, cell))
    return [_restated(span=s, plan=plan) if s.spun_cell == head else s for s in spans]


def _restated(*, span: FigurationSpec, plan: list[tuple[int, int, str, GestureCell]]) -> FigurationSpec:
    """*span* carrying its section's treatment (the trace's FIGURE line and bar labels read the name)."""
    a, b, name, cell = next(p for p in plan if p[0] <= span.start_bar <= p[1])
    return replace(span, spun_cell=cell, figure_rhythm=name)


def _carried(*, t: FigureRhythmTreatment, head: GestureCell, beat: Fraction) -> "GestureCell | None":
    """*head* restated in *t* at this *beat*, or None where it cannot carry it."""
    if t.beats is None:
        return head
    pattern = t.beats.get(beat)
    kept = None if pattern is None else beat_rhythm_kept(cell=head, pattern=pattern, beat=beat)
    return None if kept is None else beat_rhythm_cell(cell=head, kept=kept, pattern=pattern)


def _sections(*, blocks: list[tuple[int, int, str]], spun: list[FigurationSpec],
              min_bars: int) -> list[tuple[int, int]]:
    """Runs of whole blocks holding a spun span, a new run opening once the current one holds *min_bars*."""
    starts = {s.start_bar for s in spun}
    out: list[tuple[int, int]] = []
    for start, bars, _dev in blocks:
        if not any(start <= b < start + bars for b in starts):
            continue
        if out and out[-1][1] - out[-1][0] + 1 < min_bars:
            out[-1] = (out[-1][0], start + bars - 1)
            continue
        out.append((start, start + bars - 1))
    return out
