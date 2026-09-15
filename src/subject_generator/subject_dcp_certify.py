"""The DCP invertibility verdict, READ off a pair's stamped profile.

Invertibility is measured ONCE, at the source, when the solved pair is finalised
(counterpoint.certify + counterpoint.pair_export stamp `invertible_at` /
`inversion_shifts` onto the GeneratedSubjectPair). This module no longer re-certifies:
`DcpCertification.from_pair` reads that stamped profile back into the step-based verdict
carrier the DCP layer ranks and reports on (settled 2026-08-19 -- unify to one source,
retire the duplicate re-measure). The interval geometry and the realised check now live
in `counterpoint.certify`; `DCP_DISTANCES` / `INTERVAL_NUMBER` are re-exported here so
existing importers (subject_dcp_entry, subject_dcp_report_survivor) resolve unchanged.
"""
import dataclasses

from common.domain import GeneratedSubjectPair
from counterpoint.certify import DCP_DISTANCES, INTERVAL_NUMBER  # noqa: F401  (re-exported)

# Interval number (8/10/12) -> diatonic step distance (7/9/11): the inverse of
# INTERVAL_NUMBER, to read a pair's interval-named profile back into step space.
_STEP_OF: dict[int, int] = {v: k for k, v in INTERVAL_NUMBER.items()}
# The octave in diatonic steps: DCP_DISTANCES runs octave, tenth, twelfth.
_OCTAVE: int = DCP_DISTANCES[0]


@dataclasses.dataclass(frozen=True)
class DcpCertification:
    """Fault count AND exchange shift per inversion distance (diatonic steps).

    A read-side view over a pair's stamped invertibility profile: `certified_distances`
    are the steps the pair inverts cleanly at, `shift_at` gives the diatonic exchange
    shift for a certified distance (the concrete transposition a deployment layer applies
    to realise the inversion; adding whole octaves preserves the interval classes)."""
    faults_by_distance: tuple[tuple[int, int], ...]
    shift_by_distance: tuple[tuple[int, int], ...]

    @property
    def clean(self) -> bool:
        return all(n == 0 for _, n in self.faults_by_distance)

    @property
    def certified_distances(self) -> tuple[int, ...]:
        return tuple(d for d, n in self.faults_by_distance if n == 0)

    def shift_at(self, distance: int) -> int:
        """The exchange shift (diatonic steps) recorded for a CERTIFIED *distance*."""
        shifts: dict[int, int] = dict(self.shift_by_distance)
        assert distance in shifts, (
            f"no exchange shift recorded for distance {distance}; recorded "
            f"distances: {sorted(shifts)}"
        )
        return shifts[distance]

    def admits(self, *, invertible: bool) -> bool:
        """Does the pair invert where its frame needs it to? An INVERTIBLE frame keeps a pair invertible
        at AT LEAST ONE of the octave/tenth/twelfth (the OR criterion, operator ruling 2026-07-20). A LINE
        frame (`invertible: false`, sg_engaging_subjects_solution.md 4.6) keeps a pair invertible at the
        OCTAVE, whatever else it certifies: the imitative exposition sounds the countersubject above the
        answer."""
        certified: tuple[int, ...] = self.certified_distances
        return bool(certified) if invertible else _OCTAVE in certified

    @classmethod
    def from_pair(cls, pair: GeneratedSubjectPair) -> "DcpCertification":
        """Read the pair's stamped `invertible_at` / `inversion_shifts` (interval
        numbers) into the step-based verdict. A pure relabel -- no realisation, no
        check: the invertibility was measured once at pair export."""
        certified: set[int] = {_STEP_OF[i] for i in pair.invertible_at}
        shifts: dict[int, int] = {_STEP_OF[i]: s for i, s in pair.inversion_shifts}
        assert certified == set(shifts), (
            f"pair certifies at {sorted(pair.invertible_at)} but carries shifts for "
            f"{sorted(INTERVAL_NUMBER[d] for d in shifts)} -- every certified distance "
            f"needs its exchange shift (stamp both in pair_export)"
        )
        return cls(
            faults_by_distance=tuple((d, 0 if d in certified else 1) for d in DCP_DISTANCES),
            shift_by_distance=tuple(sorted(shifts.items())),
        )
