# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The invertibility PROFILE of a solved pair -- the single source of truth.

Invertibility at interval N is a property of the realised S+CS verticals (voice 0
vs voice 1), transposition-invariant (design S5, settled 2026-08-19). This measures
it directly, per interval, on the SOLVED pair's fixed pitches: for each distance the
countersubject is lifted a genuine voice-exchange above the subject (distance plus
whole octaves) and the derivative combination is realised through the SAME realiser
the pair gate uses (theory.harmony.realise_statement_voices) and judged by the SAME
authority (checker.piece_checker.check_piece). Direct realisation, not the mod-7
proxy, because the proxy is wrong in both directions -- it cannot see a DERIVED
parallel (parallel thirds invert to octaves at the tenth) and over-rejects a TREATED
variable interval (a suspended sixth whose twelfth-derivative seventh resolves down).

This is the ONE measurement: `pair_export` stamps its result onto
GeneratedSubjectPair.invertible_at / inversion_shifts, and the DCP layer READS that
profile off the pair rather than re-certifying it. The invertibility MODES in
`invertibility.py` remain, as constraints for when a solve WANTS to force a
capability; the library's organising unit is this measured profile, not the mode.

Key is immaterial (transposition-invariant), so a pair is certified in its own
canonical `home_key` alone -- one representative per mode is exact.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants_piece import PAIR_GATE_HARD_KINDS
from common.domain import GeneratedSubjectPair

# The three inversion distances of classical double counterpoint, in diatonic
# STEPS: octave, tenth, twelfth. The engine counts distance in steps (7/9/11);
# the pair/manifest report the interval NAME (8/10/12 = steps + 1, counted
# inclusively). This module is the single source of both.
DCP_DISTANCES: tuple[int, ...] = (7, 9, 11)
INTERVAL_NUMBER: dict[int, int] = {7: 8, 9: 10, 11: 12}

# The hard faults an inversion is judged on: the shared DCP pair gate (PAIR_GATE_HARD_KINDS)
# -- the two-voice piece error standard PLUS the unconditional unprepared_dissonance
# invertibility needs. Aligned to the piece standard (2026-08-21, was the narrow parallels +
# unprepared pair) so an exposed 2nd over a sustain is caught here too, and shared with
# subject_dcp_statement_gate via common (no longer hand-copied: the constant lives in common,
# which counterpoint already imports, design S8).

# Realisation anchors for the synthetic derivative (subject lower, CS lifted above
# it). Seated LOW (subject octave 3, CS octave 2) so the CS -- lifted up to ~2.5
# octaves -- stays under the MIDI-127 realiser assert; only the anchor DIFFERENCE
# reaches exchange_shift, so the seat is verdict-neutral (classes are register-
# invariant). The derivative is an abstract combination, not a line, so both voices
# are declared unbounded to suppress spurious range faults (not a DCP fault kind).
_SUBJECT_ANCHOR_OCT: int = 3
_CS_ANCHOR_OCT: int = 2
_UNBOUNDED_RANGE: dict[int, tuple[int, int]] = {0: (0, 127), 1: (0, 127)}


@dataclass(frozen=True)
class InvertibilityProfile:
    """The measured capability of one pair: the certified inversion INTERVALS
    (8/10/12) and, per certified interval, the diatonic exchange shift that seats
    the CS above the subject to realise the voice exchange. Octave-invertibility
    is one measured capability among three, never a requirement (settled
    2026-08-19); a pair may be tenth+twelfth-invertible and not octave-invertible."""
    distances: tuple[int, ...]            # interval numbers, ascending
    shift_by_distance: dict[int, int]     # interval number -> diatonic exchange shift


def _line_positions(*, degrees: list[int], pitch_levels: list[int], anchor_oct: int) -> list[int]:
    """Absolute diatonic positions exactly as realise_statement_voices seats them:
    base = anchor*7 + (degrees[0]-1), then the voice's own contour."""
    base: int = anchor_oct * 7 + (degrees[0] - 1)
    return [base + pl - pitch_levels[0] for pl in pitch_levels]


def exchange_shift(
    *, subject_degrees: list[int], subject_pitch_levels: list[int],
    cs_degrees: list[int], cs_pitch_levels: list[int], distance: int,
) -> int:
    """The diatonic shift (distance + whole octaves) that places the CS strictly
    above the subject everywhere, so the derivative is a genuine voice exchange
    with derived classes (distance - m) mod 7."""
    assert distance in DCP_DISTANCES, (
        f"distance must be one of {DCP_DISTANCES} (diatonic steps), got {distance}"
    )
    subj_pos: list[int] = _line_positions(
        degrees=subject_degrees, pitch_levels=subject_pitch_levels, anchor_oct=_SUBJECT_ANCHOR_OCT)
    cs_pos: list[int] = _line_positions(
        degrees=cs_degrees, pitch_levels=cs_pitch_levels, anchor_oct=_CS_ANCHOR_OCT)
    clearance: int = max(subj_pos) - min(cs_pos) + 1
    deficit: int = clearance - distance
    octaves_up: int = (deficit + 6) // 7 if deficit > 0 else 0
    return distance + 7 * octaves_up


def _derived_faults(*, pair: GeneratedSubjectPair, distance: int, shift: int) -> list:
    """Hard faults (parallel perfects, unprepared dissonances) in the derivative
    combination at *distance*, realised and judged by the pair gate's authorities
    in the pair's own canonical key (invertibility is transposition-invariant)."""
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    cs_degrees: list[int] = list(pair.cs1_degrees)
    base: int = _CS_ANCHOR_OCT * 7 + (cs_degrees[0] - 1) + shift
    shifted_degrees: list[int] = [((d - 1 + shift) % 7) + 1 for d in cs_degrees]
    assert (base % 7) + 1 == shifted_degrees[0], (  # lawcheck: L028 diatonic-degree wrap (an identity), not a period clock
        f"anchor arithmetic drifted: base {base} implies opening degree "
        f"{(base % 7) + 1}, shifted degrees open on {shifted_degrees[0]}"
    )
    durs: list[Fraction] = list(pair.cs1_durations)
    notes = realise_statement_voices(
        voices=[
            (shifted_degrees, durs, list(pair.cs1_pitch_levels), base // 7),
            (list(pair.subject_degrees), list(pair.subject_durations),
             list(pair.subject_pitch_levels), _SUBJECT_ANCHOR_OCT),
        ],
        key=pair.home_key, metre=pair.metre,
    )
    return [f for f in check_piece(notes=notes, metre=pair.metre, voice_ranges=_UNBOUNDED_RANGE)
            if f.kind in PAIR_GATE_HARD_KINDS]


def invertibility_profile(pair: GeneratedSubjectPair) -> InvertibilityProfile:
    """Certify the pair independently at each DCP distance and return the profile.
    A pure check on the pair's concrete pitches -- no re-solve. `pair.home_key` is
    the canonical spelling context (C / Cm); the verdict is key-invariant."""
    distances: list[int] = []
    shifts: dict[int, int] = {}
    for step in DCP_DISTANCES:
        shift: int = exchange_shift(
            subject_degrees=list(pair.subject_degrees),
            subject_pitch_levels=list(pair.subject_pitch_levels),
            cs_degrees=list(pair.cs1_degrees),
            cs_pitch_levels=list(pair.cs1_pitch_levels), distance=step,
        )
        if not _derived_faults(pair=pair, distance=step, shift=shift):
            distances.append(INTERVAL_NUMBER[step])
            shifts[INTERVAL_NUMBER[step]] = shift
    return InvertibilityProfile(distances=tuple(distances), shift_by_distance=shifts)
