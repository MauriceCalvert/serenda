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

from bisect import bisect_left, bisect_right
from collections.abc import Callable
from fractions import Fraction
from functools import lru_cache

from checker.piece_checker_chromatic import _check_chromatic_warrant
from common.domain import HarmonicGrid, Note
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER, CounterpointSolver
from register.skeleton import key_pos_midi
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from theory.grid_harmony import slot_at, spell_line
from theory.metre import bar_length as bar_length_for
from tracer import NULL_TRACER, Tracer
from weave.weave_note import Placed, to_notes

from canon.canon_bass_chord_coverage import chord_coverage_checker
from canon.canon_bass_dissonance import UNRESOLVED, bass_overlaps
from canon.canon_bass_pair_gate import bass_pair_checker
from canon.canon_bass_plan import mixed_grid, sustained_chord_costs
from canon.canon_progress import progress
from canon.canon_free_line import FreeGrid, FreeLine, solve_free_line, unraised_compass

_DEGREES_PER_OCTAVE: int = 7
_OCTAVE: int = 12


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


def _bass_progress(*, tracer: Tracer, total: int) -> Callable[[int], None]:
    """Report the furthest attack reached without logging every candidate."""
    interval = 16
    next_attack = interval

    def report(attack: int) -> None:
        nonlocal next_attack
        if attack < next_attack:
            return
        progress(tracer=tracer, line=f"Canon bass: exploring attack {attack}/{total}")
        next_attack = attack + interval

    return report


def _bass_history_start(
    *, onsets: list[Fraction], durations: list[Fraction], fixed: list[Note],
    grid: HarmonicGrid, metre: tuple[int, int],
) -> tuple[int, ...]:
    """Find the first attack each local check can observe, once per column."""
    releases = [onset + duration for onset, duration in zip(onsets, durations, strict=True)]
    shared = {
        voice: sorted(set(onsets) & {note.onset for note in fixed if note.voice == voice})
        for voice in {note.voice for note in fixed}
    }
    bar = bar_length_for(metre=metre)
    starts: list[int] = []
    for index in range(len(onsets)):
        changed = onsets[max(0, index - 2)]
        start = slot_at(grid=grid, onset=changed).start - bar
        for attacks in shared.values():
            prior = bisect_left(attacks, changed)
            if prior:
                start = min(start, attacks[prior - 1])
        starts.append(min(bisect_right(releases, start), max(0, index - 3)))
    starts[-1] = 0
    return tuple(starts)


def _bass_counterpoint_gate(
    *, pair: list[Placed], grid: HarmonicGrid, key: str, onsets: list[Fraction],
    durations: list[Fraction], base: int, voice: int, metre: tuple[int, int],
    report: Callable[[int], None],
) -> Callable[[list[int]], bool]:
    """Check prepared bass dissonance, realised parallels, register and similar motion."""
    pm = key_pos_midi(key)
    fixed = to_notes(pair, key)
    checks = [bass_pair_checker(
        line=[note for note in fixed if note.voice == index], onsets=onsets, durations=durations,
        voice=voice, grid=grid, metre=metre,
    ) for index in sorted({note.voice for note in fixed})]

    chord_complete = chord_coverage_checker(grid=grid, fixed=fixed, onsets=onsets, durations=durations)

    starts = _bass_history_start(onsets=onsets, durations=durations, fixed=fixed, grid=grid, metre=metre)

    @lru_cache(maxsize=4096)
    def clean_suffix(stop: int, levels: tuple[int, ...]) -> bool:
        first = starts[stop - 1]
        times = onsets[first:stop]
        pitches = spell_line(midis=[pm(base + level) for level in levels], onsets=times, grid=grid)
        if not chord_complete(first, stop, pitches):
            return False
        bass = [
            Note(pitch=pitch, onset=onset, duration=duration, voice=voice, local_key=key, degree=(base + level) % _DEGREES_PER_OCTAVE + 1)
            for pitch, onset, duration, level in zip(pitches, times, durations[first:stop], levels, strict=True)
        ]
        closed = stop == len(onsets)
        end = len(bass) if closed else len(bass) - 1
        # Leave the unfinished edge of the line open to a figural chromatic resolution.
        faults = _check_chromatic_warrant({voice: bass}, grid)
        earliest = onsets[min(first + int(first > 0), stop - 1)]
        if any(closed or earliest <= fault.onset < bass[-1].onset for fault in faults):
            return False
        overlaps = bass_overlaps(grid=grid, bass=bass, upper=fixed,
                                indices=range(0 if closed else max(0, len(bass) - 3), end))
        if any(kind == UNRESOLVED for _, _, _, kind in overlaps):
            return False
        return all(check(bass, stop) for check in checks)

    def clean(levels: list[int]) -> bool:
        stop = len(levels)
        report(stop)
        return clean_suffix(stop, tuple(levels[starts[stop - 1]:]))

    return clean


def solve_free_voice(
    *, pair_placed: list[Placed], subject: WeaveLine, grid: HarmonicGrid, key: str,
    metre: tuple[int, int], bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band,
    bass_voice: int, enter_bar: int, solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER, complementary: bool = False,
    rhythm_rank: int = 0, refusal: list[str] | None = None,
) -> list[Placed]:
    """Compose the free bass under the fixed canonic pair, over the piece's own `grid` --
    ALTERNATING motivic subject statements with free running passagework
    (`canon_bass_plan.mixed_grid`, the canon's rhythm grid, handed to the shared solve
    `canon_free_line.solve_free_line`). Motivic units state the subject so all three voices share
    material; running units walk freely, carried by the grid's chord tones (everywhere: on the
    motivic spans the root-anchored figure targets already imply them, so the pull is slack). The
    bass opens on its first statement's target and favours tonic before the separate cadence. Returns the bass
    `Placed` (voice `bass_voice`); an unsolvable bass is a loud refusal (A005/D008, no fallback)."""
    pm = key_pos_midi(key)
    span_start: Fraction = (enter_bar - 1) * bar_length
    bass_base0: int = _bass_anchor(
        pair_placed=pair_placed, bass_band=bass_band, span_start=span_start, pm=pm)
    onsets_abs, grid_durs, figs = mixed_grid(
        subject=subject, grid=grid, key=key, span_start=span_start, body_end=body_end,
        bar_length=bar_length, bass_base0=bass_base0, pm=pm, seed=seed, band=bass_band,
        upper_attacks=frozenset(note.onset for note in pair_placed) if complementary else frozenset(),
        rhythm_rank=rhythm_rank)
    compass = unraised_compass(compass=bass_band, grid=grid, onsets=tuple(onsets_abs))
    progress(tracer=tracer, line=f"Canon bass: seating {len(onsets_abs)} attacks from bar {enter_bar}")
    placed = solve_free_line(
        fixed=pair_placed, grid=grid, metre=metre, solver=solver, refusal=refusal,
        history_gate=_bass_counterpoint_gate(pair=pair_placed, grid=grid, key=key, onsets=onsets_abs,
                                         durations=grid_durs, base=bass_base0, voice=bass_voice, metre=metre,
                                         report=_bass_progress(tracer=tracer, total=len(onsets_abs))),
        free=FreeGrid(onsets=tuple(onsets_abs), durations=tuple(grid_durs), figures=tuple(figs),
                      avoid=sustained_chord_costs(grid=grid, key=key, onsets=onsets_abs, durations=grid_durs)),
        line=FreeLine(voice=bass_voice, prov="free.bass", key=key, base0=bass_base0,
                      open_pl=figs[0] if figs[0] is not None else 0, close_pl=0, soft_close=True, soft_open=True, common_tones=True, no_loops=True, compass=compass))
    if not placed:
        assert refusal is not None
        progress(tracer=tracer, line=f"Canon bass rhythm {rhythm_rank + 1} refused: {refusal[-1]}")
        return []
    progress(tracer=tracer, line=f"Canon bass: seated and verified {len(placed)} notes")
    return placed
