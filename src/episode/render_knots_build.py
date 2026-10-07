"""Knot construction and register placement for the episode renderer.

Split out of `episode.render_knots` for M008. Builds solver knots from a
sliced/transposed skeleton (`_build_knots`), shifts a whole line into range by a
diatonic seventh (`_octave_shift_if_needed`, never across the pair's planned seed,
`PlannedSeed`), and octave-relocates a follower so
its realised line sits on the correct side of the leader across the whole rep
span (#0060/#0144, `_uncrossed_span_knots`). `render_knots` re-imports every name
here, so external importers of `episode.render_knots.<name>` resolve unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from episode.episode_solver import EpisodeKnot
from episode.rhythm_transform import TransformedGrid
from episode.voice_leading import is_crossed
from theory.harmony import diatonic_pos_to_midi


def _build_knots(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    grid: TransformedGrid,
    final_degree: int | None = None,
    final_pl: int | None = None,
) -> list[EpisodeKnot]:
    """Build solver knots from skeleton degrees at knot positions.

    Iterates through grid.knot_mask.  For each True position, uses the
    next skeleton degree/pl.  Ensures first and last grid positions are
    always knots (the solver anchors its DP at both endpoints).

    The last grid position takes a directional final (final_degree/final_pl)
    when supplied, else the next unused skeleton note. When the grid extends
    PAST the skeleton and no final is supplied there is no legal pitch, so
    this ASSERTS: repeating the last skeleton pitch to pad the extension is a
    fallback, and fallback is a sin (L030). The caller must supply a
    non-repeating directional tail (`chord_resolving_tail`) for an extended
    grid.
    """
    knots: list[EpisodeKnot] = []
    skel_idx: int = 0

    for pos_idx, ((onset, _dur), is_knot) in enumerate(
        zip(grid.positions, grid.knot_mask)
    ):
        if is_knot and skel_idx < len(degrees):
            knots.append(EpisodeKnot(
                onset=onset,
                degree=degrees[skel_idx],
                pitch_level=pitch_levels[skel_idx],
            ))
            skel_idx += 1

    # Ensure first position is a knot
    first_onset: Fraction = grid.positions[0][0]
    if not knots or knots[0].onset != first_onset:
        knots.insert(0, EpisodeKnot(
            onset=first_onset,
            degree=degrees[0],
            pitch_level=pitch_levels[0],
        ))

    # Ensure the last position is a knot -- with a directional final, or the next unused skeleton
    # note, but NEVER a fabricated repeat of the last skeleton pitch. An extended grid with no
    # final has no legal default here (fallback is a sin, L030); the caller supplies a
    # chord-resolving tail.
    last_onset: Fraction = grid.positions[-1][0]
    if knots[-1].onset != last_onset:
        if final_degree is None or final_pl is None:
            assert skel_idx < len(degrees), (
                f"_build_knots: the grid extends past the skeleton ({len(degrees)} notes) and "
                f"needs a last knot at {last_onset}, but no directional final was supplied. "
                f"Repeating the last skeleton pitch is an illegal fallback; the caller must pass "
                f"a non-repeating tail (chord_resolving_tail)."
            )
        end_deg: int = final_degree if final_degree is not None else degrees[skel_idx]
        end_pl: int = final_pl if final_pl is not None else pitch_levels[skel_idx]
        knots.append(EpisodeKnot(
            onset=last_onset,
            degree=end_deg,
            pitch_level=end_pl,
        ))

    # Deduplicate by onset (keep first occurrence)
    seen: set[Fraction] = set()
    unique: list[EpisodeKnot] = []
    for k in knots:
        if k.onset not in seen:
            seen.add(k.onset)
            unique.append(k)
    knots = unique

    # Sort by onset
    knots.sort(key=lambda k: k.onset)

    assert len(knots) >= 2, (
        f"Need >= 2 knots, got {len(knots)} from {len(degrees)} degrees "
        f"and grid with {len(grid.positions)} positions"
    )
    return knots


@dataclass(frozen=True)
class PlannedSeed:
    """The pair's planned SEED vertical, in one diatonic frame: where the placed line's pitch level
    0 sits (`base_pos`), where its partner's first note is planned (`partner_pos`, the partner's
    seated anchor plus its first skeleton level) and whether the partner sits ABOVE the line
    (`Formation.partner_side`, read through `ctx.is_above`)."""
    base_pos: int
    partner_pos: int
    partner_above: bool

    def crossed_at(self, pl: int) -> bool:
        """True when a line opening at *pl* sounds on the wrong side of the partner's planned
        opening (`is_crossed`: a unison is not a crossing)."""
        return is_crossed(
            pos=self.base_pos + pl, other_pos=self.partner_pos, pos_is_above=not self.partner_above)


def _octave_shift_if_needed(
    pitch_levels: tuple[int, ...],
    knots: list[EpisodeKnot],
    pl_low: int,
    pl_high: int,
    seed: PlannedSeed | None,
) -> tuple[tuple[int, ...], list[EpisodeKnot]]:
    """Shift all pitch levels by +/-7 if any exceed the range.

    Tries shift=0 first.  If out of range, tries -7 then +7.
    Uses the shift with fewest out-of-range notes.

    The shift fits ONE line to its band, and it must not invert the pair's planned SEED vertical
    doing so: the seed is the one vertical both lines pin hard (each line's first knot), so no
    solve can route around a crossing there (`solver_pair` prices a crossed seed on every path). Given
    the *seed*, a placement whose first knot crosses the partner's planned opening ranks after
    every one that does not, and the count decides among the rest. Blind to it, the count once
    lifted a bass leader's inverted head-motif (a tenth, in a band of a seventh) an octave, its
    opening A4 over the soprano's planned F4, rather than leave three notes below the band -- and
    the soprano, too high to be lifted an octave over it, crossed (duetto Dm/1030 bar 8, refused at
    the emit gate). The unshifted placement is the plan's own (both openings on their seated
    anchors, in ordered bands), so the rule withholds a shift rather than imposing one. *seed* is
    None where nothing needs it: a distinct-body pair, which may cross (L004 is body-scoped), and
    the follower, which is seated against the REALISED leader afterwards (`_uncrossed_span_knots`).
    """
    def out_of_range(shift: int) -> tuple[bool, int]:
        crossed: bool = seed is not None and seed.crossed_at(pl=knots[0].pitch_level + shift)
        return crossed, sum(
            1 for pl in pitch_levels
            if not (pl_low <= pl + shift <= pl_high)
        )

    best_shift: int = 0
    best_oor: tuple[bool, int] = out_of_range(shift=0)

    for candidate in (-7, 7):
        oor: tuple[bool, int] = out_of_range(shift=candidate)
        if oor < best_oor:
            best_oor = oor
            best_shift = candidate

    if best_shift == 0:
        return pitch_levels, knots

    new_pls: tuple[int, ...] = tuple(pl + best_shift for pl in pitch_levels)
    new_knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=k.onset,
            degree=k.degree,
            pitch_level=k.pitch_level + best_shift,
        )
        for k in knots
    ]
    return new_pls, new_knots


def _uncrossed_span_knots(
    f_knots: list[EpisodeKnot],
    leader_positions: list[int],
    follower_base_pos: int,
    follower_is_above: bool,
    root_pc: int,
    scale: tuple[int, ...],
    ceiling_midi: int,
    floor_midi: int,
) -> tuple[list[EpisodeKnot], int]:
    """Shift ALL of the follower's knots by whole octaves so its realised line
    stays on the correct side of the leader across the WHOLE rep span -- the
    upper-ROLE voice never below the lower-ROLE voice at ANY knot (R014/L004).
    `leader_positions[i]` is the leader's REALISED diatonic position at knot i's
    onset (the note sounding there); it aligns one-to-one with `f_knots`.

    This extends the former opening-only seed uncross (#0060) to every knot
    (#0144). The seed downbeat can be clean while a LATER knot crosses -- a
    descending upper figure meeting a climbing lower one mid-bar -- and that
    crossing persists (neither the soft interior knots #0054 nor the soft
    crossing cost #0059 clear it), striking the ear as a tight crossed second
    (a contrapuntally-legal accented passing tone the checkers spare). Testing
    every knot, not just the opening, prevents it at source: deterministic
    (A005) and upstream of the solve, not a downstream fix (D008).

    A whole-octave shift preserves the follower's pitch classes and internal
    shape -- it only relocates its register, the #0015 register-continuity
    move. The shift is NOT clamped to the follower's nominal pl range: the
    joint solve widens its pl bounds to include every knot pl
    (`episode_solver._build`/`_voice_legal`), so the realised `base_pos + pl`
    is honoured and the stored `opening_octave` stays correct (the solved pls
    carry the shift).

    Ceiling-aware (#0066): a candidate shift is accepted only when EVERY
    shifted knot's realised pitch stays inside the follower's tessitura band
    `[floor_midi, ceiling_midi]` (`Instrument.planning_low/high`). The
    tessitura ceiling exists precisely to leave headroom for the figuration
    the joint solve lays over these knots (#0018); a knot pushed to the hard
    sounding ceiling would let that figure squeak off the top of the
    instrument (the A6 over an F1-F6 harpsichord). When no octave shift
    uncrosses the whole span AND stays in band, the knots are returned as-is
    (shift 0): this is a PRE-SEAT that keeps the downstream pair solve feasible,
    not a crossing safeguard on its own. The residual is NOT tolerated as a soft
    cost here (the #0059 accept-soft branch is gone, L030) -- the pair solve
    prices a crossed realisation above every other term (L004 as amended,
    2026-10-07), and the cascade reports any that survives. Bounded to three
    octaves so a pathological inversion stops
    rather than looping. Returns the (possibly shifted) knots and the applied
    shift (0 when already uncrossed, or when every uncrossing shift breaches
    the band)."""
    assert f_knots, "follower must have at least the opening knot"
    assert len(leader_positions) == len(f_knots), (
        "leader_positions must align one-to-one with the follower knots "
        "(the leader's realised pitch at each knot onset)"
    )

    def crossed(shift: int) -> bool:
        return any(
            is_crossed(
                pos=follower_base_pos + knot.pitch_level + shift,
                other_pos=lead_pos, pos_is_above=follower_is_above,
            )
            for knot, lead_pos in zip(f_knots, leader_positions)
        )

    if not crossed(0):
        return f_knots, 0

    def in_band(shift: int) -> bool:
        for knot in f_knots:
            midi: int = diatonic_pos_to_midi(
                pos=follower_base_pos + knot.pitch_level + shift,
                root_pc=root_pc, scale=scale,
            )
            if not (floor_midi <= midi <= ceiling_midi):
                return False
        return True

    direction: int = 7 if follower_is_above else -7
    shift: int = 0
    for octaves in range(1, 4):
        cand: int = octaves * direction
        if not crossed(cand) and in_band(cand):
            shift = cand
            break
    if shift == 0:
        return f_knots, 0

    shifted: list[EpisodeKnot] = [
        EpisodeKnot(onset=k.onset, degree=k.degree,
                    pitch_level=k.pitch_level + shift)
        for k in f_knots
    ]
    return shifted, shift
