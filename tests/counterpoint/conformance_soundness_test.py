# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Soundness: every output is clean (design S6).

Over a sweep of (metre, skeleton) and every invertibility mode, enumerate a sample of
the legal set and assert the REAL check_piece detectors report zero subject-hard
patterns on every emitted pair. This is E008-safe: no golden file, the oracle is the
detector on the realised pair.
"""

from fractions import Fraction

from counterpoint.frame import (
    INVERTIBILITY_MODES, MODE_PLAIN,
)
from counterpoint.solve import enumerate_pairs
from tests.counterpoint.support import (
    detector_hard_faults, dominant_slot, make_frame, tonic_slot,
)

_SAMPLE: int = 120


def _skeletons() -> list[tuple]:
    """(label, key, metre, slots, n_bars) sweep points."""
    c_tonic = (tonic_slot("C", 0, Fraction(0), Fraction(2)),)
    c_TD = (
        tonic_slot("C", 0, Fraction(0), Fraction(1)),
        dominant_slot("C", 7, frozenset(), Fraction(1), Fraction(2)),
    )
    a_minor_TD = (
        tonic_slot("Am", 9, Fraction(0), Fraction(1)),
        dominant_slot("Am", 4, frozenset({7}), Fraction(1), Fraction(2)),   # E major: G->G#
    )
    return [
        ("C tonic 4/4", "C", (4, 4), c_tonic, 2),
        ("C I-V 4/4", "C", (4, 4), c_TD, 2),
        ("Am i-V 4/4", "Am", (4, 4), a_minor_TD, 2),
    ]


def check_every_emitted_pair_is_detector_clean() -> None:
    seen: int = 0
    for label, key, metre, slots, n_bars in _skeletons():
        for mode in INVERTIBILITY_MODES:
            frame = make_frame(key=key, metre=metre, slots=slots, n_bars=n_bars,
                               invertibility=mode)
            pairs = enumerate_pairs(frame=frame, limit=_SAMPLE)
            assert pairs, f"{label} / {mode}: legal set is empty -- sweep point is vacuous"
            for pair in pairs:
                faults = detector_hard_faults(notes=pair.to_notes(), frame=frame)
                assert not faults, (
                    f"{label} / {mode}: emitted pair faults {[f.kind for f in faults]} "
                    f"-- the solver admitted an unclean pair"
                )
                seen += 1
    assert seen > 0


def check_minor_leading_tone_is_reachable() -> None:
    """A minor-key dominant slot must let the subject reach its warranted leading tone;
    the realised g# sounds a semitone above the natural subtonic (design S5)."""
    slots = (
        tonic_slot("Am", 9, Fraction(0), Fraction(1)),
        dominant_slot("Am", 4, frozenset({7}), Fraction(1), Fraction(2)),
    )
    frame = make_frame(key="Am", slots=slots, n_bars=2, invertibility=MODE_PLAIN)
    # Existence property: a warranted-leading-tone solution is REACHABLE. The enumeration
    # is a sample, so the limit must be wide enough to surface one; the feasible set widened
    # when the physical-leap law was excised, pushing a raised solution past the first few
    # hundred, so the sample is 1000 (a raised pair appears by then, 200 is now too coarse).
    pairs = enumerate_pairs(frame=frame, limit=1000)
    raised = any(
        alt == 1
        for pair in pairs for line in pair.voices for alt in line.alterations
    )
    assert raised, "no solution reached the warranted leading tone in the minor dominant"
