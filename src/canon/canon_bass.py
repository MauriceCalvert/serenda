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

from collections.abc import Callable
from fractions import Fraction

from checker.piece_checker_applicator import verticals_for_pair
from checker.piece_checker_beat_octaves import find_pair_beat_octaves, find_pair_metric_parallels
from checker.piece_checker_chromatic import _check_cross_relations
from checker.piece_checker_harmony import check_chord_stated
from checker.piece_checker_parallel_seconds import parallel_seconds
from checker.piece_checker_parallels import find_pair_parallels
from common.constants import CANON_SIMILAR_RUN_LIMIT
from common.domain import HarmonicGrid, Note
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER, CounterpointSolver
from register.skeleton import key_pos_midi
from weave.weave_gate import Band
from weave.weave_line import WeaveLine
from theory.grid_harmony import spell_line
from weave.weave_note import Placed, to_notes

from canon.canon_bass_dissonance import UNRESOLVED, bass_overlaps
from canon.canon_bass_plan import mixed_grid, sustained_chord_costs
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


def _bass_pair_clean(*, line: list[Note], bass: list[Note], voice: int,
                     grid: HarmonicGrid, metre: tuple[int, int]) -> bool:
    if find_pair_parallels(a_notes=line, b_notes=bass):
        return False
    if find_pair_beat_octaves(a_notes=line, b_notes=bass, metre=metre):
        return False
    if find_pair_metric_parallels(a_notes=line, b_notes=bass, metre=metre):
        return False
    if parallel_seconds(line + bass):
        return False
    if _check_cross_relations({line[0].voice: line, voice: bass}, grid, metre):
        return False
    verticals = verticals_for_pair(va=line[0].voice, vb=voice, a_notes=line, b_notes=bass)
    run = 0
    for previous, now in zip(verticals, verticals[1:]):
        if now.nb.pitch > previous.na.pitch or now.na.pitch < previous.nb.pitch:
            return False
        up = now.na.pitch - previous.na.pitch
        down = now.nb.pitch - previous.nb.pitch
        run = run + 1 if up * down > 0 else 0
        if run > CANON_SIMILAR_RUN_LIMIT:
            return False
    if any(item.nb.pitch > item.na.pitch for item in verticals):
        return False
    return True


def _bass_counterpoint_gate(
    *, pair: list[Placed], grid: HarmonicGrid, key: str, onsets: list[Fraction],
    durations: list[Fraction], base: int, voice: int, metre: tuple[int, int],
) -> Callable[[list[int]], bool]:
    """Check prepared bass dissonance, realised parallels, register and similar motion."""
    pm = key_pos_midi(key)
    fixed = to_notes(pair, key)
    lines = [[note for note in fixed if note.voice == index]
             for index in sorted({note.voice for note in fixed})]

    slots = tuple(slot for slot in grid.slots
                  if slot.end > onsets[0] and slot.start < onsets[-1] + durations[-1])

    def clean(levels: list[int]) -> bool:
        times = onsets[:len(levels)]
        pitches = spell_line(midis=[pm(base + level) for level in levels], onsets=times, grid=grid)
        bass = [
            Note(pitch=pitch, onset=onset, duration=duration, voice=voice, local_key=key, degree=(base + level) % _DEGREES_PER_OCTAVE + 1)
            for pitch, onset, duration, level in zip(pitches, times, durations[:len(levels)], levels, strict=True)
        ]
        release = times[-1] + durations[len(bass) - 1]
        # Spelling can revise the two preceding notes through the melodic-minor lookahead.
        start = times[0] if len(bass) == len(onsets) else times[max(0, len(bass) - 3)]
        settled = HarmonicGrid(slots=tuple(slot for slot in slots if start < slot.end <= release))
        if check_chord_stated(notes=fixed + bass, grid=settled, metre=metre):
            return False
        closed = len(bass) == len(onsets)
        end = len(bass) if closed else len(bass) - 1
        overlaps = bass_overlaps(grid=grid, bass=bass, upper=fixed,
                                indices=range(max(0, len(bass) - 3), end))
        if any(kind == UNRESOLVED for _, _, _, kind in overlaps):
            return False
        return all(_bass_pair_clean(line=line, bass=bass, voice=voice, grid=grid, metre=metre)
                   for line in lines)

    return clean


def solve_free_voice(
    *, pair_placed: list[Placed], subject: WeaveLine, grid: HarmonicGrid, key: str,
    metre: tuple[int, int], bar_length: Fraction, body_end: Fraction, seed: int, bass_band: Band,
    bass_voice: int, enter_bar: int, solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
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
        bar_length=bar_length, bass_base0=bass_base0, pm=pm, seed=seed, band=bass_band)
    compass = unraised_compass(compass=bass_band, grid=grid, onsets=tuple(onsets_abs))
    return solve_free_line(
        fixed=pair_placed, grid=grid, metre=metre, solver=solver,
        history_gate=_bass_counterpoint_gate(pair=pair_placed, grid=grid, key=key, onsets=onsets_abs,
                                         durations=grid_durs, base=bass_base0, voice=bass_voice, metre=metre),
        free=FreeGrid(onsets=tuple(onsets_abs), durations=tuple(grid_durs), figures=tuple(figs),
                      avoid=sustained_chord_costs(grid=grid, key=key, onsets=onsets_abs, durations=grid_durs)),
        line=FreeLine(voice=bass_voice, prov="free.bass", key=key, base0=bass_base0,
                      open_pl=figs[0] if figs[0] is not None else 0, close_pl=0, soft_close=True, common_tones=True, no_loops=True, compass=compass))
