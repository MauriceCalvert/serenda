"""The dissonance-artefact vocabulary: the closed set of names and the geometry that fixes them.

A non-chord tone is named by how it is ENTERED (by step, by leap, or by retaining the previous
pitch), how it is LEFT, and the DIRECTION of its departure. Crossing those exhausts the space,
so there is no residual branch and no confidence score -- every populated cell has a name. That
closure is the point: the corpus interpreter's residual branch is exactly what mislabelled
~2,000 held-tones-resolving-up as `passing` at confidence 0.2, because it had no cell for the
retardation.

Split from `artefact_detect` for M008. The vocabulary is what a reader consults to learn what
the system can name; the detector is how it decides. They change for different reasons -- a new
name is a new geometric cell here, while a detection rule is a question about the grid there.
"""

from common.constants import PIECE_STEP_MAX_SEMITONES

# The artefact names, ASCII-canonical (L026: code carries no glyphs).
ARTEFACT_SUSPENSION:   str = "suspension"
ARTEFACT_RETARDATION:  str = "retardation"
ARTEFACT_PASSING:      str = "passing"
ARTEFACT_NEIGHBOUR:    str = "neighbour"
ARTEFACT_APPOGGIATURA: str = "appoggiatura"
ARTEFACT_ESCAPE:       str = "escape"
ARTEFACT_ANTICIPATION: str = "anticipation"
ARTEFACT_PEDAL:        str = "pedal"
ARTEFACT_FREE:         str = "free"

ARTEFACT_KINDS: frozenset[str] = frozenset({
    ARTEFACT_SUSPENSION, ARTEFACT_RETARDATION, ARTEFACT_PASSING, ARTEFACT_NEIGHBOUR,
    ARTEFACT_APPOGGIATURA, ARTEFACT_ESCAPE, ARTEFACT_ANTICIPATION, ARTEFACT_PEDAL,
    ARTEFACT_FREE,
})

# The ways a tone is entered or left. RETAINED is the same sounding pitch again -- the
# articulation a suspension leans from and an anticipation lands on.
STEP_UP:   str = "step_up"
STEP_DOWN: str = "step_down"
LEAP_UP:   str = "leap_up"
LEAP_DOWN: str = "leap_down"
RETAINED:  str = "retained"

# The closed cross-product. The two retained-DEPARTURE cells are absent deliberately: they are
# decided before this table is consulted, because anticipation and pedal are not step geometry.
ARTEFACT_BY_CELL: dict[tuple[str, str], str] = {
    (RETAINED,  STEP_DOWN): ARTEFACT_SUSPENSION,
    (RETAINED,  STEP_UP):   ARTEFACT_RETARDATION,
    (RETAINED,  LEAP_UP):   ARTEFACT_FREE,
    (RETAINED,  LEAP_DOWN): ARTEFACT_FREE,
    (STEP_UP,   STEP_UP):   ARTEFACT_PASSING,
    (STEP_DOWN, STEP_DOWN): ARTEFACT_PASSING,
    (STEP_UP,   STEP_DOWN): ARTEFACT_NEIGHBOUR,
    (STEP_DOWN, STEP_UP):   ARTEFACT_NEIGHBOUR,
    (LEAP_UP,   STEP_UP):   ARTEFACT_APPOGGIATURA,
    (LEAP_UP,   STEP_DOWN): ARTEFACT_APPOGGIATURA,
    (LEAP_DOWN, STEP_UP):   ARTEFACT_APPOGGIATURA,
    (LEAP_DOWN, STEP_DOWN): ARTEFACT_APPOGGIATURA,
    (STEP_UP,   LEAP_UP):   ARTEFACT_ESCAPE,
    (STEP_UP,   LEAP_DOWN): ARTEFACT_ESCAPE,
    (STEP_DOWN, LEAP_UP):   ARTEFACT_ESCAPE,
    (STEP_DOWN, LEAP_DOWN): ARTEFACT_ESCAPE,
    (LEAP_UP,   LEAP_UP):   ARTEFACT_FREE,
    (LEAP_UP,   LEAP_DOWN): ARTEFACT_FREE,
    (LEAP_DOWN, LEAP_UP):   ARTEFACT_FREE,
    (LEAP_DOWN, LEAP_DOWN): ARTEFACT_FREE,
}


def motion(semitones: int) -> str:
    """Which of the five motions a directed semitone interval is."""
    if semitones == 0:
        return RETAINED
    if 0 < semitones <= PIECE_STEP_MAX_SEMITONES:
        return STEP_UP
    if -PIECE_STEP_MAX_SEMITONES <= semitones < 0:
        return STEP_DOWN
    return LEAP_UP if semitones > 0 else LEAP_DOWN
