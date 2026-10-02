"""The hull-blend vocabulary: four frozen dataclasses and the corpus-stamp check (S6.2).

A hull artefact is NOT a distribution. It is the matrix of per-movement parameter VECTORS,
because a convex blend of whole vectors (R4e) needs the vectors. The register frame builds
one from its own artefact (planner.register_frame_axes), and close_shape, genre_length and
the quality, peer and register loaders read the stamp. The per-slice planner-axis artefact
this vocabulary was first written for was refused 2026-09-15, and its parser deleted
(planner_authority_rejected.md S9).

**This module imports nothing else from this package, and that is the point** (S6.2a).
Types are vocabulary and belong at the bottom of a package. A module that imports nothing
from its own package cannot participate in a cycle at all.
"""
from dataclasses import dataclass

_SCHEMAS: frozenset[str] = frozenset({"legacy", "canonical"})
_CORPUS_KEYS: frozenset[str] = frozenset({"schema", "db_label", "derivations"})


@dataclass(frozen=True)
class AxisDecl:
    """One mined axis: its type-class, how a piece's value is drawn, and its condition."""

    name:      str      # matches a position in every MovementRow.vector
    kind:      str      # "scalar" | "probability" | "distribution" | "curve"
    draw:      str      # "blend" | "quantile" | "fixed"
    condition: str      # "" (unconditioned) | "metre"
    lo:        float    # the mined minimum, the clamp floor
    hi:        float    # the mined maximum, the clamp ceiling


@dataclass(frozen=True)
class MovementRow:
    """One movement's whole parameter vector -- the unit R5 forbids drawing from alone."""

    movement_id: int | None             # tMovement.id, corpus-generation-scoped; None: a triple-keyed artefact (#0484)
    work:        str                    # the witness-group key (S6.7)
    metre:       tuple[int, int]        # the movement's own metre
    vector:      tuple[float, ...]      # one value per PlannerAxes.axes entry, same order


@dataclass(frozen=True)
class CorpusStampFields:
    """The corpus stamp as this package reads it: three fields, checked structurally.

    Deliberately NOT analysis.io.corpus_provenance.CorpusStamp -- A009 points imports one
    way and src/axis_draw/ is planner-layer, so it may not import the corpus-reading
    harness. The deep validation (and the live-corpus comparison) belong to the mine in
    tools/, which is outside src/ and may import anything.
    """

    schema:      str                  # "legacy" | "canonical"
    db_label:    str                  # the DB basename, never its path
    derivations: tuple[str, ...]      # "pass@version@ran_at"; non-empty when canonical

    def __post_init__(self) -> None:
        assert self.schema in _SCHEMAS, f"corpus schema {self.schema!r} not in {sorted(_SCHEMAS)}"
        assert self.db_label, "corpus stamp carries no db_label"
        assert self.schema != "canonical" or self.derivations, (
            "a canonical stamp with no derivations records nothing; the artefact cannot be "
            "dated against a corpus generation")


def parse_corpus_stamp(*, raw: object, source: str) -> CorpusStampFields:
    """The stamp validated STRUCTURALLY: exactly three keys, checked here (A006/A009).

    Public and living beside its dataclass because several readers need the identical check --
    `close/close_shape`, `planner/genre_length`, and the quality, peer and register-frame
    loaders (A007). No existing mined-YAML loader validates a stamp at all, so a
    grammar stamped against a dead corpus generation loads silently today. The full
    `analysis.io.corpus_provenance.from_json` validation belongs to the mines in tools/,
    which sit outside src/ and may import the harness: the mine validates deeply on write,
    the loader validates shape on read.
    """
    assert isinstance(raw, dict), f"{source}: corpus stamp must be a mapping"
    assert set(raw) == _CORPUS_KEYS, (
        f"{source}: corpus stamp needs exactly {sorted(_CORPUS_KEYS)}, have {sorted(raw)}")
    derivations = raw["derivations"]
    assert isinstance(derivations, list) and derivations, (
        f"{source}: corpus.derivations must be a non-empty list")
    assert all(isinstance(d, str) and d for d in derivations), (
        f"{source}: corpus.derivations entries must be non-empty strings")
    return CorpusStampFields(schema=str(raw["schema"]), db_label=str(raw["db_label"]),
                             derivations=tuple(str(d) for d in derivations))


@dataclass(frozen=True)
class PlannerAxes:
    """One slice's axes and its per-movement matrix -- what the hull blend draws from."""

    slice_name: str
    population: int
    corpus:     CorpusStampFields
    axes:       tuple[AxisDecl, ...]
    movements:  tuple[MovementRow, ...]

    def column(self, *, name: str) -> int:
        """The index of axis *name* in every MovementRow.vector. Asserts it exists."""
        for i, decl in enumerate(self.axes):
            if decl.name == name:
                return i
        assert False, (
            f"{self.slice_name} declares no axis {name!r}; declared: "
            f"{[d.name for d in self.axes]}")
