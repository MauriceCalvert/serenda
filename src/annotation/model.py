"""The annotation IR (docs/Tier3_Design/annotation.md S2, S5).

Six ontology layers are *simultaneous and overlapping* (ontology.md), so a
single merged lyric alphabet cannot carry two coincident labels. The IR keeps
them apart: **marks** are point events above a barline (boundaries -- Rhetorical
spans, Tonal modulations and cadences) and **spans** are voice-anchored ranges
(Thematic passage function, Textural treatment). Every text field is stored
ASCII-canonical (definitions.md S9); the sink upgrades accidentals to glyphs.
"""

from dataclasses import dataclass
from fractions import Fraction

# The six ontology layers (ontology.md). A channel per layer, never a merged
# alphabet: a boundary event and a span may co-incide at one bar.
LAYER_RHETORICAL: str = "rhetorical"
LAYER_TONAL:      str = "tonal"
LAYER_SCHEMATIC:  str = "schematic"
LAYER_METRIC:     str = "metric"
LAYER_THEMATIC:   str = "thematic"
LAYER_TEXTURAL:   str = "textural"

_LAYERS: frozenset[str] = frozenset({
    LAYER_RHETORICAL, LAYER_TONAL, LAYER_SCHEMATIC,
    LAYER_METRIC, LAYER_THEMATIC, LAYER_TEXTURAL,
})


@dataclass(frozen=True)
class ScoreLine:
    """One row of the scores dashboard (a diagnostic, never a gate)."""
    name:  str
    value: str   # already formatted: an integer count, else four decimals
    gloss: str


@dataclass(frozen=True)
class PlanHeader:
    """The plan header block (S4): what the piece was meant to be, plus the
    provenance and the scores dashboard. All values ASCII-canonical."""
    fields:       tuple[tuple[str, str], ...]   # (label, value) in header order
    key_areas:    tuple[tuple[int, str], ...]   # (bar, key) confirmed key areas
    tension_arc:  tuple[float, ...]             # one sample per region
    region_count: int
    provenance:   tuple[tuple[str, str], ...]   # (label, value)
    scores:       tuple[ScoreLine, ...]

    def __post_init__(self) -> None:
        assert self.fields, "PlanHeader.fields is empty -- the baseline must state every layer"
        assert self.region_count == len(self.tension_arc), (
            f"tension_arc has {len(self.tension_arc)} samples but region_count "
            f"is {self.region_count}; one sample per region (S4)"
        )


@dataclass(frozen=True)
class Mark:
    """A point event above the barline (a rehearsal mark): a boundary."""
    bar:   int
    layer: str
    text:  str   # ASCII-canonical; the sink upgrades accidentals to glyphs

    def __post_init__(self) -> None:
        assert self.bar >= 1, f"Mark bar {self.bar} is not 1-based"
        assert self.layer in _LAYERS, f"Mark layer {self.layer!r} not in {sorted(_LAYERS)}"
        assert self.text, "Mark carries empty text"


@dataclass(frozen=True)
class Span:
    """A voice-anchored range (a lyric line): a role or treatment."""
    voice:     int
    start_bar: int
    end_bar:   int
    layer:     str
    text:      str

    def __post_init__(self) -> None:
        assert self.voice >= 0, f"Span voice {self.voice} is not 0-based"
        assert 1 <= self.start_bar <= self.end_bar, (
            f"Span bars [{self.start_bar}, {self.end_bar}] are not a 1-based range"
        )
        assert self.layer in _LAYERS, f"Span layer {self.layer!r} not in {sorted(_LAYERS)}"
        assert self.text, "Span carries empty text"


@dataclass(frozen=True)
class Band:
    """A PIECE-anchored labelled range -- the THIRD annotation shape (S5a).

    A `Mark` is a point at a barline and a `Span` is voice-anchored; the tonal
    journey and the harmonic grid are neither. A key area has EXTENT (a `Mod`
    mark states only where it changes, never how long it holds), and a chord
    slot may be shorter than a bar and belongs to no single voice. So a band
    carries the grid's own window in whole-note units rather than a bar index --
    the same coordinates `HarmonicSlot` uses, never re-derived from bars."""
    start: Fraction   # absolute onset, whole-note units (HarmonicSlot.start)
    end:   Fraction   # exclusive
    text:  str        # ASCII-canonical; the sink upgrades accidentals to glyphs

    def __post_init__(self) -> None:
        assert self.start >= 0, f"Band starts at {self.start}, before the piece"
        assert self.start < self.end, f"Band [{self.start}, {self.end}) is empty"
        assert self.text, "Band carries empty text"


@dataclass(frozen=True)
class Artefact:
    """A VOICE-anchored, ONSET-precise label -- the FOURTH annotation shape (S5b).

    A `Span` is voice-anchored but bar-granular; a `Band` is onset-precise but belongs to no
    voice. A dissonance artefact is both at once: it names ONE note in ONE voice, and a bar
    carrying three of them would print all three labels under its downbeat if the shape were
    bar-granular. It is deliberately NOT a `Span` with a narrow bar range for that reason.

    Artefacts are OBSERVED, not planned: the detector reads them off the realised notes against
    the harmonic grid, so this channel reports what the engine did, never what it intended."""
    voice: int
    start: Fraction   # absolute onset, whole-note units (the coordinates HarmonicSlot uses)
    end:   Fraction   # exclusive -- the labelled note's own end
    text:  str        # ASCII-canonical artefact name

    def __post_init__(self) -> None:
        assert self.voice >= 0, f"Artefact voice {self.voice} is not 0-based"
        assert self.start >= 0, f"Artefact starts at {self.start}, before the piece"
        assert self.start < self.end, f"Artefact [{self.start}, {self.end}) is empty"
        assert self.text, "Artefact carries empty text"


@dataclass(frozen=True)
class Annotation:
    """The whole annotation: the header plus the running views."""
    header:   PlanHeader
    marks:    tuple[Mark, ...]        # sorted by (bar, layer)
    spans:    tuple[Span, ...]        # sorted by (voice, start_bar, layer)
    # The two piece-anchored band lines (S5a), ascending and gap-free. Defaulted
    # so an annotation built without a grid (a fixture) stays constructible; the
    # real builder always fills both.
    keys:     tuple[Band, ...] = ()   # the tonal journey, one band per key area
    chords:   tuple[Band, ...] = ()   # the harmonic grid, one band per slot
    # The observed dissonance artefacts, ascending by (start, voice). Defaulted empty so an
    # annotation built without a detector pass stays constructible and prints clean urtext.
    artefacts: tuple[Artefact, ...] = ()
