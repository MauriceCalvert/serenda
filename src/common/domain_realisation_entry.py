# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The woven body's REALISATION RECORD, block level (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S4).

One ``EntryRealisation`` per PLANNED entry (the exposition's included): what SOUNDED there -- its kind, parts, level,
axis, delay, the follower's kept notes, each part's line -- and the measured deltas from the plan as ``Recorded``
deviations from the closed vocabulary (``domain_deviation``). One ``StampRealisation`` per interior cadence, one
``EpisodeRealisation`` per planned episode, one ``BlockSpelling`` per accepted block (the notes as drawn, before the
slot raises: the spelling check re-runs the engine's own spelling on them). ``WovenRecord`` is the whole, riding the
woven body to the compose result; the fidelity checks read it against the final notes.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_deviation import Deviation
from common.domain_realisation import BodyNote, NoteEdit

LINE_NAMES: frozenset[str] = frozenset({"S", "CS1", "CS2", "FREE", "DWELL"})


@dataclass(frozen=True)
class Recorded:
    """One recorded deviation: its ``member`` of the closed vocabulary and the measured ``detail``."""
    member: Deviation
    detail: str

    def __post_init__(self) -> None:
        assert isinstance(self.member, Deviation), (
            f"a recorded deviation is a Deviation member, never free text; got {self.member!r} ({self.detail})")


@dataclass(frozen=True)
class LineRealisation:
    """Part ``part``'s ``line`` under one entry: the orbit position it sat in, its breath (notes rested off head and
    tail), its displacement (whole notes late), whether its part is PACED, and whether it was SILENCED."""
    part: int
    line: str
    breath: tuple[int, int]
    displacement: Fraction
    paced: bool

    def __post_init__(self) -> None:
        assert self.line in LINE_NAMES, f"part {self.part}: a line is one of {sorted(LINE_NAMES)}, got {self.line!r}"


@dataclass(frozen=True)
class EntryRealisation:
    """What sounded at the planned entry at 1-based ``bar`` (spec S4)."""
    bar: int
    planned_treatment: str
    kind: str
    lead: int
    follower: int | None
    level: int
    want: int
    axis: int | None
    delay: Fraction | None
    kept: int | None
    lines: tuple[LineRealisation, ...]
    deviations: tuple[Recorded, ...]
    # The rank of the VARIANT that sounded (`EntrySpec.varied`; toccata_implement.md S4c item 0), None for the plain
    # complex or any other kind.
    variant: int | None = None


@dataclass(frozen=True)
class StampRealisation:
    """The interior cadence resolving at ``bar``: each stamped part's octave seat, the chord support's notes, the
    parts the support left resting, and its recorded deviations (a resolution sounding no third: THIRDLESS_I)."""
    bar: int
    seats: tuple[tuple[int, int], ...]
    support: tuple[BodyNote, ...]
    rests: tuple[int, ...]
    deviations: tuple[Recorded, ...] = ()


@dataclass(frozen=True)
class EpisodeRealisation:
    """The plan's episode ``index`` over [``start``, ``end``) in ``key``: the notes held over its start, how many notes
    it sounds, and its recorded deviations."""
    index: int
    start: Fraction
    end: Fraction
    key: str
    held: tuple[BodyNote, ...]
    sounded: int
    deviations: tuple[Recorded, ...]


@dataclass(frozen=True)
class BlockSpelling:
    """One accepted block as DRAWN, before its slots' raises (``pre``), over [``start``, ``end``)."""
    start: Fraction
    end: Fraction
    pre: tuple[BodyNote, ...]


@dataclass(frozen=True)
class WovenRecord:
    """The whole realisation record of a woven body (spec S4): its ``body`` as the search and the rest pass left it."""
    entries: tuple[EntryRealisation, ...]
    stamps: tuple[StampRealisation, ...]
    episodes: tuple[EpisodeRealisation, ...]
    edits: tuple[NoteEdit, ...]
    spellings: tuple[BlockSpelling, ...]
    body: tuple[BodyNote, ...]
    variations: tuple[str, ...] = ()     # the varied entries' trace lines (`weave.weave_search_budget`)

    def __post_init__(self) -> None:
        bars: list[int] = [e.bar for e in self.entries]
        assert bars == sorted(bars), f"the entry records run in bar order, got {bars}"
