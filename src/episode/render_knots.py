"""Knot building, register-shifting, contour-lock decoupling and the per-grid
harmonic context for the episode renderer.

These helpers turn a sliced/transposed skeleton into solver knots, keep the
follower from photocopying the leader's contour (#0017), uncross the rep seed
vertical (#0060), and read the chord-tone / leading-tone / figure-target
context each grid position sounds against.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from common.domain import (
    HarmonicGrid,
    HarmonicSlot,
)
from episode.episode_solver import (
    EpisodeKnot,
    classify_beat,
)
from episode.figure_select import (
    DENSITY_BY_TRANSFORM_TYPE,
    figure_targets_for_voice,
)
from episode.render_types import StartSeam
from episode.rhythm_transform import TransformedGrid
from episode.voice_leading import (
    DissonanceClass,
    dissonance_class,
    is_crossed,
)
from theory.grid_harmony import (
    chord_context_at_onsets,
    chord_degrees_in_frame,
    leading_tone_context_at_onsets,
    natural_scale_pcs,
    slot_at,
)
from tracer import NULL_TRACER, Tracer
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
    wrap_degree,
)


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
    always knots.

    If final_degree/final_pl are provided, the last grid position uses
    those instead of repeating the last skeleton degree.  This gives the
    solver a directional target for extended grids.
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

    # Ensure last position is a knot
    last_onset: Fraction = grid.positions[-1][0]
    if knots[-1].onset != last_onset:
        end_deg: int = final_degree if final_degree is not None else (
            degrees[-1] if skel_idx >= len(degrees) else degrees[skel_idx]
        )
        end_pl: int = final_pl if final_pl is not None else (
            pitch_levels[-1] if skel_idx >= len(pitch_levels) else pitch_levels[skel_idx]
        )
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


def _octave_shift_if_needed(
    pitch_levels: tuple[int, ...],
    knots: list[EpisodeKnot],
    pl_low: int,
    pl_high: int,
) -> tuple[tuple[int, ...], list[EpisodeKnot]]:
    """Shift all pitch levels by +/-7 if any exceed the range.

    Tries shift=0 first.  If out of range, tries -7 then +7.
    Uses the shift with fewest out-of-range notes.
    """
    def out_of_range(shift: int) -> int:
        return sum(
            1 for pl in pitch_levels
            if not (pl_low <= pl + shift <= pl_high)
        )

    best_shift: int = 0
    best_oor: int = out_of_range(shift=0)

    for candidate in (-7, 7):
        oor: int = out_of_range(shift=candidate)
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


def _uncrossed_opening_knots(
    f_knots: list[EpisodeKnot],
    leader_open_pos: int,
    follower_base_pos: int,
    follower_is_above: bool,
    root_pc: int,
    scale: tuple[int, ...],
    ceiling_midi: int,
    floor_midi: int,
) -> tuple[list[EpisodeKnot], int]:
    """Shift ALL of the follower's knots by whole octaves so its realised
    OPENING (`follower_base_pos + first-knot pl`) sits on the correct side of
    the leader's realised opening -- the upper-ROLE voice not below the
    lower-ROLE voice (R014/L004). This prevents a crossed SEED vertical at
    source (#0060): the seed is the hard continuity anchor the joint solve
    cannot move, so a crossing there persists (the follower sustains it) and
    neither the soft interior knots (#0054) nor the soft crossing cost
    (#0059) can clear it. Prevention here is deterministic (A005) and upstream
    of the solve, not a downstream fix (D008).

    A whole-octave shift preserves the follower's pitch classes and internal
    shape -- it only relocates its register, the #0015 register-continuity
    move. The shift is NOT clamped to the follower's nominal pl range: the
    joint solve widens its pl bounds to include every knot pl
    (`episode_solver._build`/`_voice_legal`), so the realised `base_pos + pl`
    opening is honoured and the stored `opening_octave` stays correct (the
    solved pls carry the shift).

    Ceiling-aware (#0066): a candidate shift is accepted only when EVERY
    shifted knot's realised pitch stays inside the follower's tessitura band
    `[floor_midi, ceiling_midi]` (`Instrument.planning_low/high`). The
    tessitura ceiling exists precisely to leave headroom for the figuration
    the joint solve lays over these knots (#0018); a knot pushed to the hard
    sounding ceiling would let that figure squeak off the top of the
    instrument (the A6 over an F1-F6 harpsichord this finding reports). When
    no octave shift uncrosses AND stays in band, the seed is left crossed
    (shift 0) so the soft crossing cost (#0059) absorbs it -- a logged
    crossing warning is strictly less bad than an off-instrument hard range
    error. Bounded to three octaves so a pathological inversion degrades
    rather than looping. Returns the (possibly shifted) knots and the applied
    shift (0 when already uncrossed, or when every uncrossing shift breaches
    the band)."""
    assert f_knots, "follower must have at least the opening knot"
    open_pl: int = f_knots[0].pitch_level
    open_pos: int = follower_base_pos + open_pl
    uncrossed: bool = not is_crossed(
        pos=open_pos, other_pos=leader_open_pos, pos_is_above=follower_is_above,
    )
    if uncrossed:
        return f_knots, 0

    def in_band(shift: int) -> bool:
        for k in f_knots:
            midi: int = diatonic_pos_to_midi(
                pos=follower_base_pos + k.pitch_level + shift,
                root_pc=root_pc, scale=scale,
            )
            if not (floor_midi <= midi <= ceiling_midi):
                return False
        return True

    direction: int = 7 if follower_is_above else -7
    shift: int = 0
    for k in range(1, 4):
        cand: int = k * direction
        cand_pos: int = follower_base_pos + open_pl + cand
        cand_ok: bool = not is_crossed(
            pos=cand_pos, other_pos=leader_open_pos,
            pos_is_above=follower_is_above,
        )
        if cand_ok and in_band(shift=cand):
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


def _decouple_locked_knots(
    f_knots: list[EpisodeKnot],
    f_grid: TransformedGrid,
    leader_pls: tuple[int, ...],
    leader_degrees: tuple[int, ...],
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[EpisodeKnot]:
    """#0017: a follower whose knots copy the leader's contour at one
    constant offset (octave doubling included as offset 0) pins the
    solver into planing -- no cost can escape a pinned position, so a
    densely knotted follower renders as faux-bourdon. When more than
    half the knots sit at a single offset from the resampled leader,
    every knot is re-derived from its slot's chord tones: the nearest
    root or third on the follower's own SIDE of the leader (below for
    the lower voice, above for the upper -- L004), never closer than a
    third, with consecutive knots forbidden to repeat a pitch level.
    The vertical interval then varies with the harmony instead of
    photocopying the contour (D004), and every knot is a chord tone
    of its slot. If a single offset still covers more than half the
    knots afterwards (the leader itself riding the chord), the knot
    mask is thinned to strong beats plus the structural endpoints so
    the solver can move contrarily between them. Deterministic and
    traced."""
    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(f_grid.positions)
    }
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    first_grid_onset: Fraction = f_grid.positions[0][0]

    def dominant_offset(knots: list[EpisodeKnot]) -> tuple[int, int]:
        offsets: list[int] = [
            k.pitch_level - leader_pls[onset_to_idx[k.onset]]
            for k in knots
            if k.onset in onset_to_idx
        ]
        assert offsets, "follower knots share no onsets with the grid"
        best: int = min(set(offsets), key=lambda o: (-offsets.count(o), o))
        return best, offsets.count(best)

    offset, count = dominant_offset(f_knots)
    if count * 2 <= len(f_knots):
        return f_knots

    bar: int = int(rep_onset / bar_length) + 1
    sign: int = 1 if follower_is_above else -1
    rederived: list[EpisodeKnot] = []
    prev_pl: int | None = None
    prev_iv: int | None = None
    prev_lead_pl: int | None = None
    for k in f_knots:
        idx: int | None = onset_to_idx.get(k.onset)
        if idx is None:
            rederived.append(k)
            continue
        lead_pl: int = leader_pls[idx]
        lead_deg: int = leader_degrees[idx]
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=k.onset)
        targets: frozenset[int] = _slot_root_third_degrees(
            slot=slot, frame_key=frame_key,
        )

        knot_is_strong: bool = classify_beat(onset=k.onset, metre=metre) == "strong"

        def interval_class(pl: int) -> int:
            return ((((lower_opening - 1 + pl) % 7) + 1) - lead_deg) % 7

        # A two-octave window on the follower's side of the leader
        # (starting a third away) visits every degree twice, so the
        # anti-repetition rule below always has an octave-displaced
        # alternative. Candidates stay inside the voice's pl range
        # (the solver widens its bounds to include every knot, so an
        # out-of-range knot would drag the whole line outside the
        # register), never form an octave/unison with the leader
        # (a pinned interval class 0 re-creates the doubling, and two
        # in a row are parallel octaves no solver pass can undo), and
        # never form the mode's TRITONE pair with the leader (v1_5
        # N5: a pinned B-over-F vertical is harmonically warranted by
        # the dominant but audibly exposed -- the fifth listening's
        # "weird intervals").
        # Target degrees relax in tiers -- root/third, full chord, any
        # degree -- because keeping the original knot would reinstate
        # the doubling this function exists to break.

        def knot_safe(pl: int) -> bool:
            cand_deg: int = ((lower_opening - 1 + pl) % 7) + 1
            ic: int = interval_class(pl=pl)
            if ic == 0:
                return False
            # #0054: a pinned follower knot on a strong beat that forms a
            # second/seventh with the leader is an unprepared strong-beat
            # dissonance no soft cost can move (the knot has one legal
            # level). Reject the dissonant classes at the choice point so
            # the re-derivation picks a consonant chord tone instead.
            # SECOND_SEVENTH (2nd/7th) is dissonant under inversion either
            # way; the TRITONE is handled below; the FOURTH is register-
            # dependent and left to the crossing/spacing guards. The class
            # is the shared taxonomy (#0090); the strong-beat policy is
            # this caller's own.
            cls: DissonanceClass = dissonance_class(
                upper_degree=cand_deg, lower_degree=lead_deg, mode=mode,
            )
            if knot_is_strong and cls == DissonanceClass.SECOND_SEVENTH:
                return False
            if cls == DissonanceClass.TRITONE:
                return False
            # Start-side seam contract (#0008): the FIRST knot may not
            # complete a D013 parallel from the previous section's
            # closing vertical (naturals compared; the piece checker
            # remains the authority).
            if start_seam is not None and k.onset == first_grid_onset:
                cand_midi: int = diatonic_pos_to_midi(
                    pos=start_seam.follower_base_pos + pl,
                    root_pc=root_pc, scale=scale,
                )
                if is_parallel_perfect_pair(
                    a1=start_seam.prev_leader_midi,
                    b1=start_seam.prev_follower_midi,
                    a2=start_seam.leader_first_midi,
                    b2=cand_midi,
                ):
                    return False
            return True

        # #0095 (D010 PREVENT, knot level): the leader's move from the
        # previous re-derived knot to this one. Re-deriving each follower
        # knot to the chord tone NEAREST the leader (`abs(pl - lead_pl)`
        # alone) makes the follower knots track the leader's contour
        # DIRECTION, so the two voices' knot lines plane in parallel even
        # though the vertical interval now varies (the seed-3331 bars 11-12
        # bare-fourths organum: the follower knots move down a step exactly
        # where the leader knots move down a step). Prefer a candidate whose
        # move from the previous follower knot runs CONTRARY (or oblique) to
        # the leader's move over the same span, breaking the planing at the
        # structural pins that anchor the whole bar (the knots carry a hard
        # pull the weak figure pull could not). Pure directional preference:
        # where the leader holds or this is the first re-derived knot the
        # term is inert and the nearest-chord-tone choice stands, so a bar
        # with no planing direction is unchanged.
        lead_dir: int = (
            (lead_pl > prev_lead_pl) - (lead_pl < prev_lead_pl)
            if prev_lead_pl is not None else 0
        )

        def planes_dir(pl: int) -> bool:
            if prev_pl is None or lead_dir == 0:
                return False
            foll_dir: int = (pl > prev_pl) - (pl < prev_pl)
            return foll_dir != 0 and foll_dir == lead_dir

        chord_degs: frozenset[int] = chord_degrees_in_frame(
            slot=slot, frame_key=frame_key,
        )
        all_degs: frozenset[int] = frozenset(range(1, 8))
        # Tiers relax root/third -> full chord -> any degree. Normally the
        # first non-empty tier wins (it carries the chord's identity). But
        # when EVERY candidate in that tier would plane against the leader,
        # widen into the next tier to find a direction-independent chord
        # tone (#0095): a planing pin reinstates the very organum the
        # decouple exists to break, and a wider chord tone that moves
        # contrarily is strictly better than the nearest planing one.
        candidates: list[int] = []
        for tier in (targets, chord_degs, all_degs):
            tier_cands: list[int] = [
                lead_pl + sign * delta
                for delta in range(2, 16)
                if ((lower_opening - 1 + lead_pl + sign * delta) % 7) + 1
                in tier
                and pl_low <= lead_pl + sign * delta <= pl_high
                and knot_safe(pl=lead_pl + sign * delta)
            ]
            candidates = candidates + [
                c for c in tier_cands if c not in candidates
            ]
            if candidates and any(not planes_dir(c) for c in candidates):
                break
        if not candidates:
            # The leader sits flush against the follower's territory;
            # keep the original knot rather than breach the register.
            rederived.append(k)
            prev_pl = k.pitch_level
            prev_iv = interval_class(pl=k.pitch_level)
            prev_lead_pl = lead_pl
            continue

        ranked: list[int] = sorted(
            candidates,
            key=lambda pl: (
                # A follower knot moving the SAME way as the leader plants
                # the planing the realised line then fills in (#0095) -- the
                # defect this decouple exists to break, so it is the primary
                # key: an oblique (held) or contrary chord-tone pin is always
                # preferred over a planing one. Inert at the first re-derived
                # knot and where the leader holds (planes_dir is False there).
                planes_dir(pl=pl),
                # Consecutive knots on the same perfect class would be
                # parallel fifths if the solver follows the pins.
                interval_class(pl=pl) == 4 and prev_iv == 4,
                pl == prev_pl,
                abs(pl - lead_pl),
            ),
        )
        new_pl: int = ranked[0]
        rederived.append(EpisodeKnot(
            onset=k.onset,
            degree=((lower_opening - 1 + new_pl) % 7) + 1,
            pitch_level=new_pl,
        ))
        prev_pl = new_pl
        prev_iv = interval_class(pl=new_pl)
        prev_lead_pl = lead_pl
    tracer.trace_decision(
        f"L2e Episode bar {bar}: follower knots contour-locked to "
        f"leader (offset {offset}, {count}/{len(f_knots)}); knots "
        f"re-derived from slot chord tones (#0017)"
    )

    offset2, count2 = dominant_offset(rederived)
    if count2 * 2 <= len(rederived):
        return rederived
    first_onset: Fraction = f_grid.positions[0][0]
    last_onset: Fraction = f_grid.positions[-1][0]
    thinned: list[EpisodeKnot] = [
        k for k in rederived
        if k.onset in (first_onset, last_onset)
        or classify_beat(onset=k.onset, metre=metre) == "strong"
    ]
    tracer.trace_decision(
        f"L2e Episode bar {bar}: lock persists after re-derivation "
        f"(offset {offset2}, {count2}/{len(rederived)}); knot mask "
        f"thinned to strong beats ({len(thinned)}/{len(rederived)} "
        f"knots) (#0017)"
    )
    return thinned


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
