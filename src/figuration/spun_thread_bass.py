"""The threaded spin's ACTIVE descending-fifths bass (design 4.4).

Replaces the ``spun_gesture`` held-oblique support with a MOVING line: the wheel roots on
the strong beats (the audible circle of fifths, the structural engine), each a chord tone
on the walk side of the figure, threaded stepwise from the previous bass and contrary-motion
biased against the figure. Forfeiting the held support's free D013 safety, the bass is made
parallel-safe CONSTRUCTIVELY -- never a detect-only validator (a deterministic renderer has
no backtrack, so a detected parallel would be a crash, not a fix):

- an intra-span parallel-perfect VETO against the figure's motion INTO each strong beat --
  the figure note sounding just before the beat vs the note attacking on it (the checker
  samples verticals at every common offset, so the leak is the figure semiquaver immediately
  before the bass moves, not the figure at the previous strong beat);
- a SEAM veto -- the span's opening bass forms an imperfect interval with the figure, so a
  span boundary can never be one end of a parallel perfect into the abutting phase.

A contrary-motion placement can never be a parallel perfect, and the chord offers several
octave placements, so a safe seat always exists (asserted, not fallen back to). The "bass" is
the walk-side complement line: genuinely below the figure in a soprano-led span, above the low
figure in a bass-led span (the carrier-swap), so voice 0 stays above voice 1 (L004) either
way. Determinism (A005): a function of the figure, the grid and the metre.
"""

from fractions import Fraction

from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.domain import HarmonicGrid, Instrument
from figuration.figuration_walk_line import _walk_parallel
from figuration.spun_thread_figure import RawMidi
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range

# Interval class of a fourth (mod 12): a chord-tone-over-chord-tone fourth is admissible in
# figuration but preferred against on the strong-beat skeleton, so downbeats favour
# thirds/sixths/fifths/octaves.
#
# Both this term and `_seam_imperfect` measure the interval with abs() before folding, and that
# is load-bearing rather than cosmetic. The walk line is BELOW the figure on a soprano-led span
# and ABOVE it on a bass-led one (the carrier swap -- see the `fig_is_upper` branch in the
# candidate loop), so a signed `(fig_here - m) % 12` reads the two cases differently: a bass-led
# fourth folds to 7 and escapes the term entirely, while a bass-led FIFTH folds to 5 and is
# penalised as though it were the fourth. The term was exactly inverted for half of this
# family's spans, and `_seam_imperfect` likewise failed to see a fifth at a bass-led seam --
# which is the one interval it exists to keep off a phase boundary. An interval class has no
# direction; every other consonance test in the tree folds `abs(...) % 12` (the checker's
# `piece_checker_dissonance`, `figuration_spun_vertical._consonance_rank`), and these now agree
# with them.
_FOURTH_IC: int = 5


def _fig_at(fig_raw: list[RawMidi], onset: Fraction) -> int:
    """The figure MIDI sounding at ``onset`` -- the last figure note attacking no later
    (the span opens on its first note, so any strong beat has one)."""
    cur: int = fig_raw[0][2]
    for o, _d, m in fig_raw:
        if o > onset:
            break
        cur = m
    return cur


def _fig_before(fig_raw: list[RawMidi], onset: Fraction) -> int | None:
    """The figure MIDI attacking immediately before ``onset`` (the last note strictly
    earlier), or None at the span's open. This -- not the figure at the previous strong
    beat -- is the voice the checker pairs against the previous bass when the bass moves
    ON the beat (the common-offset vertical just before the move)."""
    before: int | None = None
    for o, _d, m in fig_raw:
        if o >= onset:
            break
        before = m
    return before


def _bass_pos(
    *, pcs: frozenset[int], root_pc: int, is_downbeat: bool, fig_here: int,
    fig_before: int | None, prev_bass: int | None, seam_fig: int | None,
    walk_target: int, fig_is_upper: bool, inst: Instrument, pedal: bool = False,
) -> int:
    """One strong-beat bass MIDI: a chord tone on the walk side of the figure, in range,
    forming NO parallel perfect with the figure's motion into this beat (D013). At a span
    boundary (``seam_fig`` set -- the figure note the SEAM vertical pairs with) it prefers an
    IMPERFECT interval so the boundary cannot be one end of a parallel perfect into the
    abutting phase; otherwise it prefers the ROOT on the downbeat, then contrary motion, then
    a stepwise/centred placement (and against a bare fourth). Asserts a safe seat exists -- a
    construction bug, never a silent fallback.

    ``pedal`` (the pedal_leap sustained bass) restricts the candidates to the chord ROOT --
    a held root pedal -- so only its OCTAVE is chosen (parallel-safe, on the walk side); the
    D013 veto still gates the barline motion into each held root."""
    target: int = prev_bass if prev_bass is not None else walk_target
    candidate_pcs: frozenset[int] = frozenset({root_pc}) if pedal else pcs
    legal: list[int] = []
    for pc in candidate_pcs:
        for octave in range(0, 10):
            m: int = pc + 12 * octave
            if m < inst.sounding_low or m > inst.sounding_high:
                continue
            if (m >= fig_here) if fig_is_upper else (m <= fig_here):
                continue   # stay on the walk side of the figure (no crossing, L004)
            if (
                fig_before is not None and prev_bass is not None
                and _walk_parallel(prev_bass, fig_before, m, fig_here)
            ):
                continue   # D013 veto: the figure's motion INTO this beat over the bass move
            legal.append(m)
    assert legal, (
        f"no parallel-safe walk-side chord tone for the active bass under figure "
        f"{fig_here} in [{inst.sounding_low}, {inst.sounding_high}] on chord {sorted(pcs)} "
        f"-- widen the candidate seat (a contrary placement is always parallel-safe)"
    )

    def _contrary(m: int) -> int:
        if prev_bass is None or fig_before is None:
            return 0
        bass_dir: int = (m > prev_bass) - (m < prev_bass)
        fig_dir: int = (fig_here > fig_before) - (fig_here < fig_before)
        return 0 if bass_dir * fig_dir < 0 else 1

    def _seam_imperfect(m: int) -> int:
        if seam_fig is None:
            return 0
        return 0 if abs(seam_fig - m) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES else 1

    return min(legal, key=lambda m: (
        _seam_imperfect(m),                                 # imperfect at a span boundary
        0 if (is_downbeat and m % 12 == root_pc) else 1,    # roots on the downbeat
        _contrary(m),                                       # contrary-motion bias
        1 if abs(fig_here - m) % 12 == _FOURTH_IC else 0,   # avoid a bare fourth
        abs(m - target),                                    # stepwise / centred
    ))


def render_thread_bass(
    *, fig_raw: list[RawMidi], span_start: Fraction, span_end: Fraction,
    harmonic_grid: HarmonicGrid, bar_length: Fraction, metre: tuple[int, int],
    walk_target: int, fig_is_upper: bool, inst: Instrument, pedal: bool = False,
) -> list[RawMidi]:
    """The active bass over [span_start, span_end): a chord tone per strong beat, held to the
    next, threaded and parallel-safe. Returns (onset, duration, midi) triples.

    ``pedal`` (the pedal_leap sustained bass under the soprano-led wheel span) holds the
    chord ROOT once per BAR (a downbeat), sustained the whole bar -- the 'held pedal while
    the high voice carries' half of the idiom (the leaping arpeggio is the bass-led span's
    low figure). Default False = the active per-strong-beat descending-fifths walk,
    byte-identical."""
    onsets: list[Fraction] = strong_beat_onsets_in_range(
        start=span_start, end=span_end, metre=metre)
    if pedal:
        onsets = [o for o in onsets if o % bar_length == 0]   # one held root per bar
    assert onsets, f"no strong beat in the wheel span [{span_start}, {span_end})"
    # The seam verticals the abutting phases pair against: the figure's FIRST note at the
    # span's open, its LAST at its close (which sounds under the held final bass). Forcing
    # these imperfect keeps a span boundary off both ends of any parallel perfect.
    fig_open: int = fig_raw[0][2]
    fig_close: int = fig_raw[-1][2]
    out: list[RawMidi] = []
    prev_bass: int | None = None
    for j, onset in enumerate(onsets):
        end: Fraction = onsets[j + 1] if j + 1 < len(onsets) else span_end
        seam_fig: int | None = (
            fig_open if j == 0 else fig_close if j == len(onsets) - 1 else None)
        slot = slot_at(grid=harmonic_grid, onset=onset)
        pos: int = _bass_pos(
            pcs=slot.chord_pcs, root_pc=slot.root_pc,
            is_downbeat=(onset % bar_length == 0), fig_here=_fig_at(fig_raw, onset),
            fig_before=_fig_before(fig_raw, onset), prev_bass=prev_bass, seam_fig=seam_fig,
            walk_target=walk_target, fig_is_upper=fig_is_upper, inst=inst, pedal=pedal)
        out.append((onset, end - onset, pos))
        prev_bass = pos
    return out
