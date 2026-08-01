"""The pedal phase's SCALE bar: a stepwise diatonic cascade over the held drone (#0165).

The pedal renderer realised the arpeggio family only, so every gather bar spun the same
three chord tones -- ``_figure_tones`` returns exactly ``[close, mid, peak]`` and the role
wave cycles those three. Over a five-bar pedal arrival that is three pitches per two-bar
unit, which is what blind evaluators heard as the arch "running out rather than arriving"
(#0246). The mined upper-verb distribution over real pedal points is roughly 60% arpeggio /
40% scale, and the missing 40% is this.

DRONE BARS ONLY, and that is the design rather than a restriction (#0165's own re-diagnosis).
Over a held pedal the bass is oblique against anything above it, and
``is_parallel_perfect_pair`` excludes oblique motion outright, so a stepwise run over a drone
cannot make a parallel perfect -- clean by CONSTRUCTION, in exactly the way the arpeggio
branch is clean by its chord-tone construction. Over a WALKING bass it is the classic
parallel generator, which is why the walk bars keep the arpeggio. It is also the musical
distinction: over a standing bass the upper voice may run freely; over a moving one it must
be steered.

The cascade keeps the two invariants the role wave exists to hold: it OPENS on the peak (the
bar's bright outward extreme, the emergent melody note) and CLOSES on the anchor (the chord
tone IMPERFECT against the bass), so the bar seam and the span->cadence seam stay imperfect
and D013 is satisfied by the same construction as before.

Determinism (A005): the rhythm is the arpeggio family's own computed budget and the pitches
are a walk down the diatonic ladder; no RNG here (the planner draws WHICH bars cascade).
"""

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicSlot
from figuration._skeleton import PosMidi
from figuration.figuration_arpeggio_voicing import RawNote, _bar_figure_notes
from figuration.rhythm_budget import choose_soprano_rhythm, soprano_note_count

# Fewest diatonic positions a cascade needs before it is a scale rather than a neighbour
# figure: a start, a passing note and an arrival. Below that the run would be a two-note
# oscillation labelled "scale", which is a D003 lie, so the builder asserts instead.
_MIN_CASCADE_POSITIONS: int = 3


def _cascade_run(*, peak_pos: int, close_pos: int, bar: int) -> list[int]:
    """The diatonic positions from the bar's peak to its anchor INCLUSIVE, one step apart --
    downward where the figure leads high, upward where it leads low, so the same walk serves
    both register roles without a branch."""
    direction: int = 1 if close_pos >= peak_pos else -1
    run: list[int] = list(range(peak_pos, close_pos + direction, direction))
    assert len(run) >= _MIN_CASCADE_POSITIONS, (
        f"bar {bar}: the figure's peak ({peak_pos}) and anchor ({close_pos}) are "
        f"{len(run)} diatonic position(s) apart, too close for a scale run. A cascade "
        f"needs at least {_MIN_CASCADE_POSITIONS}; this bar must take the arpeggio "
        f"instead -- fix the planner's pedal_scale_bars draw, not this builder."
    )
    return run


def bar_scale_notes(
    *, bar: int, spec: FigurationSpec, slot: HarmonicSlot, tones: list[int],
    bar_start: Fraction, bar_length: Fraction, metre: tuple[int, int], pos_midi: PosMidi,
) -> list[RawNote]:
    """This DRONE bar's figure as a stepwise cascade: the diatonic run peak -> anchor,
    repeated from the peak whenever it reaches the anchor, tiled across the SAME attack
    budget the arpeggio branch would have taken (A007 -- one density arc, whichever surface
    the bar runs), and forced to close on the anchor.

    *slot* is accepted so the two per-bar figure builders share one signature and the
    renderer's branch is a dispatch rather than a re-plumbing; the cascade's pitches come
    from the tone stack, which the caller has already voiced against this bar's chord."""
    arc_pos: Fraction = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))
    s_count: int = soprano_note_count(
        arc_pos=arc_pos, metre=metre, bar_length=bar_length)
    s_durs: list[Fraction] = choose_soprano_rhythm(
        bar_length=bar_length, metre=metre, zone_onset=bar_start, count=s_count)
    close_pos, _mid_pos, peak_pos = tones
    run: list[int] = _cascade_run(peak_pos=peak_pos, close_pos=close_pos, bar=bar)
    positions: list[int] = [run[i % len(run)] for i in range(len(s_durs))]
    if len(positions) > 1:
        positions[-1] = close_pos            # close on the anchor (imperfect against the bass)
    out: list[RawNote] = []
    t: Fraction = bar_start
    for pos, dur in zip(positions, s_durs):
        out.append((t, dur, pos_midi(pos), (pos % 7) + 1))
        t += dur
    return out


def drone_figure_notes(
    *, bar: int, spec: FigurationSpec, slot: HarmonicSlot, tones: list[int],
    bar_start: Fraction, bar_length: Fraction, metre: tuple[int, int], pos_midi: PosMidi,
) -> list[RawNote]:
    """This DRONE bar's figure notes: the stepwise cascade where the planner drew the bar
    into ``spec.pedal_scale_bars``, the broken chord everywhere else.

    The surface dispatch lives HERE, beside the branch it introduces, rather than in the span
    renderer: the two builders are one decision with two faces and belong together (A007), and
    the renderer keeps exactly one call per bar. The arpeggio branch's rhythm outputs
    (``s_count`` / ``s_durs`` / ``drive``) are the WALK bar's business -- a drone bar's bass is
    the fixed pedal, which needs none of them -- so only the notes come back."""
    if bar in (spec.pedal_scale_bars or frozenset()):
        return bar_scale_notes(
            bar=bar, spec=spec, slot=slot, tones=tones, bar_start=bar_start,
            bar_length=bar_length, metre=metre, pos_midi=pos_midi,
        )
    notes, _s_count, _s_durs, _drive = _bar_figure_notes(
        bar=bar, spec=spec, slot=slot, tones=tones, bar_start=bar_start,
        bar_length=bar_length, metre=metre, pos_midi=pos_midi,
    )
    return notes
