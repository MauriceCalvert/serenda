# Degree convention: 1-based. Duration convention: whole-note units.

"""The free bass under the strict canonic pair (design section 5.1, R-5): the accompanied canon.

The 2-voice octave pair has NO harmonic freedom -- both voices are one line, a rigid octave echo
one lag apart -- so the harmonic JOURNEY cannot be steered onto it (measured 2026-09-02: a
register-target cost changed nothing; the self-consonance gate decides the walk). The corpus answer,
and the design's own R-5, is a composed FREE BASS carrying the harmony while the strict pair rides on
top -- the Goldberg accompanied-canon model (canonical.db mvt 597, Canone all'Ottava: an octave pair
over a walking bass, below).

The bass is the episode `CounterpointSolver` harmonising the FIXED pair to the planned alternating
grid (`canon.canon_bass_plan`): gate-checked, never derived (D008), so the strict derivation
invariant (image voices only) is untouched. Mirrors `gait.gait_dev_span._dev_solve_bass` (the jewel),
extended to TWO frozen neighbours (the canonic voices), each resampled onto the bass's own grid.
"""

from fractions import Fraction

from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER, CounterpointSolver
from episode.solver_types import EpisodeKnot, FrozenNeighbour
from episode.solver_types_config import load_solver_config
from register.skeleton import key_pos_midi
from theory.harmony_scale import parse_key
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from weave.weave_note import Placed

from canon.canon_bass_plan import mixed_grid, progression, triad

_DEGREES_PER_OCTAVE: int = 7


def _pos_of(*, pm, midi: int, degree: int) -> int:
    """The diatonic position of a (diatonic) note from its MIDI and 1-based degree -- the octave
    placing `pm(7*octave + degree-1) == midi` (the pair is diatonic home, so it always resolves)."""
    for octave in range(0, 12):
        pos = octave * _DEGREES_PER_OCTAVE + (degree - 1)
        if pm(pos) == midi:
            return pos
    raise AssertionError(f"no diatonic position for midi={midi} degree={degree}")


def _active(sorted_notes: list[Placed], onset: Fraction) -> Placed:
    """The note of a voice sounding at `onset` (the last one starting at or before it)."""
    cur: Placed | None = None
    for p in sorted_notes:
        if p.onset <= onset:
            cur = p
        else:
            break
    assert cur is not None, f"voice silent at {onset}; the bass must enter within the texture"
    return cur


def _bass_anchor(*, pair_placed: list[Placed], bass_band: Band, span_start: Fraction, pm) -> int:
    """The bass's tonic anchor position: seated an OCTAVE below the pair's centre (voice_compass is
    the whole keyboard, not a per-voice band) -- a continuo distance that stays inside the solver's
    spacing ceiling (a bass at the pair FLOOR sits ~2 octaves under the top and overruns it -> no
    solve). The solver's `is_above` neighbours then keep it under the pair moment to moment."""
    lo, hi = bass_band
    region = sorted(p.pitch for p in pair_placed if p.onset >= span_start)
    centre: int = region[len(region) // 2] if region else (lo + hi) // 2
    target: int = min(hi, max(lo + _DEGREES_PER_OCTAVE, centre - 12))
    return min((octave * _DEGREES_PER_OCTAVE for octave in range(0, 12) if lo <= pm(octave * 7) <= hi),
               key=lambda pos: abs(pm(pos) - target))


def _pair_neighbours(
    *, pair_placed: list[Placed], onsets_abs: list[Fraction], bass_base0: int, pm,
) -> tuple[FrozenNeighbour, ...]:
    """Each fixed canonic voice resampled onto the bass grid as a FrozenNeighbour (its sounding
    diatonic position at each bass onset; `reg_off` carries the true register gap to the bass)."""
    by_voice: dict[int, list[Placed]] = {}
    for p in pair_placed:
        by_voice.setdefault(p.voice, []).append(p)
    out: list[FrozenNeighbour] = []
    for voice in sorted(by_voice):
        notes = sorted(by_voice[voice], key=lambda x: x.onset)
        positions = [_pos_of(pm=pm, midi=(a := _active(notes, o)).pitch, degree=a.degree)
                     for o in onsets_abs]
        out.append(FrozenNeighbour(
            degrees=tuple((p % _DEGREES_PER_OCTAVE) + 1 for p in positions),
            pitch_levels=tuple(p - positions[0] for p in positions),
            opening_degree=(positions[0] % _DEGREES_PER_OCTAVE) + 1,
            is_above=True, reg_off=positions[0] - bass_base0))
    return tuple(out)


def solve_free_bass(
    *, pair_placed: list[Placed], subject: WeaveLine, key: str, metre: tuple[int, int],
    bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band, bass_voice: int,
    enter_bar: int, solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
) -> list[Placed]:
    """Compose the free bass under the fixed canonic pair -- ALTERNATING motivic subject statements
    with free running passagework (`canon_bass_plan.mixed_grid`). Motivic units state the subject so
    all three voices share material; running units walk freely, carried by the chord tones. All
    gate-checked by `solve_voice` against the pair. Returns the bass `Placed` (voice `bass_voice`); an
    unsolvable bass is a loud refusal (A005/D008, no fallback)."""
    _root_pc, mode = parse_key(key=key)
    pm = key_pos_midi(key)
    total_bars: int = int(body_end / bar_length)
    prog: list[int] = progression(seed=seed, home_key=key, total_bars=total_bars)
    span_start: Fraction = (enter_bar - 1) * bar_length
    bass_base0: int = _bass_anchor(
        pair_placed=pair_placed, bass_band=bass_band, span_start=span_start, pm=pm)

    onsets_abs, grid_durs, figs = mixed_grid(
        subject=subject, prog=prog, span_start=span_start, body_end=body_end,
        bar_length=bar_length, bass_base0=bass_base0, pm=pm, seed=seed)
    rhythm_grid: list[tuple[Fraction, Fraction]] = [
        (o - span_start, d) for o, d in zip(onsets_abs, grid_durs)]
    set_figs: list[int] = [f for f in figs if f is not None]
    pl_low: int = min(set_figs + [0]) - 2
    pl_high: int = max(set_figs + [0]) + 2

    neighbours = _pair_neighbours(
        pair_placed=pair_placed, onsets_abs=onsets_abs, bass_base0=bass_base0, pm=pm)
    # Chord tones everywhere carry the harmony on the RUNNING spans (no figure target there); on the
    # motivic spans the root-anchored figure targets already imply it, so the chord pull is slack.
    chord_per_onset: list[frozenset[int]] = [triad(prog[int(o / bar_length)]) for o in onsets_abs]
    open_pl: int = figs[0] if figs[0] is not None else 0
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=rhythm_grid[0][0], degree=((bass_base0 + open_pl) % 7) + 1,
                    pitch_level=open_pl),
        EpisodeKnot(onset=rhythm_grid[-1][0], degree=(bass_base0 % 7) + 1, pitch_level=0)]

    result = solver.solve_voice(
        config=load_solver_config(), rhythm_grid=rhythm_grid, knots=knots, existing_voice=None,
        frozen_neighbours=neighbours, pl_low=pl_low, pl_high=pl_high,
        opening_degree=(bass_base0 % _DEGREES_PER_OCTAVE) + 1, metre=metre, mode=mode,  # lawcheck: L029 the solved bass line's opening degree, derived from its register anchor (bass_base0) -- not the subject-geometry knob the law governs

        chord_tones_per_beat=chord_per_onset, figure_targets=figs, oriented_intervals=True)
    assert result is not None, (
        f"no alternating bass solves under the canonic pair over bars {enter_bar}-{total_bars}; "
        f"widen the bass register or the progression -- no fallback (fix at source, A005/D008)")
    assert len(result.pitch_levels) == len(rhythm_grid), "solver returned a mis-sized bass"

    out: list[Placed] = []
    for (onset_rel, dur), pl in zip(rhythm_grid, result.pitch_levels):
        pos: int = bass_base0 + pl
        out.append(Placed(
            pitch=pm(pos), onset=onset_rel + span_start, duration=dur, voice=bass_voice,
            degree=(pos % _DEGREES_PER_OCTAVE) + 1, role="free", prov="free.bass"))
    return out
