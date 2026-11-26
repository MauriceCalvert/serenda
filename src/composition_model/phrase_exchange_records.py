"""The RULE RECORDS of the phrase-exchange Form (`docs/Tier3_Design/intrada/_readme.md` S4): what a slice under
`data/grammars/<slice>/` states, typed. Every musical value -- a rhythm cell, a call, a progression, a texture row,
a cadence, a departure -- lives in the slice; these records only carry it, validated by `phrase_exchange_parse`.

Time inside a window is counted in the slice's own `unit` (a fraction of a whole note); a WINDOW is the slice's
harmonic window, one chord. A part is named by its ROLE (`ROLES`), never by an instrument.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

ROLES: tuple[str, ...] = ("upper", "middle", "lower", "foundation")
OTHERS_MODES: tuple[str, ...] = ("follow", "hold", "rest")
BASS_MODES: tuple[str, ...] = ("harmonic", "follow", "carry", "rest")
STRENGTHS: tuple[str, ...] = ("strong", "subtle")
CALL_TOKEN = "call"         # a row cell: the piece's call cell at this row
SAME_TOKEN = "same"         # a row cell: the cell the previous row drew (an imitation)
ECHO_TOKEN = "echo"         # a row cell: the echoed phrase's cell at this row
TIE = None                  # a cell step: hold the previous note across the window line


@dataclass(frozen=True)
class Cell:
    """One window's rhythm for the part carrying it, and the diatonic step INTO each sounding note."""
    name: str
    weights: tuple[int, ...]        # units; a negative weight is a rest of that length
    steps: tuple[int | None, ...]   # one per sounding note; the first is from the part's previous note; None ties


@dataclass(frozen=True)
class Row:
    """One window of a phrase kind: who carries which cell, what the other upper parts and the foundation do."""
    carrier: str                    # a role, or "" where no part carries a cell
    third: str                      # a role doubling the carrier a diatonic third below, or ""
    cells: tuple[str, ...]          # the carrier's cell pool, or one token
    others: str                     # OTHERS_MODES
    bass: str                       # BASS_MODES
    top: int | None                 # an explicit scale degree for the carrier's last note (a clausula), or None


@dataclass(frozen=True)
class PhraseKind:
    name: str
    rows: tuple[Row, ...]
    progressions: tuple[tuple[int, ...], ...]   # alternatives, one root degree per row; empty = inherited
    inherits: str = ""                         # "call" / "echo": restates that phrase's progression


@dataclass(frozen=True)
class Goal:
    """A strain's cadence key: semitones above the home tonic, and its mode."""
    name: str
    offset: int
    mode: str


@dataclass(frozen=True)
class Strain:
    phrases: tuple[str, ...]        # phrase kinds in order (`call` = the piece's call); the last is its cadence
    goal: str
    start: str = "home"


@dataclass(frozen=True)
class Departure:
    name: str
    strength: str                   # STRENGTHS
    params: dict[str, object]


@dataclass(frozen=True)
class ExchangeRules:
    slice: str
    unit: Fraction
    window_units: int
    cells: dict[str, Cell]
    calls: tuple[str, ...]                          # the phrase kinds a piece may draw as its call
    kinds: dict[str, PhraseKind]
    goals: dict[str, dict[str, Goal]]               # home mode -> goal name -> goal
    plans: dict[str, tuple[tuple[Strain, ...], ...]]  # home mode -> alternatives
    departures: dict[str, Departure]
    counts: tuple[dict[str, int], ...]              # {strength: how many}, one alternative per entry
    key_shift: dict[str, dict[int, str]]            # home mode -> related-key offset -> its mode
    final_major: bool                               # the last chord is a major tonic in either mode (Picardy)

    expansion: tuple[str, ...] = ()             # self-contained phrase kinds for a duration target

    @property
    def window(self) -> Fraction:
        return self.unit * self.window_units
