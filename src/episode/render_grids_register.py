"""Register authority: octave seating, capability pl-bounds, and the pl-range.

Split from render_grids.py (M008 size): the capability-first register helpers --
the whole-octave shift into compass, the capability expressed in the solver's pl
frame, the one pre-solve register authority (seat_voice), and the anchor-octave
pitch-level range. Re-exported from episode.render_grids so external callers resolve
the original module path unchanged.
"""
from __future__ import annotations

from common.domain import (
    EpisodeSpec,
    VoiceCapability,
)
from episode.episode_solver import EpisodeKnot
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    compute_diatonic_bounds,
    diatonic_pos_to_midi,
    parse_key,
)


def best_octave_shift_into_compass(
    pitches: list[int], compass: tuple[int, int]
) -> int:
    """The whole-octave shift (in OCTAVES, may be negative) that, applied to
    every pitch, minimises the line's total breach of *compass*, preferring no
    shift.

    #0079 / #0111 (D010 prevent, A006, L025): the capability-first REGISTER
    AUTHORITY (`seat_voice`) uses this ONCE, pre-solve, to seat a voice's
    structural knots inside its instrument compass -- deterministic (ties to the
    smaller shift, then the lower placement), never a per-note proximity guess;
    the contour is preserved exactly. On a wide single-body keyboard compass the
    zero shift always wins, so the keyboard anchor is unchanged. Voice-agnostic
    (D011): the compass is the only input. The unit is octaves so callers in
    pitch-level space (x7 positions) and MIDI space (x12 semitones) share one
    selection (A007). The entry path (`entry_renderer`) also reads it for its own
    seat; it lives here in the leaf grid module so every renderer imports it
    without a cycle."""
    lo, hi = compass

    def breach(shift: int) -> int:
        return sum(
            max(0, lo - (p + 12 * shift)) + max(0, (p + 12 * shift) - hi)
            for p in pitches
        )

    # -8..8 covers every reachable MIDI octave for any real range.
    best: tuple[int, int, int] = min(
        (breach(shift), abs(shift), shift) for shift in range(-8, 9)
    )
    return best[2]


# The pl-frame compass scan window (#0111 Stage 2.1): a generous bound around
# any anchor, covering every real instrument compass at any octave the planner
# anchors to (8+ octaves either side). Module-private; a single function uses it.
_CAPABILITY_SCAN_PLS: int = 60


def capability_pl_bounds(
    base_pos: int,
    capability: VoiceCapability,
    root_pc: int,
    scale: tuple[int, ...],
) -> tuple[int, int, frozenset[int] | None]:
    """The voice's capability expressed in its OWN base_pos pitch-level frame
    (#0111 Stage 2.1): `(comp_low, comp_high, allowed_pls)`, the inclusive pl band
    whose realised pitch `diatonic_pos_to_midi(base_pos + pl)` lies inside the
    instrument compass, plus -- for a natural brass -- the gapped set of in-series
    pls (`None` for every chromatic body and the keyboard, where the band IS the
    allowed set). The episode solver enumerates legal pls in THIS frame, so a
    candidate is in-capability iff it falls in the band (and, brass, the set) --
    the per-note analogue of the subject's #0098 span clamp lifted to the line.

    Frame-correct BY CONSTRUCTION: it uses the solver's own `base_pos`, so the
    bound never disagrees with the realised octave (the #0110 multi-frame defect
    is impossible here). `diatonic_pos_to_midi` is monotonic in position, so a
    bounded scan finds the band edges with no `compute_diatonic_bounds` opening
    assert -- a tight consort with a drifted opening degree cannot crash this. For
    a keyboard `capability.compass` is the wide body-union, so the band covers
    every pl the solver enumerates and the bound is inert (byte-identical)."""
    lo_midi, hi_midi = capability.compass
    assert lo_midi <= hi_midi, f"empty capability compass {capability.compass}"
    comp_low: int | None = None
    comp_high: int | None = None
    for pl in range(-_CAPABILITY_SCAN_PLS, _CAPABILITY_SCAN_PLS + 1):
        midi: int = diatonic_pos_to_midi(
            pos=base_pos + pl, root_pc=root_pc, scale=scale,
        )
        if lo_midi <= midi <= hi_midi:
            if comp_low is None:
                comp_low = pl
            comp_high = pl
    assert comp_low is not None and comp_high is not None, (
        f"no pitch level within +/-{_CAPABILITY_SCAN_PLS} of base_pos {base_pos} "
        f"realises inside compass {capability.compass} (root_pc {root_pc}); the "
        f"anchor is unreachable on this instrument -- fix the register planner"
    )
    if capability.playable_pitches is None:
        return comp_low, comp_high, None
    allowed_pls: frozenset[int] = frozenset(
        pl for pl in range(comp_low, comp_high + 1)
        if diatonic_pos_to_midi(pos=base_pos + pl, root_pc=root_pc, scale=scale)
        in capability.playable_pitches
    )
    return comp_low, comp_high, allowed_pls


def seat_voice(
    base_pos: int,
    knots: "list[EpisodeKnot]",
    capability: VoiceCapability,
    root_pc: int,
    scale: tuple[int, ...],
) -> tuple[int, int, int, frozenset[int] | None]:
    """The capability-first REGISTER AUTHORITY (#0111 Stage 2.3): decide a
    voice's register ONCE, pre-solve, from its built knots against the
    instrument capability. Returns `(seat_octaves, comp_low, comp_high,
    allowed_pls)` where `seat_octaves` is the whole-octave shift that seats the
    knots' realised pitches inside the compass and the `comp_*` band is the
    capability bound in the SEATED frame (the pl values `p` -- offsets from the
    voice's `base_pos` -- whose emit-realised pitch `base_pos + 7*seat + p` lies
    in compass).

    This replaces the post-solve emit-time seat (`_anchor_pos_in_compass`, #0110):
    the whole-octave placement is now ONE decision read by the solver bound (the
    free enumeration is filtered to `comp_*`), by the realised line (the rep
    stores `opening_octave + seat`), and nowhere re-decided. A whole-octave seat
    fixes OFFSET; the SPAN is held in-compass by the enumeration bound and, at the
    line's structural level, by the subject/CS span clamps (#0098 / Stage 1), so a
    line wider than the compass surfaces as a residual fault, never papered over
    (D008). Keyboard: the wide body-union compass contains the knots at the
    planner octave, so `seat == 0`, the band covers the whole line, and the
    voice's anchor + enumeration are unchanged (byte-identical).

    It seats a line that OPENS a register -- a repetition. A line that CONTINUES one
    is not seated again: the directed free tail inherits its repetition's seated frame
    (#0472) and reads only `capability_pl_bounds` in it, because a seat shifts EVERY
    knot and a continuation's first knot is a note that has already sounded. Asked of a
    tail whose chord snap had overshot the keyboard's top F6, this returned -1 and the
    sounded E4 start became E3, under the bass pedal."""
    knot_pitches: list[int] = [
        diatonic_pos_to_midi(pos=base_pos + k.pitch_level, root_pc=root_pc, scale=scale)
        for k in knots
    ]
    seat: int = best_octave_shift_into_compass(
        pitches=knot_pitches, compass=capability.compass,
    )
    comp_low, comp_high, allowed = capability_pl_bounds(
        base_pos=base_pos + 7 * seat,
        capability=capability, root_pc=root_pc, scale=scale,
    )
    return seat, comp_low, comp_high, allowed


def _pl_range_and_octave(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
    instrument_range: tuple[int, int],
) -> tuple[int, int, int]:
    """Pitch-level range AND the anchor octave it is measured in.

    The planner's opening_octave was assigned for the voice's
    UNTRANSPOSED line opening; per-repetition sequential transposition
    (and voice exchange) can hand this function a wrapped opening
    degree whose pitch at that octave falls outside the register --
    compute_diatonic_bounds would assert. The anchor only fixes the
    pl-zero reference, so re-anchor deterministically: try octaves by
    distance from the planned one (lower first on ties), widening the
    register by semitone steps only if no octave lands inside.

    The returned octave is the frame the (pl_lo, pl_hi) are relative to
    (`base_pos = octave * 7 + (opening_degree - 1)`). A caller that realises
    pitches from these bounds MUST anchor on this octave, not the planner's --
    they differ whenever the re-anchoring fired (e.g. a layered interior voice
    whose anchor key differs from the planner's). There used to be a wrapper
    that DISCARDED it, on the premise that a skeleton-pinned outer voice's
    planned octave is always the chosen one; it is not, and both its callers
    were realising a whole octave from the frame their bounds were measured in
    (#0426 for the repetitions, #0435 for the free tail). It is deleted, so
    the octave cannot be dropped by accident: a caller free to adopt this frame
    takes the octave (`render_repetition_frame`), and one whose frame is fixed
    converts into it (`_pl_range_in_frame`)."""
    lo_midi, hi_midi = spec.register[voice]
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_oct: int = spec.opening_octave[voice]
    candidates: list[int] = sorted(
        range(1, 9), key=lambda o: (abs(o - base_oct), o),
    )
    # Widening past the planner's register risks pitches the instrument
    # cannot play (the register often sits flush against an edge of the
    # range): clamp every widened window to the instrument.
    inst_lo, inst_hi = instrument_range
    lo_midi = max(lo_midi, inst_lo)
    hi_midi = min(hi_midi, inst_hi)
    for widen in range(0, 25):
        lo_w: int = max(lo_midi - widen, inst_lo)
        hi_w: int = min(hi_midi + widen, inst_hi)
        for o in candidates:
            midi: int = diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            )
            if lo_w <= midi <= hi_w:
                pl_lo, pl_hi = compute_diatonic_bounds(
                    lo=lo_w, hi=hi_w,
                    root_pc=root_pc, mode=mode,
                    opening_degree=opening_degree,
                    opening_octave=o,
                )
                return pl_lo, pl_hi, o
    assert False, (
        f"No anchor octave for degree {opening_degree} near register "
        f"({lo_midi}, {hi_midi}) in {key!r}"
    )


def _pl_range_in_frame(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
    instrument_range: tuple[int, int],
    frame_octave: int,
) -> tuple[int, int]:
    """`_pl_range_and_octave`'s window, re-expressed in the CALLER'S OWN frame.

    That function returns bounds measured in the octave IT chose, and says so: *"A caller
    that realises pitches from these bounds MUST anchor on this octave, not the planner's."*
    A caller free to adopt the chosen octave simply takes it, as `render_repetition_frame`
    does since #0426. The free tail is not free to: it
    anchors on the LAST REPETITION's stored opening octave (#0472), and the re-anchor fires
    whenever the repetition's own opening degree sounds outside the band at the planner's
    octave -- so the two frames differ by whole octaves, and the tail was being solved, and
    its endpoint clamped, in a window up to an octave away from the notes it had to join.
    Measured on duetto G/1005's episode at bars 7-8: frame octave 2, chosen octave 3,
    window (-4, 1) applied as if it meant G2-A2 when it means G3-A3 -- an octave below the
    episode's own planned band of 48-58.

    Both are pitch-level frames over the same diatonic positions, so the correction is
    exact: shift by the seven positions an octave holds. No clamp, no widening, no judgement
    -- a coordinate change, and the bounds still describe exactly the pitches the band and
    the instrument allow."""
    pl_lo, pl_hi, anchor_octave = _pl_range_and_octave(
        spec=spec, voice=voice, opening_degree=opening_degree,
        key=key, instrument_range=instrument_range,
    )
    shift: int = (anchor_octave - frame_octave) * 7  # lawcheck: L028 diatonic octave -> positions, a frame conversion
    return pl_lo + shift, pl_hi + shift
