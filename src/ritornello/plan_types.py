"""Frozen plan types for the ritornello Form (docs/Tier3_Design/bwv1054_genre.md).

The planner (program.py) draws every seed-varying choice and freezes it into
these records (A005); the renderers are pure functions of them. A Segment's
harmony is a contiguous chord list in its local key -- grid_builder turns it
into HarmonicSlots; the renderers re-read the same chords through the grid.
The segment-kind set is no longer a hard-coded closed tuple: program.yaml's
entries are validated at load against the skeleton recipes and bar programs
(program_validate.py) -- a kind exists exactly when it has both.
"""

from dataclasses import dataclass, field
from fractions import Fraction

# Chord qualities the harmonic skeleton may declare. Sharp-side only by
# construction (bwv1054_genre.md S6): dom7/dim7 members raise diatonic
# naturals; nothing here can express a flat-side chromatic.
CHORD_QUALITIES: frozenset[str] = frozenset({"maj", "min", "dom7", "dim7"})


@dataclass(frozen=True)
class Chord:
    """One harmonic-skeleton entry: a chord on a (possibly raised) root degree
    of the segment's local key, lasting `span` whole notes."""

    degree: int          # 1-based root degree in the segment's local key
    quality: str         # element of CHORD_QUALITIES
    span: Fraction       # duration in whole notes (Fraction(1,2) = half bar)
    raised_root: bool = False  # root is the raised form of `degree` (dim7 use)

    def __post_init__(self) -> None:
        assert self.quality in CHORD_QUALITIES, (
            f"Chord.quality {self.quality!r} not in {sorted(CHORD_QUALITIES)}; "
            f"fix the skeleton fragment"
        )
        assert 1 <= self.degree <= 7, f"Chord.degree {self.degree} outside [1, 7]"
        assert self.span > 0, f"Chord.span must be positive, got {self.span}"


@dataclass(frozen=True)
class ProgramFit:
    """The fitted stretchable-length draw: (field, value) pairs in the program
    table's declared order (the draw AND walk order, data/ritornello/
    program.yaml), plus the rung-step choice. Field names are dialect data."""

    values: tuple[tuple[str, int], ...]
    rung_step: int


def fit_value(*, fit: ProgramFit, name: str) -> int:
    matches: list[int] = [v for f, v in fit.values if f == name]
    assert matches, (
        f"program fit has no field {name!r}; known: "
        f"{[f for f, _ in fit.values]} -- fix the $-reference in "
        f"data/ritornello/program.yaml"
    )
    return matches[0]


@dataclass(frozen=True)
class SegmentParams:
    """Seed-drawn per-segment choices, drawn in the planner (A005). One shared
    record with per-kind relevance keeps the segment type closed; irrelevant
    fields hold their defaults."""

    echo_count: int = 0        # Epilog P-echo insertions (0-2)
    legs: int = 3              # sequence legs for the segment's motion module
    rung_step: int = -1        # head-chain rung step in degrees (-1 = down a 2nd,
                               # -4 = down a 5th; bwv1054_grammar.md S5)
    plateau_bars: int = 4      # E2 annexation plateau length (3-4)
    cell_variant: int = 0      # which in-class contour variant a cell renders
    cascade_slot: int = 1      # where R5's inserted cascade sits in its Epilog
    peak_degree: int = 1       # summit scale degree (tonic), capped to compass
    scalar_bias: bool = False  # the Idiom axis: scalar episode-travel bias
                               # (broken_chord = False, the arpeggiated default)


@dataclass(frozen=True)
class Segment:
    """One planned segment: placement, key, harmonic skeleton, choices."""

    kind: str                  # program.yaml segment kind (R1..B7)
    recipe: str                # skeleton recipe = bar-program key (resolved)
    start_bar: int             # 1-based
    bars: int
    local_key: str             # key string ("G", "Em") the skeleton is read in
    harmony: tuple[Chord, ...]  # contiguous; spans sum to bars * bar_length
    params: SegmentParams = field(default_factory=SegmentParams)

    def __post_init__(self) -> None:
        assert self.kind and self.recipe, (
            f"Segment needs a kind and a recipe, got kind={self.kind!r} "
            f"recipe={self.recipe!r}; fix program.yaml"
        )
        assert self.bars >= 1, f"Segment {self.kind}: bars must be >= 1"


@dataclass(frozen=True)
class RitornelloPlan:
    """The whole movement: part A segments, part B segments, and the da capo
    replay window. A-prime is an exact plan replay of the A segments shifted to
    `dacapo_start_bar` (bwv1054_genre.md S4): the same frozen Segments are
    re-rendered at the offset -- composition-level return, not a MIDI copy."""

    home_key: str
    a_segments: tuple[Segment, ...]   # R1..R5, bars 1..a_bars
    b_segments: tuple[Segment, ...]   # B1..B7
    dacapo_start_bar: int             # 1-based bar where A-prime begins
    total_bars: int                   # includes the engine-rendered final close
