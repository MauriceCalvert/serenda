"""Per-grid harmonic context and figure-target selection for the episode renderer.

Split out of `episode.render_knots` for M008. Reads the chord-tone,
leading-tone and figure-target context each grid position sounds against, and
derives a slot chord's root/third degrees for the #0017 re-derivation
(`_slot_root_third_degrees`, shared with `render_knots_decouple`). `render_knots`
re-imports every name here, so external importers of
`episode.render_knots.<name>` resolve unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import (
    HarmonicGrid,
    HarmonicSlot,
)
from episode.episode_solver import EpisodeKnot
from episode.figure_select import (
    DENSITY_BY_TRANSFORM_TYPE,
    figure_targets_for_voice,
)
from episode.rhythm_transform import TransformedGrid
from theory.grid_harmony import (
    chord_context_at_onsets,
    chord_degrees_in_frame,
    leading_tone_context_at_onsets,
    natural_scale_pcs,
    slot_at,
)
from tracer import NULL_TRACER, Tracer
from theory.harmony import wrap_degree


def chord_resolving_tail(
    *,
    harmonic_grid: HarmonicGrid,
    onset: Fraction,
    frame_key: str,
    last_degree: int,
    last_pl: int,
) -> tuple[int, int]:
    """A directional tail knot (degree, pitch-level) for a grid extended past its skeleton.

    The extended line RESOLVES onto an ACTUAL chord tone of the slot sounding at *onset* -- the
    corpus fortspinnung endpoint -- rather than padding the extension by repeating the last skeleton
    pitch (the former `_build_knots` fallback: padding, not a resolution, and fallback is a sin,
    L030). The chord-tone degrees are those whose sounding pitch is in `slot.chord_pcs`: a natural
    chord member, or a WARRANTED raised one (a chromatic third, `slot.raised_natural_pcs`, raised at
    emission by spell_line). This is deliberately NOT `chord_degrees_in_frame`, which also carries a
    leading-tone degree for the solver's soft bias (raised only when warranted) -- on a plain tonic
    that set includes degree 7 (its raise B#=C is a chord pc), and an unraised degree 7 sounds B, a
    non-chord tone. Returns the chord tone NEAREST *last_pl* whose degree differs from *last_degree*
    (never a repeat); its own degree only if it is the sole chord tone (degenerate). That degenerate
    tail pins a repeat of the last skeleton knot on two adjacent hard knots, which the strict leader
    realises as a pinned re-strike (#0377, `episode.solver_pinning`) rather than refusing."""
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    chord_tones: frozenset[int] = frozenset(
        d for d in range(1, 8)
        if pcs[d - 1] in slot.chord_pcs
        or (pcs[d - 1] in slot.raised_natural_pcs
            and (pcs[d - 1] + 1) % 12 in slot.chord_pcs)  # lawcheck: L028 +1 raises a natural pc a semitone; %12 wraps the pc octave
    )
    assert chord_tones, f"slot at {slot.start} yields no chord tone in frame {frame_key!r}"
    targets: frozenset[int] = (
        frozenset(d for d in chord_tones if d != last_degree) or chord_tones
    )
    for delta in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 0):
        if wrap_degree(d=last_degree + delta) in targets:  # lawcheck: L028 delta is a diatonic step (+1 step == +1 degree)
            return wrap_degree(d=last_degree + delta), last_pl + delta  # lawcheck: L028 delta advances degree and pitch level alike
    assert False, "unreachable: a chord tone recurs within an octave"


def _slot_root_third_degrees(
    slot: HarmonicSlot,
    frame_key: str,
) -> frozenset[int]:
    """The slot chord's root and third as 1-based degrees of
    *frame_key*'s natural scale -- the #0017 re-derivation targets (the
    fifth is excluded so re-derived knots carry the chord's identity,
    not its hollow frame). Raised chord pcs map to their natural
    degree, as in chord_degrees_in_frame. Falls back to the full chord
    set when the root or third does not survive the frame mapping."""
    chord_degs: frozenset[int] = chord_degrees_in_frame(
        slot=slot, frame_key=frame_key,
    )
    assert chord_degs, (
        f"slot at {slot.start} maps to no degrees in frame {frame_key!r}"
    )
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    root_deg: int | None = None
    for d in range(1, 8):
        if pcs[d - 1] == slot.root_pc:
            root_deg = d
            break
    if root_deg is None:
        for d in range(1, 8):
            if (pcs[d - 1] + 1) % 12 == slot.root_pc:
                root_deg = d
                break
    if root_deg is None:
        return chord_degs
    out: frozenset[int] = frozenset(
        d for d in (root_deg, wrap_degree(d=root_deg + 2)) if d in chord_degs
    )
    return out if out else chord_degs


def _figure_targets(
    knots: list[EpisodeKnot],
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    key: str,
    mode: str,
    transform_type: str,
    phrase_start: float,
    phrase_end: float,
    cadence_onset: float,
    voice: int,
    rep_onset: Fraction,
    bar_length: Fraction,
    figure_history: dict[int, list[str]],
    bass_voice: int,
    leader_contours: dict[Fraction, tuple[int, ...]] | None = None,
    tracer: Tracer = NULL_TRACER,
) -> tuple[
    list[int | None], dict[Fraction, tuple[int, ...]], list[int | None],
]:
    """Diminution-figure targets for one voice's grid (v1_4 Phase F),
    traced with the selected figure names (D003). The bass voice
    (voice == bass_voice, the lowest in play) draws from the bass table
    first. *figure_history* is
    the per-voice selection accumulator across the episode's
    repetitions: it feeds the Rule of Three (no figure sequences more
    than twice in a row) and is extended here.

    Returns the per-position figure targets, this voice's per-gap contour
    map, AND the per-position anti-planing targets (#0095). The leader's
    caller passes *leader_contours* None and captures the returned map; the
    follower's caller threads that map in so the texture-independence guard
    can substitute a mirror contour where a figure would otherwise plane
    against the leader in a co-aligned gap."""
    targets, names, contours, anti_planing = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=harmonic_grid,
        frame_key=key, mode=mode,
        density_pref=DENSITY_BY_TRANSFORM_TYPE[transform_type],
        phrase_start=phrase_start, phrase_end=phrase_end,
        cadence_onset=cadence_onset, bass=(voice == bass_voice),
        recent=tuple(figure_history.get(voice, [])),
        leader_contours=leader_contours,
    )
    if names:
        tracer.trace_decision(
            f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
            f"v{voice} figures {names} (Phase F)"
        )
        figure_history.setdefault(voice, []).extend(names)
    return targets, contours, anti_planing


def _grid_chord_context(
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[frozenset[int]]:
    """Chord-tone context per grid position from the HarmonicGrid.

    Replaces the v1 per-repetition transposed numerals (v1_2_plan
    Phase H item 1): each position reads the slot sounding at its
    absolute onset, converted into *frame_key* degrees so the solver
    compares like with like. Delegates to the onset-addressable
    `chord_context_at_onsets` (A007; the F4b realisers share that source)."""
    return chord_context_at_onsets(
        harmonic_grid=harmonic_grid, frame_key=frame_key,
        onsets=[onset for onset, _dur in grid.positions],
    )


def _grid_leading_tone_context(
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[int | None]:
    """Leading-tone degree (in *frame_key*) per grid position, for the
    #0046/#0047 leading-tone bonus.

    A functioning-dominant slot (function 'D' with a raised natural pc:
    true V, dominant prep, secondary dominant) warrants a leading tone.
    The raised natural pc is mapped to its diatonic degree in the solve
    frame so the solver can be biased to sound it (spell_lines then
    raises that degree where the grid warrants the chromatic). None
    where no dominant warrants a raise (the bonus stays inert there) or
    where the raised pc is not diatonic in the frame (defensive: a
    cross-frame secondary dominant -- skip rather than misassign).
    Delegates to the onset-addressable `leading_tone_context_at_onsets`
    (A007; the F4b realisers share that source)."""
    return leading_tone_context_at_onsets(
        harmonic_grid=harmonic_grid, frame_key=frame_key,
        onsets=[onset for onset, _dur in grid.positions],
    )
