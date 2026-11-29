"""The chord-outlining arpeggio carrier (counterpoint.arpeggiate._arpeggio_line, finding 0314).

Every fixture the generator MUST satisfy: on-grid rhythm, deterministic, and -- the whole point --
it STATES each half-bar slot's root+third+fifth so chord_not_stated clears by construction. The
register fixtures pin the bar23_register model: every carrier note lies inside the one-octave band
around the voice's register frame, so a V -> i seam cannot drop the figure a fifth; the support
cell is voiced in that band as a whole. A companion fixture proves the generator FAILS to state a
triad it was never fed (the assertion has teeth)."""

from fractions import Fraction

from counterpoint.arpeggiate import _HALF_LADDER, _arpeggio_line, arpeggio_dovetail_candidates
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window
from theory.harmony import MINOR_SCALE_ST, nearest_diatonic_pos, parse_key, realise_statement_voices

_SPAN = Fraction(1)          # a one-bar (4/4) span
_MID = Fraction(1, 2)        # the half-bar seam
_FRAME = (4, 1)              # register frame: degree 1 at octave 4 (the tonic ladder's foot)


def _two_slot_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """A fake moving grid: I over the first half-bar (root degree 1), ii over the second
    (root degree 2). Returns (root_degree, slot_start)."""
    return (1, Fraction(0)) if onset < _MID else (2, _MID)


def _jump_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """A fake grid whose second slot roots a THIRD up (degree 3) -- a rising root chain."""
    return (1, Fraction(0)) if onset < _MID else (3, _MID)


def _dominant_tonic_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """The bar-23 seam: V (root degree 5) over the first half-bar, i (degree 1) over the second."""
    return (5, Fraction(0)) if onset < _MID else (1, _MID)


def _dominant_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """One V slot over the whole span."""
    return (5, Fraction(0))


def _degrees_by_slot(pls_degs_durs: tuple[list[int], list[Fraction]]) -> dict[Fraction, set[int]]:
    degs, durs = pls_degs_durs
    out: dict[Fraction, set[int]] = {Fraction(0): set(), _MID: set()}
    acc = Fraction(0)
    for deg, d in zip(degs, durs):
        slot = Fraction(0) if acc < _MID else _MID
        out[slot].add(deg)
        acc += d
    return out


def _triad(root: int) -> set[int]:
    return {((root - 1 + i) % 7) + 1 for i in (0, 2, 4)}


def _frame_pls(line: tuple, frame: tuple[int, int]) -> list[int]:
    """The line's pitch levels re-measured from *frame* (pl 0 == the frame's position), undoing
    the SliceVoice's first-note anchoring."""
    degs, _durs, pls, anchor = line
    first: int = anchor * 7 + (degs[0] - 1)
    base: int = frame[0] * 7 + (frame[1] - 1)
    return [first + pl - base for pl in pls]


def _carrier(chord_at, pattern=(0, 2, 0, 4, 0), token="t", frame=_FRAME) -> tuple:
    """A carrier whose every slot opens on its ROOT. A slot nothing pins and no joint anchors opens on its THIRD
    (`arpeggio_anchor.third_first`, operator 2026-11-29: bare octaves on the beat sounded modern), so these voicing
    checks pin the root as the plan does for a slot whose root it owes this voice (`root_owed`) and keep testing the
    register model they are about."""
    return _arpeggio_line(
        frame=frame, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token=token, chord_at=chord_at, start_onset=Fraction(0), pattern=pattern, root_owed=lambda onset: True,
    )


def _support(chord_at, cell: tuple[int, ...], token="t", frame=_FRAME) -> tuple:
    return _arpeggio_line(
        frame=frame, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token=token, chord_at=chord_at, start_onset=Fraction(0), pattern=cell, cell=True,
    )


def check_arpeggio_states_each_half_bar_triad() -> None:
    """POSITIVE + the whole point: every half-bar slot's root/third/fifth all sound."""
    degs, durs, pls, anchor = _carrier(_two_slot_chord_at)
    by_slot = _degrees_by_slot((degs, durs))
    assert _triad(1) <= by_slot[Fraction(0)], (by_slot, "slot I must sound 1-3-5")
    assert _triad(2) <= by_slot[_MID], (by_slot, "slot ii must sound 2-4-6")


def check_arpeggio_rhythm_on_grid_and_fills_span() -> None:
    degs, durs, pls, anchor = _carrier(_two_slot_chord_at)
    assert sum(durs, Fraction(0)) == _SPAN
    unit = default_window().unit
    assert all((d / unit).denominator == 1 for d in durs), durs
    assert len(degs) == len(durs) == len(pls)


def check_arpeggio_is_deterministic() -> None:
    """A005: same token -> byte-identical line (no RNG through the music)."""
    assert _carrier(_two_slot_chord_at, token="fixed") == _carrier(_two_slot_chord_at, token="fixed")


def check_slice_voice_contract_first_note_anchored() -> None:
    """The returned SliceVoice is anchored on its own first note (`pls[0] == 0`, `anchor` its
    octave, every degree the one its position sounds), so the realisers' `base_pos = anchor*7 +
    (degrees[0]-1)` reads the line at the pitch the frame intended: realised in B minor from frame
    (4, 1), the i-slot figure sounds the B/D/F# classes."""
    line = _carrier(_dominant_tonic_chord_at)
    _degs, _durs, pls, _anchor = line
    assert pls[0] == 0, line
    notes = realise_statement_voices(voices=[line], key="Bm")
    root_pc, _mode = parse_key(key="Bm")
    assert all(0 <= n.pitch <= 127 for n in notes)
    heard = {n.pitch % 12 for n in notes}
    assert {(root_pc + MINOR_SCALE_ST[d - 1]) % 12 for d in (1, 3, 5)} <= heard, (heard, "tonic triad")


def check_carrier_stays_in_the_band_across_a_dominant_to_tonic_seam() -> None:
    """The bar23_register model, POSITIVE: over V -> i every carrier note lies within the band's
    reach [-4, +4] around the register frame, for every pattern, and the tonic figure's centre sits
    beside the dominant figure's -- never a fifth below it (invention seed 1000 bar 23, F#5-A#5-C#6
    then B4-D5-F#5, whose figure centres lay a sixth apart)."""
    reach: int = _HALF_LADDER + 1
    for pattern in ((0, 2, 0, 4, 0), (0, 2, 4, 2), (0, 4, 2, 0), (0, 2, 4, 2, 0)):
        degs, durs, _pls, _a = _carrier(_dominant_tonic_chord_at, pattern=pattern)
        pls = _frame_pls((degs, durs, _pls, _a), _FRAME)
        assert all(-reach <= pl <= reach for pl in pls), (pattern, pls)
        v_pls = [pl for pl, d in zip(pls, degs) if d in _triad(5)]
        i_pls = [pl for pl, d in zip(pls, degs) if d in _triad(1)]
        v_centre = sum(v_pls) / len(v_pls)
        i_centre = sum(i_pls) / len(i_pls)
        assert abs(v_centre - i_centre) <= _HALF_LADDER, (pattern, pls, v_centre, i_centre)


def check_carrier_edge_member_continues_the_line() -> None:
    """Continuity, POSITIVE: over I (root degree 1 at the frame) with pattern 1-3-5, the fifth's
    in-band level is -3 (a sixth below the third at +2); the member voicing lets it continue the
    ascent one step past the band's edge (+4) instead, because the leap is smaller. Falsifiable:
    the strict-band model gives [0, 2, -3]."""
    pls = _frame_pls(_carrier(lambda onset: (1, Fraction(0)), pattern=(0, 2, 4)), _FRAME)
    assert pls[:3] == [0, 2, _HALF_LADDER + 1], pls


def check_carrier_first_member_follows_the_previous_close() -> None:
    """Over V (root degree 5, in-band -3 / edge +4) the figure's first member follows the voice's
    previous close within reach: a close at +3 seats the root at +4, a close at -2 seats it at -3,
    and no close seats it in the band (-3). Falsifiable: an octave-flip model ignores the close."""
    def _first(near: int | None) -> int:
        return _frame_pls(_arpeggio_line(
            frame=_FRAME, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
            token="t", chord_at=_dominant_chord_at, start_onset=Fraction(0), pattern=(0, 2, 4),
            near=near, root_owed=lambda onset: True,
        ), _FRAME)[0]
    assert _first(3) == _HALF_LADDER + 1
    assert _first(-2) == -_HALF_LADDER
    assert _first(None) == -_HALF_LADDER


def check_carrier_members_never_beyond_reach() -> None:
    """The reach is a hard bound: a previous close far above the band cannot pull any member past
    +4 (nothing drifts with the previous figure)."""
    for near in (12, -12):
        pls = _frame_pls(_arpeggio_line(
            frame=_FRAME, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
            token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0), pattern=(0, 2, 4),
            near=near,
        ), _FRAME)
        assert all(abs(pl) <= _HALF_LADDER + 1 for pl in pls), (near, pls)


def check_carrier_revoices_a_high_root_with_its_fifth_below() -> None:
    """NEGATIVE CONTROL for the retired ladder model: degree 5 (V's root) lies ABOVE the band's
    +3 ceiling on the tonic ladder (pl +4), so the old root-anchored ascending figure put V at
    pls 4/6/8. The band model must instead voice V's root at pl -3 (a fourth BELOW the frame) with
    its third at -1 and its fifth at +1 -- the BWV 784 b1-2 inversion -- so the figure never climbs
    the ladder. Falsifiable: a ladder-rooted line has a positive V-root pl."""
    degs, durs, _pls, _a = _carrier(_dominant_tonic_chord_at, pattern=(0, 2, 4))
    pls = _frame_pls((degs, durs, _pls, _a), _FRAME)
    assert degs[0] == 5 and pls[0] == -_HALF_LADDER, (pls, degs)
    assert min(pls) >= -_HALF_LADDER and max(pls) <= _HALF_LADDER + 1, pls


def check_carrier_band_is_fixed_not_threaded() -> None:
    """Drift-freedom: the band is the FRAME's, not the previous figure's. Over I -> iii (a rising
    root chain the threaded "nearest previous root" walk climbs) the second slot's notes still lie
    within the band's reach [-4, +4] of the frame, and the whole line spans at most that reach."""
    reach: int = _HALF_LADDER + 1
    pls = _frame_pls(_carrier(_jump_chord_at), _FRAME)
    assert max(pls) - min(pls) <= 2 * reach, pls
    assert all(-reach <= pl <= reach for pl in pls), pls


def check_support_cell_is_voiced_in_band_as_a_whole() -> None:
    """The SUPPORT cell (root + contour) is seated with its MIDPOINT nearest the frame, not its
    root: a head that leaps down a sixth (0, -6, -4, -2) over V (root degree 5, whose in-band pl is
    -3) must put its root an octave UP (pl +4) so the cell spans +4..-2 around the frame, where a
    root-in-band placement (-3) would sink the cell to -9. Falsifiable: the root-in-band model
    yields -3."""
    pls = _frame_pls(_support(_dominant_chord_at, cell=(0, -6, -4, -2)), _FRAME)
    assert pls[0] == _HALF_LADDER + 1, pls
    assert -_HALF_LADDER <= (min(pls) + max(pls)) // 2 <= _HALF_LADDER, pls


def check_bare_root_support_sits_in_the_band() -> None:
    """NEGATIVE CONTROL for the cell rule: a bare-root cell (0,) has no contour to centre, so its
    root takes the in-band pitch level (-3 for V), never an octave candidate outside the band."""
    pls = _frame_pls(_support(_dominant_chord_at, cell=(0,)), _FRAME)
    assert pls and all(pl == -_HALF_LADDER for pl in pls), pls


def check_support_cell_octave_follows_the_previous_close_within_the_band() -> None:
    """Over IV (root degree 4, in-band pl +3) the cell (0, 1) has two in-register candidates: root
    at +3 (midpoint +3.5) and at -4 (midpoint -3.5). The choice follows the voice's previous close
    (`near`, in frame pitch levels): a close at -2 seats the cell at -4, a close at +5 seats it at
    +3, and no close leaves the in-band root (+3). Falsifiable: a lower-wins tie rule would give -4
    regardless of the close -- the octave hop between two reps over the same chord (seed 1000 bar
    22 bass, B3-C#4 then B2-C#3)."""
    def _first_pl(near: int | None) -> int:
        line = _arpeggio_line(
            frame=_FRAME, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
            token="t", chord_at=lambda onset: (4, Fraction(0)), start_onset=Fraction(0),
            pattern=(0, 1), cell=True, near=near,
        )
        return _frame_pls(line, _FRAME)[0]
    assert _first_pl(-2) == -4
    assert _first_pl(5) == 3
    assert _first_pl(None) == 3


def check_support_cell_continuity_never_leaves_the_band() -> None:
    """The band anchors the octave choice: a previous close far above the band cannot pull the
    cell out of register -- over V (in-band root -3, cell (0, 2)) a close at +12 still seats the
    root at -3: the +4 candidate's midpoint (+5) lies beyond the band even with the one-step
    continuity hysteresis. Falsifiable: an unanchored nearest-the-previous-close rule seats +4."""
    line = _arpeggio_line(
        frame=_FRAME, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_dominant_chord_at, start_onset=Fraction(0),
        pattern=(0, 2), cell=True, near=12,
    )
    assert _frame_pls(line, _FRAME)[0] == -_HALF_LADDER


def check_support_reroots_with_the_slot_chain_in_band() -> None:
    """Across I -> iii the support cell follows the slot roots (it sequences the fragment along
    the chain) and both re-rootings keep the cell's midpoint inside the band."""
    degs, durs, _pls, _a = _support(_jump_chord_at, cell=(0, 1, 0))
    pls = _frame_pls((degs, durs, _pls, _a), _FRAME)
    by_slot = _degrees_by_slot((degs, durs))
    assert 1 in by_slot[Fraction(0)] and 3 in by_slot[_MID], by_slot
    assert all(-_HALF_LADDER - 1 <= pl <= _HALF_LADDER + 1 for pl in pls), pls


def check_nearest_diatonic_pos_inverts_the_frame() -> None:
    """`nearest_diatonic_pos` is the frame's inverse: B minor, target 69 (A4) -> the position of A4
    (octave 3, degree 7); a tie (target 70, between A4 and B4) resolves to the LOWER position."""
    root_pc, _m = parse_key(key="Bm")
    pos = nearest_diatonic_pos(target_midi=69, root_pc=root_pc, scale=MINOR_SCALE_ST)
    assert (pos // 7, pos % 7 + 1) == (3, 7), pos
    tie = nearest_diatonic_pos(target_midi=70, root_pc=root_pc, scale=MINOR_SCALE_ST)
    assert tie == pos, (tie, pos, "a tie seats on the lower position")


def check_sequenced_support_is_sparse_and_develops() -> None:
    """The dovetail SUPPORT is the SEQUENCED subject-fragment line (finding 0314, Bob's
    prescription): a SPARSE rhythm (quaver/crotchet, never the carrier's 1/16) that DEVELOPS -- it
    re-roots the subject head across slots, so it is not a single held/looped pitch. Falsifiable: a
    full-density support would carry 1/16 notes; a held/drone support would be one pitch."""
    subject = ([1, 2, 3, 4], [Fraction(1, 16)] * 4, [0, 4, 2, 3], 4)  # head leaps then steps
    primary, _fallback = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "t", 1,
        chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        lead_frame=(4, 1), foll_frame=(2, 1), arpeggiate_leader=True, rep_index=0,
    )
    # arpeggiate_leader=True -> pair is (carrier, support); the support is the follower (index 1).
    _sd, supp_durs, supp_pls, _sa = primary[0][1]
    assert supp_durs, "support must have notes"
    assert all(d >= Fraction(1, 8) for d in supp_durs), (supp_durs, "support must be sparse (no 1/16)")
    assert len(set(supp_pls)) > 1, (supp_pls, "support must develop, not hold one pitch")


def check_fallback_support_states_only_the_roots() -> None:
    """The FALLBACK tier's support is a bare-ROOT line: sparse, one re-rooted root per slot, so the
    carrier+support still STATE the chord where the leaping sequence would clash (family-2
    chord_not_stated). Falsifiable: its degrees are ONLY the slot roots (1, 2 on the two-slot grid),
    never the head contour's leaps; and it is sparse (no 1/16)."""
    subject = ([1, 2, 3, 4], [Fraction(1, 16)] * 4, [0, 4, 2, 3], 4)
    _primary, fallback = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "t", 1,
        chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        lead_frame=(4, 1), foll_frame=(2, 1), arpeggiate_leader=True, rep_index=0,
    )
    fb_degs, fb_durs, _p, _a = fallback[0][1]
    assert all(d >= Fraction(1, 8) for d in fb_durs), (fb_durs, "fallback must be sparse (no 1/16)")
    assert set(fb_degs) <= {1, 2}, (fb_degs, "fallback must sound only the slot roots")


def check_sequenced_support_is_deterministic() -> None:
    """A005: same inputs -> byte-identical sequenced support (no RNG through the music)."""
    subject = ([1, 2, 3], [Fraction(1, 16)] * 3, [0, 2, 4], 4)
    args = dict(
        chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        lead_frame=(4, 1), foll_frame=(2, 1), arpeggiate_leader=False, rep_index=1,
    )
    a = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "fixed", 2, **args)
    b = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "fixed", 2, **args)
    assert a == b


def check_an_unpinned_slot_opens_on_its_third() -> None:
    """A slot nothing pins and no joint anchors opens on its THIRD, so the carrier meets the other voice's root in a
    third or sixth, not a bare octave (operator 2026-11-29). Falsifiable: the old rule opened on the root (degree 1)."""
    degs, _durs, _pls, _a = _arpeggio_line(
        frame=_FRAME, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE, token="t",
        chord_at=lambda onset: (1, Fraction(0)), start_onset=Fraction(0), pattern=(0, 2, 4))
    assert degs[0] == 3, degs


def check_a_figure_closing_on_its_first_member_never_repeats_it_when_the_slot_goes_round_again() -> None:
    from counterpoint.arpeggio_anchor import figure_member
    for pattern in ((0, 2, 0, 4, 0), (0, 4, 2, 0), (0, 2, 4, 2, 0)):
        played = [figure_member(pattern, i, 0) for i in range(3 * len(pattern))]
        assert all(a != b for a, b in zip(played, played[1:])), (pattern, played)
    assert [figure_member((0,), i, 0) for i in range(3)] == [0, 0, 0], "a one-member figure is the root support"


def check_a_scale_run_through_the_chord_is_not_rotated() -> None:
    from counterpoint.arpeggio_anchor import figure_member
    run = (0, 1, 2, 3, 4)
    assert [figure_member(run, i, 1) for i in range(5)] == [0, 1, 2, 3, 4], "rotating a run would break its steps"
    assert figure_member((0, 2, 4), 0, 1) == 2, "a triad figure still rotates"
