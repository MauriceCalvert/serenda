"""Render an EpisodeSpec to Notes via solver-based voice generation.

For each repetition: transpose skeleton, apply rhythm transform, call
episode_solver for leader then follower.  See
docs/Tier4_Specs/episode_renderer_v2.md.

This module is the FACADE for the episode renderer. The realisation logic
lives in cohesive `render_*` sibling modules (grids, knots, seams, middle,
the rep / free-tail phases, the window escalation); this file keeps only the
public entry point `render_episode` and the emit path `_degrees_to_notes`,
and re-exports the public surface plus the `_`-prefixed names the white-box
tests reach by name. The split is a pure symbol move proven byte-identical by
tests/byte_identity_guard_test.py -- siblings import from the render_* modules,
never from one another, so the import graph stays a DAG.
"""
from __future__ import annotations

from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain import (
    EpisodeSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    Scoring,
)
from episode.episode_solver import load_solver_config

if TYPE_CHECKING:
    from planner.function_schedule import ScheduledFunctions
from episode.episode_planner import _statement_span
from episode.rhythm_transform import (
    TransformSpec,
    load_transforms,
)
from episode.render_grids import _pl_to_midi
# Re-exported on the facade so `from episode.episode_renderer import X`
# resolves for every importer and white-box test, exactly as before the split.
from episode.render_grids import (  # noqa: F401
    _extend_grid,
    _tiled_tail_grid,
)
from episode.render_knots import (  # noqa: F401
    _decouple_locked_knots,
    _slot_root_third_degrees,
    _uncrossed_opening_knots,
)
from episode.render_seams import (  # noqa: F401
    _end_seam_follower_knots,
    _seam_safe_final_pl,
)
from episode.render_middle import (
    interior_outer_from_line,
    layer_interior_voice,
)
from episode.render_repetition import _render_repetition
from episode.render_free_tail import _render_free_tail
from episode.render_types import (
    RepetitionResult,
    StartSeam,  # noqa: F401
    _EpisodeContext,
    _RepetitionOutput,
)
from planner.harmonic_planner import spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    parse_key,
)

# Public surface of this module: the episode renderer entry point and the two
# stamp-interior helpers the cadence/entry renderers layer their middle voice
# with. Every other name is a private implementation detail (`_`-prefixed);
# the white-box tests that reach into them import by explicit name, which
# `__all__` does not gate.
__all__ = [
    "render_episode",
    "interior_outer_from_line",
    "layer_interior_voice",
]


def _degrees_to_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> list[Note]:
    """Convert all repetition results to Note objects with MIDI pitches.

    Pitch realisation: natural-scale MIDI from (pl, anchor) in the
    key's OWN mode (#0013), then the grid's chromatic spelling per
    voice line (spell_line — the OD-1/B2 raise component of L025).
    R016 truncation: notes extending beyond episode_end are
    truncated; notes starting at or after it dropped.

    The stored opening octave IS the line's register frame (#0111 Stage 2.3):
    the per-rep capability-first register authority (`seat_voice`) already seated
    each line inside its voice's compass and recorded the seated octave, so
    realisation reads `base_pos = open_oct*7 + (open_deg-1)` directly -- the old
    emit-time whole-octave seat (`_anchor_pos_in_compass`, #0079/#0110) is gone
    (it could only translate, never reshape a span wider than a narrow consort
    compass). `scoring` is retained for the Phase-2 spelling seam (currently
    unused here)."""
    root_pc, key_mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if key_mode == "major" else MINOR_SCALE_ST

    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}

    # The skeleton's two lines ride the outer pair the planner recorded in
    # opening_octave; the follower is its opposite member (1 - leader for two
    # voices, 0<->2 for a three-voice consort).
    _pair: list[int] = sorted(spec.opening_octave)
    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        follower_v: int = _pair[0] + _pair[-1] - leader_v

        lines: list[tuple[int, tuple[tuple[Fraction, Fraction], ...],
                          tuple[int, ...], int, int]] = [
            (leader_v, rep.upper_grid, rep.upper_pitch_levels,
             rep.upper_opening_degree, rep.upper_opening_octave),
            (follower_v, rep.lower_grid, rep.lower_pitch_levels,
             rep.lower_opening_degree, rep.lower_opening_octave),
        ]
        # The layered interior voice (three_voice_texture.md T1b sub-step 3),
        # present only where the middle solve found a clean line.
        if rep.middle_voice is not None:
            assert (
                rep.middle_grid is not None
                and rep.middle_pitch_levels is not None
                and rep.middle_opening_degree is not None
                and rep.middle_opening_octave is not None
            ), "middle_voice set but its line fields are incomplete"
            lines.append((
                rep.middle_voice, rep.middle_grid, rep.middle_pitch_levels,
                rep.middle_opening_degree, rep.middle_opening_octave,
            ))

        for voice, grid_positions, pls, open_deg, open_oct in lines:
            # The seated anchor (#0111 Stage 2.3): read it; do not re-seat.
            base_pos: int = open_oct * 7 + (open_deg - 1)
            for i, (onset, dur) in enumerate(grid_positions):
                if onset >= episode_end:
                    break
                deg, _oct, midi = _pl_to_midi(
                    pl=pls[i], base_pos=base_pos,
                    root_pc=root_pc, scale=scale,
                )
                actual_dur: Fraction = min(dur, episode_end - onset)
                if actual_dur <= Fraction(0):
                    continue
                raw.setdefault(voice, []).append((onset, actual_dur, deg, midi))

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), spelled in zip(ordered, spelled_lines):
        for (onset, dur, deg, _nat), pitch in zip(items, spelled):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=deg,
            ))

    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def render_episode(
    spec: EpisodeSpec,
    pair: GeneratedSubjectPair,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    function_plan: "ScheduledFunctions | None" = None,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
) -> list[Note]:
    """Render a complete episode to Note objects.

    Returns notes for both voices with absolute onsets, MIDI pitches,
    and voice indices.  Notes are sorted by onset then voice.

    Mode is derived from spec.from_key (#0013): a journey area whose
    mode differs from the home key (vi in major, III in minor) must
    render in ITS OWN scale, not the brief's.

    prev_seam / next_seam (#0008 seam contract, voice-indexed MIDI):
    the adjacent sections' verticals at the common offsets nearest the
    episode's boundaries. The driver renders every stamp first and
    threads them here; the episode then refuses start- and end-side
    pitch choices that would complete a D013 parallel across the seam
    (start: the #0017 first-knot re-derivation; end: the free-tail
    targets, the last leader tail knot over a pedal, and the last
    follower knot). None disables the corresponding veto.

    Asserts: R016 — no note extends beyond the episode's end boundary.
    """
    episode_onset: Fraction = (spec.start_bar - 1) * bar_length
    episode_end: Fraction = episode_onset + spec.bars * bar_length
    key: str = spec.from_key
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )

    transforms: list[TransformSpec] = load_transforms()
    # The figure-selection cadence zone matches the solver's own
    # (cadential_safe gates where the solver opens its cadence pull).
    cadence_onset: float = load_solver_config().cadence_onset

    statement_span: Fraction = _statement_span(skeleton=spec.skeleton, metre=metre)

    exchange_at: int = spec.exchange_at if spec.exchange_at is not None else spec.repetition_count

    # The structural pair: the two outer voices carry the skeleton's two
    # lines; any interior voice is layered separately (three_voice_texture.md
    # T1b). For the two-voice genres these are {0, 1} and every expression
    # below is byte-identical to the old literal `1`/`1 - v` forms.
    voices_present: list[int] = sorted(scoring.assignments)
    top_voice: int = voices_present[0]
    bottom_voice: int = voices_present[-1]
    # Interior voices carry no skeleton line; they are layered against the
    # frozen outer pair (three_voice_texture.md T1b sub-step 3). Empty for the
    # two-voice genres, so every middle path below is inert and the output is
    # byte-identical. A three-voice consort has the single middle voice {1}.
    middle_voices: list[int] = [
        v for v in voices_present if v not in (top_voice, bottom_voice)
    ]

    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []
    # Per-voice figure selections across the whole episode (M5b): the
    # Rule of Three reads this so no figure sequences more than twice.
    figure_history: dict[int, list[str]] = {}

    # The episode-invariant context every repetition and the free tail read
    # (M002): bundled once so the rep/tail bodies take it as a single frozen
    # argument instead of a dozen loose parameters.
    ctx: _EpisodeContext = _EpisodeContext(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, prev_seam=prev_seam, next_seam=next_seam,
        key=key, root_pc=root_pc, mode=mode, scale=scale,
        transforms=transforms, cadence_onset=cadence_onset,
        statement_span=statement_span, exchange_at=exchange_at,
        episode_onset=episode_onset, episode_end=episode_end,
        top_voice=top_voice, bottom_voice=bottom_voice,
        middle_voices=middle_voices, function_plan=function_plan,
    )

    for r in range(spec.repetition_count):
        rep_out: _RepetitionOutput = _render_repetition(
            ctx=ctx, r=r, cumulative_offset=cumulative_offset,
            figure_history=figure_history,
        )
        results.append(rep_out.result)
        leader_voices.append(rep_out.leader_voice)
        cumulative_offset += rep_out.advance

    # 13. Free tail (directed voice-leading toward the target register):
    #     extracted to _render_free_tail; None when there is no tail to render.
    tail_out: RepetitionResult | None = _render_free_tail(
        ctx=ctx, cumulative_offset=cumulative_offset,
        results=results, leader_voices=leader_voices,
        figure_history=figure_history,
    )
    if tail_out is not None:
        results.append(tail_out)
        leader_voices.append(leader_voices[-1])

    # 14-16. Convert to MIDI Notes (grid spelling), apply R016, sort
    notes: list[Note] = _degrees_to_notes(
        results=results, spec=spec, key=key,
        episode_end=episode_end, leader_voices=leader_voices,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )

    # 17. Tie suspensions (v1.1 item 1): the solver's HC1 license only
    # admits an equal-pitch pair as a suspension preparation into a
    # strong beat; notate the tie by merging the pair, so the sustained
    # note carries into the dissonance and resolves down by step (the
    # shape R015 and the piece checker recognise). Shared tie (#0037,
    # A007): the same merge the statement realiser and the entry/exordium
    # renderers use, so every realised surface agrees.
    from subject_generator.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=metre)

    # R016 assertion
    for n in notes:
        assert n.onset < episode_end, (
            f"Note onset {n.onset} >= episode_end {episode_end}"
        )
        assert n.onset + n.duration <= episode_end, (
            f"Note extends to {n.onset + n.duration} > episode_end {episode_end}"
        )

    return notes
