"""The EXHIBITION LEDGER: a pair's certified device x offset combinations, in build order.

The duetto's dramaturgy is the ordered exhibition of a grail subject's certified double-
counterpoint capabilities (bicinium_genre.md S2.1-S2.2, operator ruling 2026-08-23), and the
2026-08-24 length ruling keeps each technique shown about once. Both are honoured by the same
object: the combinations are enumerated ONCE per piece, ordered as a build, and each is placed
exactly once at its station (fingerprints W2, docs/Tier4_Specs/fingerprints_w2_devices.md).

This retires the tension-band plateau -- every entry above STRETTO_DEV_TENSION taking the tightest
device -- so no device is placed by a bar's position on a curve.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction

COMBINATION_KINDS: frozenset[str] = frozenset({
    "exchange", "inversion", "mirror_stretto", "stretto",
})

# Where a kind is exhibited. `panel` is episode-side (a voice exchange rides a sequence or a
# modulation); the others are entry stations the development's causes create. `travel` holds the
# far-point strettos past Bach's pile size (operator ruling 2026-09-28, cap and spread): each is
# still exhibited once, on a development entry in another key (`DevelopmentPlan.travel_bars`).
STATIONS: tuple[str, ...] = ("panel", "first_arrival", "far_point_pile", "peroration", "travel")
TRAVEL_STATION: str = "travel"

# The EntrySpec.treatment each kind renders as. An exchange is an EPISODE device, so its entry-side
# treatment is a plain statement.
_TREATMENTS: dict[str, str] = {
    "exchange": "statement",
    "inversion": "inversion",
    "mirror_stretto": "mirror_stretto",
    "stretto": "stretto",
}


@dataclass(frozen=True)
class Combination:
    """One certified device x offset, and where the build exhibits it."""
    kind: str                   # in COMBINATION_KINDS
    offset: Fraction | None     # stretto / mirror_stretto: the certified delay (whole notes)
    interval: int | None        # exchange: 8 | 10 | 12
    station: str                # in STATIONS
    ordinal: int                # position in the build (0-based)

    def __post_init__(self) -> None:
        assert self.kind in COMBINATION_KINDS, (
            f"combination kind {self.kind!r} is not one of {sorted(COMBINATION_KINDS)}")
        assert self.station in STATIONS, (
            f"combination {self.kind!r} has station {self.station!r}, not one of {list(STATIONS)}")
        assert (self.offset is not None) == (self.kind in ("stretto", "mirror_stretto")), (
            f"a {self.kind!r} combination carries offset {self.offset!r}: a stretto owes its "
            f"certified delay and nothing else may carry one")
        assert (self.interval is not None) == (self.kind == "exchange"), (
            f"a {self.kind!r} combination carries interval {self.interval!r}: only an exchange "
            f"names a double-counterpoint interval")

    def treatment(self) -> str:
        return _TREATMENTS[self.kind]


@dataclass(frozen=True)
class ExhibitionLedger:
    """The piece's combinations in build order, plus which ordinals have been placed.

    Functional: `mark` returns a new ledger, so the planner threads one value rather than
    mutating a shared one (A005)."""
    combinations: tuple[Combination, ...] = ()
    placed: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        for i, combo in enumerate(self.combinations):
            assert combo.ordinal == i, (
                f"combination {combo.kind!r} carries ordinal {combo.ordinal} at build position {i}")

    def exchanges(self) -> tuple[Combination, ...]:
        return tuple(c for c in self.combinations if c.station == "panel")

    def travelling(self) -> tuple[Combination, ...]:
        """The strettos the pile could not hold, exhibited on development entries in other keys."""
        return tuple(c for c in self.combinations if c.station == TRAVEL_STATION)

    def next_for(self, *, station: str) -> Combination | None:
        """The first unplaced combination of *station*, or None."""
        assert station in STATIONS, f"unknown station {station!r}"
        return next((c for c in self.combinations
                     if c.station == station and c.ordinal not in self.placed), None)

    def exchange_for_panel(self, *, panel_ordinal: int) -> int | None:
        """The interval the *panel_ordinal*-th panel exhibits, or None beyond the certified list."""
        owed: tuple[Combination, ...] = self.exchanges()
        if panel_ordinal >= len(owed):
            return None
        return owed[panel_ordinal].interval

    def mark(self, *, ordinal: int) -> "ExhibitionLedger":
        assert 0 <= ordinal < len(self.combinations), (
            f"ordinal {ordinal} is outside this ledger's {len(self.combinations)} combinations")
        assert ordinal not in self.placed, (
            f"combination {self.combinations[ordinal].kind!r} (ordinal {ordinal}) is placed twice; "
            f"the exhibition shows each certified combination exactly once (ruling 2026-08-23)")
        return replace(self, placed=(*self.placed, ordinal))

    def pile_floor(self) -> int:
        """The entries the far-point pile must hold: its combinations plus the arrival statement
        that opens it. 1 means the ledger owes the pile nothing, and then no pile is placed."""
        return 1 + sum(1 for c in self.combinations if c.station == "far_point_pile")

    def unplaced(self) -> tuple[Combination, ...]:
        return tuple(c for c in self.combinations if c.ordinal not in self.placed)
