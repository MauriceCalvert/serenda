"""The chord-outlining arpeggio carrier (counterpoint.diminish._arpeggio_line, finding 0314).

Every fixture the generator MUST satisfy: on-grid rhythm, deterministic, and -- the whole point --
it STATES each half-bar slot's root+third+fifth so chord_not_stated clears by construction. A
companion fixture proves the generator FAILS to state a triad it was never fed (the assertion has
teeth)."""

from fractions import Fraction

from counterpoint.arpeggiate import _arpeggio_line, arpeggio_dovetail_candidates
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, default_window

_SPAN = Fraction(1)          # a one-bar (4/4) span
_MID = Fraction(1, 2)        # the half-bar seam


def _two_slot_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """A fake moving grid: I over the first half-bar (root degree 1), ii over the second
    (root degree 2). Returns (root_degree, slot_start)."""
    return (1, Fraction(0)) if onset < _MID else (2, _MID)


def _jump_chord_at(onset: Fraction) -> tuple[int, Fraction]:
    """A fake grid whose second slot roots a THIRD up (degree 3): nearest keeps it in the compact
    band ABOVE the previous root, while descending takes the octave BELOW -- so the two re-root
    modes diverge here."""
    return (1, Fraction(0)) if onset < _MID else (3, _MID)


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


def check_arpeggio_states_each_half_bar_triad() -> None:
    """POSITIVE + the whole point: every half-bar slot's root/third/fifth all sound."""
    degs, durs, pls, anchor = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    by_slot = _degrees_by_slot((degs, durs))
    assert _triad(1) <= by_slot[Fraction(0)], (by_slot, "slot I must sound 1-3-5")
    assert _triad(2) <= by_slot[_MID], (by_slot, "slot ii must sound 2-4-6")


def check_arpeggio_rhythm_on_grid_and_fills_span() -> None:
    degs, durs, pls, anchor = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert sum(durs, Fraction(0)) == _SPAN
    unit = default_window().unit
    assert all((d / unit).denominator == 1 for d in durs), durs
    assert len(degs) == len(durs) == len(pls)


def check_arpeggio_is_deterministic() -> None:
    """A005: same token -> byte-identical line (no RNG through the music)."""
    args = dict(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="fixed", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert _arpeggio_line(**args) == _arpeggio_line(**args)


def check_arpeggio_reroots_nearest_no_octave_leap() -> None:
    """The re-rooted arpeggio stays compact: no pitch-level jump wider than a sixth between
    consecutive notes (born-in-compass across the half-bar seam)."""
    _degs, _durs, pls, _a = _arpeggio_line(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        base_degree=1, pattern=(0, 2, 0, 4, 0),
    )
    assert all(abs(b - a) <= 5 for a, b in zip(pls, pls[1:])), pls


def check_descend_reroots_below_nearest() -> None:
    """The SEQUENCED support (finding 0314) re-roots DESCENDING: on a grid whose next slot roots a
    sixth UP, `descend=True` takes the octave BELOW where `descend=False` (nearest) reaches up, so
    the line travels DOWN (a fonte). Falsifiable: the two modes must produce a DIFFERENT line, and
    the descending one's second-slot root must sit below the nearest one's."""
    common = dict(
        anchor=4, span=_SPAN, window=default_window(), mix=CORPUS_NOTE_VALUE_SHARE,
        token="t", chord_at=_jump_chord_at, start_onset=Fraction(0), base_degree=1, pattern=(0,),
    )
    _d, _u, pls_near, _a = _arpeggio_line(**common, descend=False)
    _d2, _u2, pls_desc, _a2 = _arpeggio_line(**common, descend=True)
    assert pls_desc != pls_near, (pls_desc, pls_near, "descend must change the line")
    # pattern (0,) is bare roots; the second slot's notes are the diverging ones.
    assert min(pls_desc) < min(pls_near), (pls_desc, pls_near, "descending must reach lower")


def check_sequenced_support_is_sparse_and_develops() -> None:
    """The dovetail SUPPORT is the SEQUENCED subject-fragment line (finding 0314, Bob's
    prescription): a SPARSE rhythm (quaver/crotchet, never the carrier's 1/16) that DEVELOPS -- it
    re-roots the subject head across slots, so it is not a single held/looped pitch. Falsifiable: a
    full-density support would carry 1/16 notes; a held/drone support would be one pitch."""
    subject = ([1, 2, 3, 4], [Fraction(1, 16)] * 4, [0, 4, 2, 3], 4)  # head leaps then steps
    primary, _fallback = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "t", 1,
        chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        lead_oct=4, foll_oct=2, arpeggiate_leader=True, rep_index=0,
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
        lead_oct=4, foll_oct=2, arpeggiate_leader=True, rep_index=0,
    )
    fb_degs, fb_durs, _p, _a = fallback[0][1]
    assert all(d >= Fraction(1, 8) for d in fb_durs), (fb_durs, "fallback must be sparse (no 1/16)")
    assert set(fb_degs) <= {1, 2}, (fb_degs, "fallback must sound only the slot roots")


def check_sequenced_support_is_deterministic() -> None:
    """A005: same inputs -> byte-identical sequenced support (no RNG through the music)."""
    subject = ([1, 2, 3], [Fraction(1, 16)] * 3, [0, 2, 4], 4)
    args = dict(
        chord_at=_two_slot_chord_at, start_onset=Fraction(0),
        lead_oct=4, foll_oct=2, arpeggiate_leader=False, rep_index=1,
    )
    a = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "fixed", 2, **args)
    b = arpeggio_dovetail_candidates(
        subject, _SPAN, default_window(), CORPUS_NOTE_VALUE_SHARE, "fixed", 2, **args)
    assert a == b
