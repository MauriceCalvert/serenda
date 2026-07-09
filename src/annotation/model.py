"""The annotation IR (docs/Tier3_Design/annotation.md S2, S5).

Six ontology layers are *simultaneous and overlapping* (ontology.md), so a
single merged lyric alphabet cannot carry two coincident labels. The IR keeps
them apart: **marks** are point events above a barline (boundaries -- Rhetorical
sections, Tonal modulations and cadences), **spans** are voice-anchored ranges
(Thematic passage function, Textural treatment), and the **timeline** is the
same data merged in reading order for the operator. Every text field is stored
ASCII-canonical (definitions.md S6); the sink upgrades accidentals to glyphs.
"""

from dataclasses import dataclass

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
class TimelineRow:
    """One reading-order row of the operator timeline (S8): a bar and the
    change-cells that land on it, all layers merged."""
    bar:   int
    cells: tuple[str, ...]

    def __post_init__(self) -> None:
        assert self.bar >= 1, f"TimelineRow bar {self.bar} is not 1-based"
        assert self.cells, f"TimelineRow at bar {self.bar} has no cells"


@dataclass(frozen=True)
class Annotation:
    """The whole annotation: the header plus the three running views."""
    header:   PlanHeader
    marks:    tuple[Mark, ...]        # sorted by (bar, layer)
    spans:    tuple[Span, ...]        # sorted by (voice, start_bar, layer)
    timeline: tuple[TimelineRow, ...] # sorted by bar
