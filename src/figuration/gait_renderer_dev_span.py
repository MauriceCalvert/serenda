"""The periodic DEVELOPMENT span renderer (I1 Fortspinnung treatment): the gait
melody spun DOWN as a descending sequence over a solver-voiced counterpoint.

Extracted from ``gait_renderer`` (M008 size split). The orchestration is broken
into the harmonic-frame pass, the descent-anchor pass, the melody-walk pass and
the solved-bass pass; each takes its inputs and returns explicit results, so the
render stays byte-for-byte what the single function produced. ``gait_renderer``
re-exports ``render_gait_development``.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
)
from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    Note,
    Scoring,
)
from counterpoint_solver import CounterpointSolver, DEFAULT_COUNTERPOINT_SOLVER
from episode.solver_types import (
    EpisodeKnot,
    FrozenNeighbour,
    SolverConfig,
    load_solver_config,
)
from common import voice_layout
from figuration._emit import spell_and_emit
from figuration._skeleton import PosMidi, key_pos_midi, voice_base_pos
from figuration.gait_renderer_bass import _seam_bass_position
from figuration.gait_renderer_dev_frame import _dev_anchors, _dev_harmonic_frame
from figuration.gait_renderer_melody_walk import _walk_melody_pitches
from figuration.gait_renderer_rhythm import _phrase_rhythm
from theory.grid_harmony import chord_degrees_in_frame, slot_at
from theory.harmony import parse_key
from theory.metre import is_strong_beat_onset
from tracer import NULL_TRACER, Tracer

logger: logging.Logger = logging.getLogger(__name__)

# The accompanying voice's diatonic reach around its opening (pitch levels) for
# the solved counterpoint. Kept tight so the bass TRACKS below the melody within
# the spacing ceiling rather than roaming into the deep bass (the gait bass keeps
# close below the tune; the solver must too). Spans the seam knots' range
# (degree_distance is in [-3, 3]).
_DEV_BASS_PL_LOW: int = -4
_DEV_BASS_PL_HIGH: int = 3


def _dev_melody_walk(
    *, bars: list[int], n: int, bar_length: Fraction, metre: tuple[int, int],
    phrase: list[list[Fraction]], mel_base: list[int],
    anchor_midi: list[int], anchor_pos: list[int], span_pm: PosMidi,
    span_start: Fraction, mel_inst, mel_voice: int,
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]],
) -> tuple[list[int], list[Fraction], list[Fraction], list[Fraction]]:
    """The gait walk toward each (descending) anchor, in this bar's rhythm cell,
    collected across the whole span for the solver's partner. Fills the melody
    voice of *raw* and returns (mel_positions, grid onsets rel, grid onsets abs,
    grid durs)."""
    mel_positions: list[int] = []
    grid_onsets_rel: list[Fraction] = []
    grid_onsets_abs: list[Fraction] = []
    grid_durs: list[Fraction] = []
    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
        durs: list[Fraction] = phrase[i]
        onsets: list[Fraction] = []
        t: Fraction = bar_start
        for d in durs:
            onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_strong_beat_onset(onset=o, metre=metre) for o in onsets
        ]
        next_anchor_m: int = anchor_midi[i + 1] if i + 1 < n else anchor_midi[i]
        positions: list[int] = _walk_melody_pitches(
            onsets=onsets, is_strong=is_strong, anchor_pos=anchor_pos[i],
            next_anchor_midi=next_anchor_m, chord_base_pos=mel_base[i],
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
            pos_midi=span_pm,
        )
        for onset, dur, mp in zip(onsets, durs, positions):
            raw[mel_voice].append((onset, dur, span_pm(mp), (mp % 7) + 1))
            mel_positions.append(mp)
            grid_onsets_abs.append(onset)
            grid_onsets_rel.append(onset - span_start)
            grid_durs.append(dur)
    return mel_positions, grid_onsets_rel, grid_onsets_abs, grid_durs


def _dev_solve_bass(
    *, grid_onsets_rel: list[Fraction], grid_onsets_abs: list[Fraction],
    grid_durs: list[Fraction], mel_positions: list[int],
    harmonic_grid: HarmonicGrid, from_key: str, span_start: Fraction,
    span_pm: PosMidi, bass_inst, mode: str, cfg: SolverConfig,
    solver: CounterpointSolver, metre: tuple[int, int],
    start_bar: int, n: int, bass_voice: int,
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]],
) -> None:
    """The soft-cost solver voices the counterpoint under the fixed melody, on the
    SAME (gait) rhythm grid, hitting chord tones and avoiding parallels (D013).
    This is the reused jewel; the invention rhythm is gone because the grid it
    solves on is the gait's, not a transform-diminished one. Pins the open and
    close on chord tones IMPERFECT below the melody (seam-clean into the medial and
    final cadences); the solver freely voices the counterpoint between, so the bass
    is SOLVED, not scripted. Appends the solved bass rows to *raw*."""
    rhythm_grid: list[tuple[Fraction, Fraction]] = list(
        zip(grid_onsets_rel, grid_durs)
    )
    # The melody is the solved bass's FIXED partner. Both pitch-level frames are
    # relative to each voice's own opening (pl=0 at the opening), and reg_off
    # carries the real register gap between the two openings -- the solver folds
    # octaves for the interval CLASS (parallels) but needs reg_off for the true
    # SPACING (a bare ExistingVoiceGrid forces reg_off==0, which hides the ~2
    # octave gap and lets spacing violations through). oriented_intervals measures
    # each class lower->upper by is_above, so a fifth ABOVE the bass reads as a
    # fifth (not a fourth) and the parallel-perfect veto actually fires.
    mel_degrees: tuple[int, ...] = tuple((p % 7) + 1 for p in mel_positions)
    mel_pls_rel: tuple[int, ...] = tuple(p - mel_positions[0] for p in mel_positions)
    chord_per_onset: list[frozenset[int]] = [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=o_abs), frame_key=from_key,
        )
        for o_abs in grid_onsets_abs
    ]
    bass_base0: int = voice_base_pos(
        slot=slot_at(grid=harmonic_grid, onset=span_start), frame_key=from_key,
        target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
        inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
    )
    bass_opening_degree: int = (bass_base0 % 7) + 1
    # The bass tracks within reach of its register anchor (pl=0), a dance's
    # distance below the tune, so it stays below the melody AND within the
    # spacing ceiling rather than roaming into the deep bass.
    reg_off: int = mel_positions[0] - bass_base0
    open_bass: int = _seam_bass_position(
        mel_pos=mel_positions[0], chord_degrees=chord_per_onset[0],
        near=bass_base0,
        pl_low=bass_base0 + _DEV_BASS_PL_LOW, pl_high=bass_base0 + _DEV_BASS_PL_HIGH,
    )
    close_bass: int = _seam_bass_position(
        mel_pos=mel_positions[-1], chord_degrees=chord_per_onset[-1],
        near=bass_base0,
        pl_low=bass_base0 + _DEV_BASS_PL_LOW, pl_high=bass_base0 + _DEV_BASS_PL_HIGH,
    )
    bass_knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=rhythm_grid[0][0], degree=(open_bass % 7) + 1,
            pitch_level=open_bass - bass_base0,
        ),
        EpisodeKnot(
            onset=rhythm_grid[-1][0], degree=(close_bass % 7) + 1,
            pitch_level=close_bass - bass_base0,
        ),
    ]
    bass_result = solver.solve_voice(
        config=cfg,
        rhythm_grid=rhythm_grid,
        knots=bass_knots,
        existing_voice=None,
        frozen_neighbours=(
            FrozenNeighbour(
                degrees=mel_degrees, pitch_levels=mel_pls_rel,
                opening_degree=mel_degrees[0], is_above=True, reg_off=reg_off,
            ),
        ),
        pl_low=_DEV_BASS_PL_LOW, pl_high=_DEV_BASS_PL_HIGH,
        opening_degree=bass_opening_degree,
        metre=metre, mode=mode,
        chord_tones_per_beat=chord_per_onset,
        oriented_intervals=True,
    )
    assert bass_result is not None, (
        f"the soft-cost solver found no bass under the development melody "
        f"(span bars {start_bar}-{start_bar + n - 1}); widen the bass "
        f"register or revisit the melody -- no fallback (fix at source, A005/D008)"
    )
    assert len(bass_result.pitch_levels) == len(rhythm_grid), (
        f"solver returned {len(bass_result.pitch_levels)} bass notes for "
        f"{len(rhythm_grid)} grid positions"
    )
    for (onset_rel, dur), pl in zip(rhythm_grid, bass_result.pitch_levels):
        pos: int = bass_base0 + pl
        raw[bass_voice].append(
            (onset_rel + span_start, dur, span_pm(pos), (pos % 7) + 1),
        )


def render_gait_development(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    config: SolverConfig | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one periodic DEVELOPMENT span (I1 Fortspinnung treatment) in the
    dance's own tongue: the gait melody spun DOWN as a descending sequence -- in
    the GAIT RHYTHM, unchanged -- while the accompanying voice is voiced by the
    soft-cost CounterpointSolver as real two-part counterpoint rather than the
    light strong-beat gait bass.

    This is Fortspinnung realised FOR THE DANCE (genre_pluralism.md S6: the
    relation is realised in each model's own tongue). It reuses only the
    model-neutral jewel -- the soft-cost solver -- over the gait's rhythm; it does
    NOT reuse the invention episode renderer, whose diminution / rhythm-transform
    / free-tail machinery generated invention-idiomatic rhythm (16th runs, dotted
    jig figures) that broke the minuet gait. Determinism (A005): the melody is the
    gait walk (a pure function of grid + variant); the solver is deterministic; no
    RNG on this render path."""
    mel_voice: int = spec.lead_voice
    bass_voice: int = voice_layout.from_scoring(scoring=scoring).bass
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[bass_voice]
    variant: GaitVariant | None = spec.gait_variant
    assert variant is not None, (
        "render_gait_development needs a GaitVariant on the spec; the periodic "
        "model draws it in build_spans (A005)."
    )
    cfg: SolverConfig = config if config is not None else load_solver_config()
    from_key: str = spec.from_key
    _root_pc, mode = parse_key(key=from_key)
    span_pm: PosMidi = key_pos_midi(key=from_key)
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)
    span_start: Fraction = (spec.start_bar - 1) * bar_length
    # Per-bar rhythm from the gait's OWN phrase planner: primary / secondary /
    # cadence cells arranged by the variant's rhythm plan, so the development has
    # bar-to-bar rhythmic VARIETY -- a single repeated cell read as mechanical
    # (operator ear-gate: "identical rhythm ... not convincing"). Same rhythm
    # LANGUAGE as the theme (every cell attacks every strong beat; eighths /
    # quarters, never the invention's 16th diminution), so the span is heard as a
    # VARIATION of the theme, not a foreign texture -- the development spins the
    # theme's own rhythmic material down in sequence, it does not ostinato it.
    phrase: list[list[Fraction]] = _phrase_rhythm(
        bar_length=bar_length, metre=metre, variant=variant, n_bars=n,
    )
    mel_base: list[int] = _dev_harmonic_frame(
        bars=bars, bar_length=bar_length, harmonic_grid=harmonic_grid,
        from_key=from_key, mel_inst=mel_inst,
    )
    descent, anchor_pos, anchor_midi = _dev_anchors(
        n=n, mel_base=mel_base, span_pm=span_pm, variant=variant,
    )
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: [], bass_voice: [],
    }
    mel_positions, grid_onsets_rel, grid_onsets_abs, grid_durs = _dev_melody_walk(
        bars=bars, n=n, bar_length=bar_length, metre=metre, phrase=phrase,
        mel_base=mel_base, anchor_midi=anchor_midi, anchor_pos=anchor_pos,
        span_pm=span_pm, span_start=span_start, mel_inst=mel_inst,
        mel_voice=mel_voice, raw=raw,
    )
    _dev_solve_bass(
        grid_onsets_rel=grid_onsets_rel, grid_onsets_abs=grid_onsets_abs,
        grid_durs=grid_durs, mel_positions=mel_positions,
        harmonic_grid=harmonic_grid, from_key=from_key, span_start=span_start,
        span_pm=span_pm, bass_inst=bass_inst, mode=mode, cfg=cfg, solver=solver,
        metre=metre, start_bar=spec.start_bar, n=n, bass_voice=bass_voice, raw=raw,
    )
    tracer.trace_decision(
        f"L2d Development bars {spec.start_bar}-{spec.start_bar + n - 1} in "
        f"{from_key}: gait melody (v{mel_voice}) spun down over a solver-voiced "
        f"counterpoint (v{bass_voice}) [descent={descent} bars={n}]"
    )
    # Stamp the span's own key so the speller reads the frame off the note (0179).
    return [
        replace(n, local_key=from_key)
        for n in spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    ]
