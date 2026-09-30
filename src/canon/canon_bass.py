# Degree convention: 1-based. Duration convention: whole-note units.

"""The free bass under the strict canonic pair (design section 5.1, R-5): the accompanied canon.

The 2-voice octave pair has NO harmonic freedom -- both voices are one line, a rigid octave echo
one lag apart -- so the harmonic JOURNEY cannot be steered onto it (measured 2026-09-02: a
register-target cost changed nothing; the self-consonance gate decides the walk). The corpus answer,
and the design's own R-5, is a composed FREE BASS carrying the harmony while the strict pair rides on
top -- the Goldberg accompanied-canon model (canonical.db mvt 597, Canone all'Ottava: an octave pair
over a walking bass, below).

The bass is the episode `CounterpointSolver` harmonising the FIXED pair to the alternating grid
(`canon.canon_bass_plan`): gate-checked, never derived (D008), so the strict derivation invariant
(image voices only) is untouched. Mirrored the gait's development-span bass solve (the jewel; no caller
since D3, deleted at the parts core's K11), extended to TWO frozen neighbours (the canonic voices), each
resampled onto the bass's own grid.

It harmonises the ONE `HarmonicGrid` the checker and the close read -- inferred from the pair
itself (`canon.canon_grid_infer`, canon_breathing_solution.md Stage B) -- instead of a private
per-phase surrogate. Two consequences, both the point of the change: the chord tones it is pulled
toward are the harmony the pair is actually sounding, and the grid's DECLARED raises reach the
sounding pitch, because the realised MIDI now passes through `spell_line`. Before that, every bass
note was realised straight through a diatonic position map, so the line had no channel by which an
accidental could ever sound and its chromatic content was a structural zero.
"""

from fractions import Fraction

from common.domain import HarmonicGrid
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER, CounterpointSolver
from episode.solver_types import EpisodeKnot, FrozenNeighbour
from episode.solver_types_config import load_solver_config
from register.skeleton import key_pos_midi
from theory.grid_harmony import (
    chord_context_at_onsets, leading_tone_context_at_onsets, spell_line)
from theory.harmony_scale import parse_key
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from weave.weave_note import Placed

from canon.canon_bass_plan import mixed_grid

_DEGREES_PER_OCTAVE: int = 7
_OCTAVE: int = 12
# The solve RANGE around the figure targets, in diatonic steps either side. The solver's `pl_low` /
# `pl_high` is the voice's register FRAME -- its contour arch is computed over it -- not merely a
# bound: passing the whole instrument compass there was tried and moved the arch's midpoint into the
# pair's register, so the bass climbed into tight spacing under its neighbour
# (canon_breathing_solution.md Stops 3 and 4). The frame stays the statements' own span, widened by a
# step of walking room either side; the instrument compass is the seat's business (`_root_pos`).
_RANGE_MARGIN: int = 2


def _by_voice(pair_placed: list[Placed]) -> dict[int, list[Placed]]:
    """The fixed pair's notes per voice, each in onset order."""
    out: dict[int, list[Placed]] = {}
    for p in pair_placed:
        out.setdefault(p.voice, []).append(p)
    return {v: sorted(ns, key=lambda x: x.onset) for v, ns in out.items()}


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
    """The bass's tonic anchor position -- its register SEED, an octave below the LOWER strict voice
    (not the pair centre). The follower sits ABOVE the leader -- by an octave on the shared keyboard,
    a third or a fifth once #0354 seated the keyboard pair by its own map, and a tenth or a twelfth on
    a distinct-body consort whose two instruments hold their own registers -- so a pair-centre
    reference is skewed upward and seeds the bass only a few semitones under the
    leader -- inside the solver's critical-spacing zone, where the motivic statement then tips it over
    the leader (the free-bass float, #0349). Referencing the lower voice seeds an octave of daylight
    down; the solver's spacing cost (the soft attractor-to-ideal / repellor-from-clash, ideal 7-14,
    solver_config.yaml) then keeps the WANDERING bass clear -- no hard register cage. That cost, and
    the ceiling with it, is charged by the LOWER canonic voice alone -- the bass is adjacent to that
    one and not to the FOLLOWER above it -- so the free band is the ideal 7-14
    under the voice it stands beneath, not the point where two wells cross. This is a SEED, not a
    bound: the bass ranges freely from here, held off the leader by the cost, not clamped."""
    lo, hi = bass_band
    per_voice: dict[int, list[int]] = {}
    for p in pair_placed:
        if p.onset >= span_start:
            per_voice.setdefault(p.voice, []).append(p.pitch)
    # The lower strict voice's median register: min over voices of each voice's own median pitch.
    lower_ref: int = (min(sorted(pitches)[len(pitches) // 2] for pitches in per_voice.values())
                      if per_voice else (lo + hi) // 2)
    target: int = min(hi, max(lo + _DEGREES_PER_OCTAVE, lower_ref - _OCTAVE))
    return min((octave * _DEGREES_PER_OCTAVE for octave in range(0, 12) if lo <= pm(octave * 7) <= hi),
               key=lambda pos: abs(pm(pos) - target))


def _pair_neighbours(
    *, by_voice: dict[int, list[Placed]], onsets_abs: list[Fraction], bass_base0: int, pm,
) -> tuple[FrozenNeighbour, ...]:
    """Each fixed canonic voice resampled onto the bass grid as a FrozenNeighbour (its sounding
    diatonic position at each bass onset; `reg_off` carries the true register gap to the bass)."""
    out: list[FrozenNeighbour] = []
    for voice in sorted(by_voice):
        notes = by_voice[voice]
        positions = [_pos_of(pm=pm, midi=(a := _active(notes, o)).pitch, degree=a.degree)
                     for o in onsets_abs]
        out.append(FrozenNeighbour(
            degrees=tuple((p % _DEGREES_PER_OCTAVE) + 1 for p in positions),
            pitch_levels=tuple(p - positions[0] for p in positions),
            opening_degree=(positions[0] % _DEGREES_PER_OCTAVE) + 1,
            is_above=True, reg_off=positions[0] - bass_base0))
    return tuple(out)


def solve_free_voice(
    *, pair_placed: list[Placed], subject: WeaveLine, grid: HarmonicGrid, key: str,
    metre: tuple[int, int], bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band,
    bass_voice: int, enter_bar: int, solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
) -> list[Placed]:
    """Compose the free bass under the fixed canonic pair, over the piece's own `grid` --
    ALTERNATING motivic subject statements with free running passagework
    (`canon_bass_plan.mixed_grid`). Motivic units state the subject so all three voices share
    material; running units walk freely, carried by the grid's chord tones. All gate-checked by
    `solve_voice` against the pair. Returns the bass `Placed` (voice `bass_voice`); an unsolvable
    bass is a loud refusal (A005/D008, no fallback)."""
    _root_pc, mode = parse_key(key=key)
    pm = key_pos_midi(key)
    total_bars: int = int(body_end / bar_length)
    span_start: Fraction = (enter_bar - 1) * bar_length
    bass_base0: int = _bass_anchor(
        pair_placed=pair_placed, bass_band=bass_band, span_start=span_start, pm=pm)

    by_voice: dict[int, list[Placed]] = _by_voice(pair_placed)
    onsets_abs, grid_durs, figs = mixed_grid(
        subject=subject, grid=grid, key=key, span_start=span_start, body_end=body_end,
        bar_length=bar_length, bass_base0=bass_base0, pm=pm, seed=seed, band=bass_band)
    rhythm_grid: list[tuple[Fraction, Fraction]] = [
        (o - span_start, d) for o, d in zip(onsets_abs, grid_durs)]
    set_figs: list[int] = [f for f in figs if f is not None]
    pl_low: int = min(set_figs + [0]) - _RANGE_MARGIN
    pl_high: int = max(set_figs + [0]) + _RANGE_MARGIN

    neighbours = _pair_neighbours(
        by_voice=by_voice, onsets_abs=onsets_abs, bass_base0=bass_base0, pm=pm)
    # Chord tones everywhere carry the harmony on the RUNNING spans (no figure target there); on the
    # motivic spans the root-anchored figure targets already imply it, so the chord pull is slack.
    # `declared_only`: a chord tone is a degree the slot's chord actually contains, or one the slot
    # DECLARES raised -- never a natural that merely sits a semitone under a chord pc, which would
    # pull the bass onto a leading tone under a chord that has none (brief section 4.9).
    chord_per_onset: list[frozenset[int]] = chord_context_at_onsets(
        harmonic_grid=grid, frame_key=key, onsets=onsets_abs, declared_only=True)
    leading_per_onset: list[int | None] = leading_tone_context_at_onsets(
        harmonic_grid=grid, frame_key=key, onsets=onsets_abs)
    open_pl: int = figs[0] if figs[0] is not None else 0
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=rhythm_grid[0][0], degree=((bass_base0 + open_pl) % 7) + 1,
                    pitch_level=open_pl),
        EpisodeKnot(onset=rhythm_grid[-1][0], degree=(bass_base0 % 7) + 1, pitch_level=0)]

    result = solver.solve_voice(
        config=load_solver_config(), rhythm_grid=rhythm_grid, knots=knots, existing_voice=None,
        frozen_neighbours=neighbours, pl_low=pl_low, pl_high=pl_high,
        opening_degree=(bass_base0 % _DEGREES_PER_OCTAVE) + 1, metre=metre, mode=mode,  # lawcheck: L029 the solved bass line's opening degree, derived from its register anchor (bass_base0) -- not the subject-geometry knob the law governs

        chord_tones_per_beat=chord_per_onset, leading_tone_per_beat=leading_per_onset,
        figure_targets=figs, oriented_intervals=True)
    assert result is not None, (
        f"no alternating bass solves under the canonic pair over bars {enter_bar}-{total_bars}; "
        f"widen the bass register or the progression -- no fallback (fix at source, A005/D008)")
    assert len(result.pitch_levels) == len(rhythm_grid), "solver returned a mis-sized bass"

    # The L025 RAISE component (`spell_line`): the solved line is diatonic positions, so a declared
    # accidental has no way to sound until it is spelled against the grid. This is the channel the
    # free bass never had -- without it the piece's chromatic content is zero however the plan
    # travels. The DEGREE stays the diatonic degree the solver chose; only the pitch is altered.
    positions: list[int] = [bass_base0 + pl for pl in result.pitch_levels]
    onsets: list[Fraction] = [onset_rel + span_start for onset_rel, _dur in rhythm_grid]
    spelled: list[int] = spell_line(
        midis=[pm(pos) for pos in positions], onsets=onsets, grid=grid)
    out: list[Placed] = []
    for i, ((_onset_rel, dur), pos) in enumerate(zip(rhythm_grid, positions)):
        out.append(Placed(
            pitch=spelled[i], onset=onsets[i], duration=dur, voice=bass_voice,
            degree=(pos % _DEGREES_PER_OCTAVE) + 1, role="free", prov="free.bass"))
    return out
