"""Direct certification of invertible double counterpoint at the octave,
tenth and twelfth for a generated subject pair.

For each inversion distance d (7 = octave, 9 = tenth, 11 = twelfth) the
countersubject is shifted UP by d plus whole octaves until it sits strictly
ABOVE the subject -- the voices genuinely exchange (a bare +7 diatonic steps
is +12 semitones, which leaves every interval class untouched and certifies
nothing). Because the extra octaves are whole, the derived interval class at
every common offset is exactly Taneyev's (d - m) mod 7, and the derivative
combination is realised through the SAME realiser the pair gate uses
(theory.harmony.realise_statement_voices) and judged by the SAME authority
(checker.piece_checker.check_piece), keeping the octave-invariant hard kinds
the statement gate rejects on, in one key per journey mode (_pair_gate_keys).

Direct realisation, not the mod-7 safe-interval proxy, because the proxy is
wrong in both directions: it cannot see a DERIVED parallel (parallel thirds
invert to parallel octaves at the tenth), and it over-rejects a TREATED
variable interval (a suspended sixth whose twelfth-derivative seventh
resolves down by step is legitimate practice, and check_piece's R015
treatment test admits it).
"""
import dataclasses
import logging
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_dcp_statement_gate import (
    _PAIR_GATE_HARD_KINDS,
    _pair_gate_keys,
)

_logger: logging.Logger = logging.getLogger(__name__)

# The three inversion distances of classical double counterpoint, in diatonic
# steps: octave, tenth, twelfth (VALID_INVERSION_STEPS is the same set; listed
# here in certification order).
DCP_DISTANCES: tuple[int, ...] = (7, 9, 11)

# The engine counts inversion distance in diatonic STEPS (7/9/11); catalogue and
# manifest report the INTERVAL NAME (8/10/12, = steps + 1 counted inclusively).
INTERVAL_NUMBER: dict[int, int] = {7: 8, 9: 10, 11: 12}

# Realisation anchors for the synthetic derivative (subject lower, CS lifted
# above it by exchange_shift). One octave apart like the pair gate, but seated
# LOW (subject octave 3, CS octave 2) so that CS -- lifted by up to ~2.5
# octaves -- stays well under the MIDI-127 realiser assert. Only the anchor
# DIFFERENCE reaches exchange_shift (a clearance), so the low seat is
# verdict-neutral; interval classes (what the parallel/dissonance checks read)
# are register-invariant.
_SUBJECT_ANCHOR_OCT: int = 3
_CS_ANCHOR_OCT: int = 2

# The derivative is an abstract interval combination, not a line for any
# instrument, so check_piece's per-voice compass does not apply: declare both
# voices unbounded (full MIDI) to suppress spurious range faults (which are not
# a DCP fault kind anyway -- see _PAIR_GATE_HARD_KINDS -- but would otherwise
# flood the sweep log at INFO, one per out-of-compass note).
_UNBOUNDED_RANGE: dict[int, tuple[int, int]] = {0: (0, 127), 1: (0, 127)}


@dataclasses.dataclass(frozen=True)
class DcpCertification:
    """Fault count AND exchange shift per inversion distance, summed over the
    gate keys.

    The shift (exchange_shift) is the diatonic displacement -- the distance plus
    the minimal whole octaves -- that lifts the CS above the subject, seated a
    canonical octave below, into a genuine voice exchange. It is the concrete
    transposition a deployment layer applies to realise the inversion at that
    distance; adding further whole octaves (+/-7 diatonic steps) preserves the
    interval classes, so the deployment layer is free to re-seat for register.
    A shift is recorded for every distance, but is only usable where the pair is
    actually certified (fault count 0)."""
    faults_by_distance: tuple[tuple[int, int], ...]
    shift_by_distance: tuple[tuple[int, int], ...]

    @property
    def clean(self) -> bool:
        return all(n == 0 for _, n in self.faults_by_distance)

    @property
    def certified_distances(self) -> tuple[int, ...]:
        return tuple(d for d, n in self.faults_by_distance if n == 0)

    def shift_at(self, distance: int) -> int:
        """The exchange shift (diatonic steps) recorded for *distance*."""
        shifts: dict[int, int] = dict(self.shift_by_distance)
        assert distance in shifts, (
            f"no exchange shift recorded for distance {distance}; recorded "
            f"distances: {sorted(shifts)}"
        )
        return shifts[distance]


def _line_positions(
    *, degrees: list[int], pitch_levels: list[int], anchor_oct: int,
) -> list[int]:
    """Absolute diatonic positions exactly as realise_statement_voices seats
    them: base = anchor*7 + (degrees[0]-1), then the voice's own contour."""
    base: int = anchor_oct * 7 + (degrees[0] - 1)
    return [base + pl - pitch_levels[0] for pl in pitch_levels]


def exchange_shift(
    *,
    subject_degrees: list[int],
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_pitch_levels: list[int],
    distance: int,
) -> int:
    """The diatonic shift (distance + whole octaves) that places the CS
    strictly above the subject everywhere, so the derivative is a genuine
    voice exchange with derived classes (distance - m) mod 7."""
    assert distance in DCP_DISTANCES, (
        f"distance must be one of {DCP_DISTANCES} (diatonic steps), got "
        f"{distance}; pass 7, 9 or 11"
    )
    subj_pos: list[int] = _line_positions(
        degrees=subject_degrees, pitch_levels=subject_pitch_levels,
        anchor_oct=_SUBJECT_ANCHOR_OCT,
    )
    cs_pos: list[int] = _line_positions(
        degrees=cs_degrees, pitch_levels=cs_pitch_levels,
        anchor_oct=_CS_ANCHOR_OCT,
    )
    clearance: int = max(subj_pos) - min(cs_pos) + 1
    deficit: int = clearance - distance
    octaves_up: int = (deficit + 6) // 7 if deficit > 0 else 0
    return distance + 7 * octaves_up


def derived_statement_faults(
    *,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    cs_pitch_levels: list[int],
    distance: int,
    key: str,
    metre: tuple[int, int],
) -> list:
    """Hard faults (parallel perfects, unprepared dissonances) in the
    derivative combination at *distance*, realised and judged by the pair
    gate's own authorities."""
    from checker.piece_checker import check_piece
    from theory.harmony import realise_statement_voices
    shift: int = exchange_shift(
        subject_degrees=subject_degrees, subject_pitch_levels=subject_pitch_levels,
        cs_degrees=cs_degrees, cs_pitch_levels=cs_pitch_levels, distance=distance,
    )
    base: int = _CS_ANCHOR_OCT * 7 + (cs_degrees[0] - 1) + shift
    shifted_degrees: list[int] = [((d - 1 + shift) % 7) + 1 for d in cs_degrees]
    assert (base % 7) + 1 == shifted_degrees[0], (
        f"anchor arithmetic drifted: base position {base} implies opening "
        f"degree {(base % 7) + 1}, shifted degrees open on {shifted_degrees[0]}"
    )
    notes = realise_statement_voices(
        voices=[
            (shifted_degrees, list(cs_durations), list(cs_pitch_levels), base // 7),
            (list(subject_degrees), list(subject_durations),
             list(subject_pitch_levels), _SUBJECT_ANCHOR_OCT),
        ],
        key=key,
        metre=metre,
    )
    return [f for f in check_piece(
                notes=notes, metre=metre, voice_ranges=_UNBOUNDED_RANGE)
            if f.kind in _PAIR_GATE_HARD_KINDS]


def certify_pair_dcp(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief,
) -> DcpCertification:
    """Certify the pair's invertibility at every DCP distance, judged in one
    representative key per journey mode exactly like the pair gate."""
    counts: list[tuple[int, int]] = []
    shifts: list[tuple[int, int]] = []
    for distance in DCP_DISTANCES:
        # The exchange shift is key-independent (pure diatonic geometry of the
        # two lines), so it is computed once per distance here; it is the SAME
        # value derived_statement_faults re-derives internally to realise the
        # combination, kept now so the catalogue can export it.
        shifts.append((distance, exchange_shift(
            subject_degrees=pair.subject_degrees,
            subject_pitch_levels=pair.subject_pitch_levels,
            cs_degrees=pair.cs1_degrees,
            cs_pitch_levels=pair.cs1_pitch_levels,
            distance=distance,
        )))
        n_faults: int = 0
        for key in _pair_gate_keys(brief=brief):
            n_faults += len(derived_statement_faults(
                subject_degrees=pair.subject_degrees,
                subject_durations=list(pair.subject_durations),
                subject_pitch_levels=pair.subject_pitch_levels,
                cs_degrees=pair.cs1_degrees,
                cs_durations=list(pair.cs1_durations),
                cs_pitch_levels=pair.cs1_pitch_levels,
                distance=distance, key=key, metre=pair.metre,
            ))
        counts.append((distance, n_faults))
    return DcpCertification(
        faults_by_distance=tuple(counts), shift_by_distance=tuple(shifts),
    )
