# Degree convention: 1-based. Duration convention: whole-note units.

"""The canon DOMAIN -- the derivation a canon IS, as frozen data on the brief.

Two models live here, side by side through the staged migration
(`docs/Tier3_Design/canon_engine.md` section 11):

  * `CanonLock` -- the shipped 2-voice octave lock (finding #0136):
    comes(t) == dux(t - distance) + interval, EVERYWHERE. Kept unchanged until the
    general engine has been auditioned against it, then deleted at the design's
    deletion gate.
  * the general model (`CanonSpec` and its parts) -- a canon as generator lines,
    image voices (each an affine `TransportMap` of a generator), cantus and free
    voices, over a `TimeStructure` and a key plan. Every named canon type is a row
    of this data; the engine branches on no type name (M009/M010).

A domain type may not depend on the machinery that reads it (A009): validation that
needs a generator YAML, a metre or a consort lives in `canon.canon_spec`. The
invariants asserted here are the ones a value is nonsense without -- structural
self-consistency, no external fact. All fields are hashable (Fraction, int, bool,
str, tuple), so `CanonSpec` rides the frozen `ResolvedBrief` (A009).
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants_canon import CANON_CELL_FAMILIES

_DEGREES_PER_OCTAVE = 7

# The cell families a span may prefer (design section 8): a slice of the subject's HEAD, of its
# TAIL, or of a countersubject. The vocabulary classifies every cell into exactly one.
CELL_FAMILIES: frozenset[str] = frozenset({"head", "tail", "cs"})


@dataclass(frozen=True)
class CanonLock:
    """The shipped dux/comes lock: comes(t) == dux(t - distance_bars) +
    interval_semitones, EVERYWHERE. Frozen (hashable) so it rides the frozen
    ResolvedBrief."""

    distance_bars: int
    interval_semitones: int


@dataclass(frozen=True)
class TransportMap:
    """An affine map on (time, diatonic staff position): the derivation ONE image
    voice is of its generator. Time in whole-note units, level in diatonic steps."""

    delay: Fraction            # >= 0, whole-note units
    scale: Fraction            # > 0
    reverse: bool
    level: int                 # diatonic steps (7 per octave)
    inversion: bool
    axis: int                  # 1-based degree the inversion mirrors about; 1 when not inverted
    mode: str                  # "tonal" | "real"

    def __post_init__(self) -> None:
        assert self.delay >= 0, f"TransportMap.delay must be >= 0 whole notes, got {self.delay}"
        assert self.scale > 0, f"TransportMap.scale must be > 0, got {self.scale}"
        assert self.mode in ("tonal", "real"), (
            f"TransportMap.mode must be 'tonal' or 'real', got {self.mode!r}"
        )
        assert 1 <= self.axis <= _DEGREES_PER_OCTAVE, (
            f"TransportMap.axis must be a 1-based degree in 1..{_DEGREES_PER_OCTAVE}, "
            f"got {self.axis}"
        )


@dataclass(frozen=True)
class GeneratorSpec:
    """A generator line: composed subject material, or a given cantus firmus."""

    id: str
    material: str              # "subject" | "cantus"
    cantus: str | None         # data/cantus/<stem>.yaml, required iff material == "cantus"
    span: str                  # "body" | "cycle"

    def __post_init__(self) -> None:
        assert self.material in ("subject", "cantus"), (
            f"GeneratorSpec.material must be 'subject' or 'cantus', got {self.material!r}"
        )
        assert (self.cantus is None) == (self.material != "cantus"), (
            f"generator {self.id!r}: `cantus` is required iff material is 'cantus', "
            f"got material={self.material!r} cantus={self.cantus!r}"
        )
        assert self.span in ("body", "cycle"), (
            f"GeneratorSpec.span must be 'body' or 'cycle', got {self.span!r}"
        )


@dataclass(frozen=True)
class VoiceSpec:
    """One voice: an `image` of a generator under a `TransportMap`, or a `free`
    voice composed last against everything fixed."""

    voice: int
    kind: str                  # "image" | "free"
    source: str | None         # generator id, required iff kind == "image"
    map: TransportMap | None   # required iff kind == "image"
    rhythm: str | None         # free voices only: a mined rhythm family stem

    def __post_init__(self) -> None:
        assert self.kind in ("image", "free"), (
            f"VoiceSpec.kind must be 'image' or 'free', got {self.kind!r}"
        )
        image = self.kind == "image"
        assert (self.source is not None) == image and (self.map is not None) == image, (
            f"voice {self.voice}: an image needs `source` and `map`, a free voice neither; "
            f"got kind={self.kind!r} source={self.source!r} map={self.map!r}"
        )


@dataclass(frozen=True)
class TimeStructure:
    """The body's time shape: finite (`open`), circular (`periodic`) or spiralling
    (`spiral`, per tonos). `sections` splits an `open` body for the midpoint exchange.
    `body_cycles` sets the strict body's LENGTH in image-lag multiples (body_bars = the
    widest lag x body_cycles) -- a feasibility ratio, not the periodic `cycles` (turn count):
    a per-preset knob so the non-octave journey canon can carry a longer body the octave
    echo cannot (design section 11.3)."""

    mode: str                  # "open" | "periodic" | "spiral"
    cycle_bars: int            # 0 for open
    step_semitones: int        # 0 unless spiral
    cycles: int                # 1 for open
    body_cycles: int           # >= 1; strict body length = max image lag x this (feasibility ratio)
    sections: int              # >= 1; > 1 only for open (design section 3.3)
    exchange: tuple[tuple[int, ...], ...]   # one image-voice permutation per section after the first

    def __post_init__(self) -> None:
        assert self.mode in ("open", "periodic", "spiral"), (
            f"TimeStructure.mode must be open/periodic/spiral, got {self.mode!r}"
        )
        assert (self.cycle_bars >= 0 and self.cycles >= 1 and self.sections >= 1
                and self.body_cycles >= 1), (
            f"TimeStructure needs cycle_bars>=0, cycles>=1, sections>=1, body_cycles>=1; got "
            f"cycle_bars={self.cycle_bars} cycles={self.cycles} sections={self.sections} "
            f"body_cycles={self.body_cycles}"
        )


@dataclass(frozen=True)
class SolverWeights:
    """The search budget, cost weights and rhythmic caps (design section 4.3); one row of genre
    data. `max_fast_run` (design 11.5) is 0 for OFF -- the longest run of consecutive fast (<= a
    16th) notes the breathing dux may hold before a longer note must break it; a non-octave canon
    sets a small run so the offset voices attack apart, the octave canon leaves it 0 (its dense 16th
    surface is its character, and 0 keeps it byte-unchanged)."""

    node_budget: int
    w_clash: float
    w_arch: float
    w_fidelity: float
    max_fast_run: int = 0

    def __post_init__(self) -> None:
        assert self.node_budget > 0, (
            f"SolverWeights.node_budget must be > 0, got {self.node_budget}"
        )
        assert self.w_clash >= 0 and self.w_arch >= 0 and self.w_fidelity >= 0, (
            f"SolverWeights costs must be >= 0; got clash={self.w_clash} "
            f"arch={self.w_arch} fidelity={self.w_fidelity}"
        )
        assert self.max_fast_run >= 0, (
            f"SolverWeights.max_fast_run must be >= 0 (0 = off), got {self.max_fast_run}"
        )


@dataclass(frozen=True)
class CanonSpec:
    """A fully resolved canon: generators, voices, time structure and plan. Hashable,
    so it rides the frozen ResolvedBrief beside (later, instead of) CanonLock."""

    generators: tuple[GeneratorSpec, ...]
    voices: tuple[VoiceSpec, ...]          # sorted by voice; exactly voice_count entries
    time_structure: TimeStructure
    key_plan: str                          # "single" | "journey" | "spiral"
    harmonic_grid: str                     # "ground" | "inferred"
    close: str                             # follower_completes | appended | free_coda | perpetual
    coda_bars: int                         # 0 unless close == "free_coda"
    presentation: str                      # "plain" | "enigma"
    solver: SolverWeights
    # The cell FAMILIES the span schedule draws from, multiplicity = weight (design section 8,
    # `archetype_bias`-style). Defaulted HERE, not in the parser, so a v1 lock translation and a v2
    # preset resolve to the same spec; a preset declares its own list to override.
    cell_families: tuple[str, ...] = CANON_CELL_FAMILIES

    def __post_init__(self) -> None:
        assert all(f in CELL_FAMILIES for f in self.cell_families), (
            f"canon cell_families must be drawn from {sorted(CELL_FAMILIES)}; got "
            f"{sorted(set(self.cell_families) - CELL_FAMILIES)}"
        )
        indices = [v.voice for v in self.voices]
        assert indices == list(range(len(self.voices))), (
            f"canon voices must be indices 0..{len(self.voices) - 1} once each, in order; "
            f"got {indices}"
        )
        ids = {g.id for g in self.generators}
        for v in self.voices:
            assert v.kind != "image" or v.source in ids, (
                f"voice {v.voice} images generator {v.source!r}, which is not declared "
                f"(generators: {sorted(ids)})"
            )
        sourced = {v.source for v in self.voices if v.kind == "image"}
        for g in self.generators:
            assert g.id in sourced, (
                f"generator {g.id!r} has no image voice; every generator must be imaged"
            )
