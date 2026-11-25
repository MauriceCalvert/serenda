# Degree convention: 1-based. Duration convention: whole-note units.

"""ONE free line solved against fixed lines over the piece's harmonic grid: the episode `CounterpointSolver` on a
rhythm grid its CALLER supplies (design section 5.1, R-5; docs/Tier3_Design/trio_continuo.md S3).

Two producers share it, each owning only its grid, its anchor and its knots: the accompanied canon's free bass
(`canon.canon_bass`, the alternating motivic/running grid of `canon_bass_plan.mixed_grid`), and the partite's walking
lines (`accompany.accompany_line`; trio_continuo's walking bass and support were the third, deleted 2026-10-07). The
solve itself -- neighbours
resampled onto the grid, the grid's chord tones and leading tones as its pull, the declared raises spelled onto the
sounding pitch (`spell_line`, the L025 raise component) -- is stated once, here.
"""
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.constants import CHROMATIC_RAISE_SEMITONES
from common.constants_humanisation import EPISODE_SOFT_KNOT_PULL, EPISODE_SOFT_KNOT_WINDOW
from common.domain import HarmonicGrid
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER, CounterpointSolver
from episode.solver_infeasibility import SolveDeath
from episode.solver_types import EpisodeKnot
from episode.solver_types_config import load_solver_config
from register.seat_window import ceiling_for_slot
from register.skeleton import key_pos_midi
from theory.grid_harmony import chord_context_at_onsets, leading_tone_context_at_onsets, slot_at, spell_line
from theory.harmony_scale import parse_key
from weave.weave_note import Placed

from canon.canon_free_neighbours import neighbours

_DEGREES_PER_OCTAVE: int = 7
# The solve RANGE around the figure targets, in diatonic steps either side (canon_breathing_solution.md Stops 3, 4:
# the solver's pl range is the line's contour FRAME, not merely a bound, so it stays the targets' own span widened by
# a step of walking room; the instrument compass is the seat's business).
_RANGE_MARGIN: int = 2


@dataclass(frozen=True)
class FreeGrid:
    """WHEN the free line attacks and what pulls it: absolute onsets and durations; a figure target per onset (a pitch
    level relative to the anchor, None = free); and per onset whether a chord tone is HARD there (None: nowhere)."""
    onsets: tuple[Fraction, ...]
    durations: tuple[Fraction, ...]
    figures: tuple[int | None, ...]
    hard: tuple[bool, ...] | None = None
    # Per onset, the degrees the line pays for sounding there (the solver's `forbidden_degrees`, priced, never
    # filtered): None, nowhere.
    avoid: tuple[frozenset[int], ...] | None = None
    # Per onset, whether it is a beat whose previous beat lies two onsets back (the solver's `beat_octaves`: an octave
    # with a fixed line on both beats is priced): None, nowhere.
    beats: tuple[bool, ...] | None = None


@dataclass(frozen=True)
class FreeLine:
    """Who the free line is and where it is pinned: its voice, its trace label, its frame KEY (the key its positions
    are degrees of), its anchor position *base0* (pitch level 0) and its opening and closing pitch levels."""
    voice: int
    prov: str
    key: str
    base0: int
    open_pl: int
    close_pl: int
    below: frozenset[int] = frozenset()   # the fixed voices under the line (canon_free_neighbours.neighbours)
    local_key: str = ""                   # stamped on each note (Placed.local_key); "" = the caller's key
    # The closing knot SOFT: it may deviate EPISODE_SOFT_KNOT_WINDOW steps, paying EPISODE_SOFT_KNOT_PULL per step
    # (the episodes' own soft knot), where a hard close would force a repeat or a perfect into it. False: pinned.
    soft_close: bool = False
    soft_open: bool = False
    # A repeated pitch is a held COMMON TONE (the solver's `free_repeats`): a chordal support's, never a melodic line's.
    common_tones: bool = False
    # Refuse a candidate closing three identical copies of a >2-pitch cell (the solver's `forbid_figure_loops`, the
    # checker's literal_repeat): a walking line of steady attacks otherwise circles (trio_continuo 2026-10-03).
    no_loops: bool = False
    compass: tuple[int, int] | None = None


def unraised_compass(*, compass: tuple[int, int] | None, grid: HarmonicGrid,
                     onsets: tuple[Fraction, ...]) -> tuple[int, int] | None:
    """Reserve the top key when any slot can raise it in the final spelling."""
    if compass is None:
        return None
    low, high = compass
    return low, min(ceiling_for_slot(slot=slot_at(grid=grid, onset=onset), high=high,
                                     headroom=CHROMATIC_RAISE_SEMITONES) for onset in onsets)


def _solve_range(*, span: list[int], line: FreeLine) -> tuple[int, int]:
    low, high = min(span) - _RANGE_MARGIN, max(span) + _RANGE_MARGIN
    if line.compass is None:
        return low, high
    midi = key_pos_midi(line.key)
    levels = [level for level in range(low, high + 1)
              if line.compass[0] <= midi(line.base0 + level) <= line.compass[1]]
    assert levels, f"{line.prov} has no playable solve range in {line.compass}."
    return levels[0], levels[-1]


def solve_free_line(*, fixed: list[Placed], free: FreeGrid, line: FreeLine, grid: HarmonicGrid,
                    metre: tuple[int, int], solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
                    history_gate: Callable[[list[int]], bool] | None = None,
                    refusal: list[str] | None = None) -> list[Placed]:
    """The free line under/among *fixed* (all of it gate-checked by `solve_voice`); an unsolvable line is a loud
    refusal (A005/D008, no fallback)."""
    pm = key_pos_midi(line.key)
    onsets: list[Fraction] = list(free.onsets)
    rhythm: list[tuple[Fraction, Fraction]] = [(o - onsets[0], d) for o, d in zip(onsets, free.durations)]
    span: list[int] = [f for f in free.figures if f is not None] + [0, line.open_pl, line.close_pl]
    pl_low, pl_high = _solve_range(span=span, line=line)
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=rhythm[0][0], degree=((line.base0 + line.open_pl) % 7) + 1, pitch_level=line.open_pl),
        EpisodeKnot(onset=rhythm[-1][0], degree=((line.base0 + line.close_pl) % 7) + 1, pitch_level=line.close_pl)]
    # `declared_only`: a chord tone is a degree the slot's chord contains or one it DECLARES raised, never a natural
    # that merely sits a semitone under a chord pc (canon_breathing_solution.md brief section 4.9).
    deaths: list[SolveDeath] = []
    result = solver.solve_voice(
        config=load_solver_config(), rhythm_grid=rhythm, knots=knots, existing_voice=None,
        frozen_neighbours=neighbours(fixed=fixed, onsets=onsets, base0=line.base0, pm=pm, below=line.below),
        pl_low=pl_low, pl_high=pl_high,
        comp_pl_low=None if line.compass is None else pl_low,
        comp_pl_high=None if line.compass is None else pl_high,
        opening_degree=(line.base0 % _DEGREES_PER_OCTAVE) + 1, metre=metre, mode=parse_key(key=line.key)[1],  # lawcheck: L029 the solved line's opening degree, derived from its register anchor (base0) -- not the subject-geometry knob the law governs
        chord_tones_per_beat=chord_context_at_onsets(
            harmonic_grid=grid, frame_key=line.key, onsets=onsets, declared_only=True),
        leading_tone_per_beat=leading_tone_context_at_onsets(harmonic_grid=grid, frame_key=line.key, onsets=onsets),
        figure_targets=list(free.figures), oriented_intervals=True, infeasible_out=deaths,
        **({} if free.hard is None else {"hard_chord_tones": list(free.hard)}),
        **({} if not line.soft_open else {"soft_first_window": EPISODE_SOFT_KNOT_WINDOW}),
        **({} if not line.soft_close else {"soft_last_window": EPISODE_SOFT_KNOT_WINDOW,
                                           "soft_last_pull": EPISODE_SOFT_KNOT_PULL}),
        **({} if not line.common_tones else {"free_repeats": True}),
        **({} if not line.no_loops else {"forbid_figure_loops": True}),
        **({} if history_gate is None else {"history_gate": history_gate}),
        **({} if free.avoid is None else {"forbidden_degrees": list(free.avoid)}),
        **({} if free.beats is None else {"beat_octaves": list(free.beats)}))
    message: str = (
        f"no {line.prov} line solves against the fixed lines over {onsets[0]}..{onsets[-1]} in {line.key}; widen "
        f"the register or the progression -- no fallback (fix at source, A005/D008). The search emptied at "
        f"{deaths[0] if deaths else 'no reported column'}")
    if result is None and refusal is not None:
        refusal.append(message)
        return []
    assert result is not None and len(result.pitch_levels) == len(rhythm), message
    positions: list[int] = [line.base0 + pl for pl in result.pitch_levels]
    spelled: list[int] = spell_line(midis=[pm(pos) for pos in positions], onsets=onsets, grid=grid)
    return [Placed(pitch=spelled[i], onset=onsets[i], duration=free.durations[i], voice=line.voice,
                   degree=(pos % _DEGREES_PER_OCTAVE) + 1, role="free", prov=line.prov, local_key=line.local_key)
            for i, pos in enumerate(positions)]
