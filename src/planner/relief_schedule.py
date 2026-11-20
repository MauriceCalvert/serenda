"""WHICH bars the spun figure BREATHES on -- drawn per piece, never a modulus (P1a).

`spun_elaboration` augmented the cell on every bar whose ABSOLUTE index was a multiple of an
authored `_RELIEF_PERIOD = 3`. Two defects in one line. It was L028 family 2 and D018 -- a
modulus on a bar index taking a musical decision from a fixed number -- and the number was
wrong: 33% against the slice's measured 5.14% pooled, median 2.4%
(`planner_authority_measurements.md` S10, which carries the definition of a relief bar, the
full per-movement population and the limits). The figure was asked to breathe about six and a
half times as often as Bach's running preludes do.

It also sat, undetected, in exact phase with the carrier swap's role period of 3 (`bass_led_bars`), so
every bass-led turn of the carrier swap landed on the thinned bar and the bass never received
the running figure. **That lock dissolves here because the drawn RATE is 5% and its spread
period is therefore about 20 -- coprime to 3 and to `CARRIER_SWAP_COPRIME_BARS = 7` -- and NOT
because drawing dissolves locks.** A draw at a rate near 1/3 would have re-phased the lock and
left it standing. The contingency is the measurement; see `vm_implementation.md` S4a P1b.

**Why the population and not its mean.** 26 of the 78 measured movements relieve NEVER and one
carries 44.2%. A single pooled 5/95 asserts "every piece breathes 5%" where the corpus says
"most barely breathe and a few breathe a lot" -- a mean standing in for a distribution nobody
looked at, which is #0293's hazard. The precedent is `data/mined/_corpus/chord_quality.yaml`,
whose header states the same reason for carrying `profiles` beside its pooled `marginal`: the
pooled row alone hands every piece the corpus mean. A piece that never relieves is a legal
outcome here, and it is the commonest one.

Drawn in the PLANNER and carried on the `FigurationSpec` (A005): the executor draws no RNG, and
two seeds breathe on different bars. The shape is `composition_model.pedal_surface`'s verbatim
-- absolute bars, an independent weighted draw per candidate.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_RELIEF_AUGMENT
from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from rng import RngSource
from theory.cell_attack import attacks_every_chord
from theory.chord_spelling import quality_tone_pcs
from theory.metre import bar_length, is_strong_beat_onset

# The measured per-movement relief rates of the preludes slice, as integer percentages,
# ascending: 78 movements, 4,245 bars, pooled 5.14%, median 2.4%
# (planner_authority_measurements.md S10). The POPULATION, not a summary of it -- a piece
# draws one movement's rate as its own, so the corpus's shape (26 zeroes, a 44% tail) is what
# reproduces across seeds. Module-private by reach: this is the only site that draws it.
_MEASURED_RELIEF_PERCENT: tuple[int, ...] = (
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4,
    4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 9, 10, 11, 11, 12, 14, 23,
    25, 44,
)

_PERCENT: int = 100


def relieved_bar_statable(*, span: FigurationSpec, bar: int, grid: HarmonicGrid,
                           metre: tuple[int, int]) -> bool:
    """Whether *bar*, breathed (its cell augmented by `FIGURE_RELIEF_AUGMENT`), still ATTACKS at
    the start of every chord window in it (`theory.cell_attack`, the half-bar clock's re-seat rule),
    and leaves every quality-bearing slot in it enough WEAK, non-opening onsets to state its quality
    tones (the spun_weave eligibility) -- both predicted at plan time.

    The corpus rules this encodes (measurements S10.4). Bach DOES breathe on quality-bearing
    harmony -- 42.9% of his relief-bar windows are seventh-bearing, so a "no relief on
    sevenths" veto is refuted -- but a breathed quality-bearing bar never starves the chord
    (median 6 busiest-stream onsets, only 1 of 86 under 3), while every 1-onset relief bar in
    the population sits on PLAIN harmony. And his breath slows the harmony with it: the 218
    relief bars carry 217 harmony windows, about one chord a bar, against about two a running
    bar (7,754 over 4,027). So a breath that holds a note across a chord change -- the doubled
    note of a long-note cell over a half-bar split (BWV 539's 5/8, BWV 872's 3/8) -- is the one
    shape of the two Bach does not write: the figure would carry the old chord's tone into the new
    one, or state nothing of it, and every second voice seats against the figure's notes in the
    window (`spun_vertical`).
    So the gate keys on the onsets the breath leaves, never on the chord: this is root_pin.md's
    feasibility ladder acting on the rhythm plan (the planner changes the plan; the realizer
    never emits-and-fails). A whole-bar window always has its downbeat attack, so only a bar
    whose harmony changes inside it can fail the first test."""
    cell = span.spun_cell
    assert cell is not None, (
        f"bar {bar}: an elaborate span drew a relief candidate before its cell was seated -- "
        f"stamp_relief_bars must run after seat_spun_cell (device_schedule_model orders it so); "
        f"a cell-less span cannot predict its augmented onsets. Fix the model's stamp order.")
    bl: Fraction = bar_length(metre=metre)
    start: Fraction = (bar - 1) * bl
    end: Fraction = bar * bl
    # The augmented bar's onsets, exactly as spin_bar_figure/_statement_notes will tile them:
    # statements of the doubled cell laid head to tail, truncated at the bar line.
    onsets: list[Fraction] = []
    t: Fraction = start
    while t < end:
        for d in cell.durations:
            if t >= end:
                break
            onsets.append(t)
            t = t + d * FIGURE_RELIEF_AUGMENT
    breath: GestureCell = GestureCell(
        intervals=cell.intervals, durations=tuple(d * FIGURE_RELIEF_AUGMENT for d in cell.durations))
    if not attacks_every_chord(cell=breath, bar=bar, bar_length=bl, grid=grid):
        return False   # the breath holds a note across a chord change (theory.cell_attack)
    for slot in grid.slots:
        if slot.end <= start or slot.start >= end:
            continue
        need: int = len(quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc))
        if need == 0:
            continue
        free: list[Fraction] = [
            o for o in onsets
            if o > start and not is_strong_beat_onset(onset=o, metre=metre)
            and slot.start <= o < slot.end]
        if len(free) < need:
            return False
    return True


def draw_relief_bars(*, spans: list[FigurationSpec], rng: RngSource,
                     harmonic_grid: HarmonicGrid,
                     metre: tuple[int, int]) -> frozenset[int]:
    """The ABSOLUTE bars of *spans* whose figure breathes -- an augmented statement of the
    cell instead of the running one.

    Two stages. The piece draws ONE movement's measured rate as its own colour, then every bar
    of every elaborate span is an independent weighted draw at that rate, so a span is neither
    all-running nor all-relief and the breath falls where no period puts it. A rate of 0 --
    a third of the population -- yields the empty set, and a piece that never breathes is what
    the corpus most often does.

    Non-elaborate spans are not candidates: they state the base cell every bar by definition
    (`FigurationSpec.elaborate`), so a relief bar drawn on one would be read by nothing.

    A drawn bar the breath would STARVE -- a quality-bearing slot left without the weak onsets
    to state its quality tones (`relieved_bar_statable`, measurements S10.4) -- is dropped
    AFTER the draw, so the rng stream is consumed exactly as before and every other bar's
    schedule is byte-identical."""
    assert spans, "draw_relief_bars: no spans to schedule; the model must plan the body first"
    rate: int = rng.choice(_MEASURED_RELIEF_PERCENT)
    # A third of the population never relieves, and that piece must not spend a per-bar draw
    # settling a decision the rate already made: an unconditional walk here would consume the
    # content stream in proportion to the piece's LENGTH, so adding any later draw would shift
    # with it. Early return keeps the stream's shape a property of the plan, not of the bars.
    if rate == 0:
        return frozenset()
    drawn: list[tuple[FigurationSpec, int]] = [
        (sp, bar)
        for sp in spans
        if sp.elaborate
        for bar in range(sp.start_bar, sp.start_bar + sp.bars)
        if rng.randrange(_PERCENT) < rate
    ]
    return frozenset(
        bar for sp, bar in drawn
        if relieved_bar_statable(span=sp, bar=bar, grid=harmonic_grid, metre=metre))


def stamp_relief_bars(*, spans: list[FigurationSpec], rng: RngSource,
                      harmonic_grid: HarmonicGrid,
                      metre: tuple[int, int], phrase_ends: frozenset[int] = frozenset(),
                      ) -> list[FigurationSpec]:
    """Draw the piece's relief schedule and carry it on every span.

    One schedule per PIECE, stamped on all of them: a span reads only its own bars out of it,
    but the rate is the piece's colour and must not be re-drawn per span, which would hand a
    long piece more colours than a short one. Prefer eligible interior phrase ends
    for the drawn relief budget, keeping the same count and leaving the harmony intact.
    """
    relief: frozenset[int] = draw_relief_bars(
        spans=spans, rng=rng, harmonic_grid=harmonic_grid, metre=metre)
    available = sorted(
        bar for sp in spans if sp.elaborate for bar in phrase_ends - relief
        if sp.start_bar <= bar < sp.start_bar + sp.bars
        and relieved_bar_statable(span=sp, bar=bar, grid=harmonic_grid, metre=metre)
    ) if relief - phrase_ends else []
    placed = set(relief)
    for bar in sorted(relief - phrase_ends):
        if not available:
            break
        end = min(available, key=lambda candidate: abs(candidate - bar))
        available.remove(end)
        placed.remove(bar)
        placed.add(end)
    return [replace(sp, relief_bars=frozenset(placed)) for sp in spans]
