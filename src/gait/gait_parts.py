"""The periodic gait's two PARTS (nvoice_parts.md S9.1 S54-S57, S10.6 items 134-136): the MELODY is the formation's
first part (the periodic Form plans no owner schedule, so no span names a lead part: items 35, 64) and the BASS its
foundation (item 62), each with its instrument (the scoring's row) and its root-anchor SEAT target, read part by part
from the gait's seat-target file (`SEAT_TARGETS`) resolved on the piece's formation. `render_model_body` resolves them
once per piece and hands the two parts to every `render_gait` span (item 48, "handed explicitly"); when a genre
declares `bass_drone`, `_drone_pitch` (from `build_spans`) reads the bass part through the same pure call on the same
scoring (item 135)."""

from dataclasses import dataclass

from common.domain import Instrument, Scoring
from common.domain_formation import Formation
from common.domain_seat_targets import SeatTargets
from common.seat_targets_load import piece_seat_targets
from register.span_frame import seat_target

# The gait's seat-target file (data/seat_targets/): a Form fact, named here because the periodic Form has no texture
# preset to name it and a genre/brief key would move every .brief and engraved header (design S10.6 item 134).
SEAT_TARGETS: str = "gait_2v"


@dataclass(frozen=True)
class GaitPart:
    """One part of the gait: its index in the formation's part order (= the voice, the track), its instrument, and
    its seat target (concert MIDI) -- the register base its chord roots are seated nearest."""
    part: int
    instrument: Instrument
    seat_midi: int


def gait_parts(*, scoring: Scoring) -> tuple[GaitPart, GaitPart]:
    """(melody, bass) on *scoring*'s formation. Refuses a scoring with no formation (score the piece from its
    formation binding, driver_scoring.scoring_from_formation) and a formation whose first part is its foundation
    (a one-part formation: the gait sets a melody over a bass, two parts)."""
    formation: Formation | None = scoring.formation
    assert formation is not None, (
        "the gait reads its melody and bass parts from the piece's formation, but this scoring carries none; score "
        "the piece from its formation binding (driver_scoring.scoring_from_formation)")
    melody_part: int = formation.first_in_order()
    bass_part: int = formation.foundation()
    assert melody_part != bass_part, (
        f"formation {formation.name!r}: its first part {melody_part} is its foundation, but the gait sets a melody "
        "over a bass, two parts (the melody the formation's first part, the bass its foundation), so the two must "
        "differ; seat a periodic Form on a formation whose foundation is not its first part")
    seats: SeatTargets = piece_seat_targets(name=SEAT_TARGETS, scoring=scoring)
    return (
        GaitPart(part=melody_part, instrument=scoring.assignments[melody_part],
                 seat_midi=seat_target(seats=seats, part=melody_part, above_runner=False)),
        GaitPart(part=bass_part, instrument=scoring.assignments[bass_part],
                 seat_midi=seat_target(seats=seats, part=bass_part, above_runner=False)),
    )
