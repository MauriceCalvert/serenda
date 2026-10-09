"""The imitative DEVELOPMENT's plan: what the walk cut the span into, and why each entry is there.

Every development entry has a musical CAUSE and every episode a DEVICE (fingerprints W1,
docs/Tier4_Specs/fingerprints_w1_form.md). The retired grid placed an entry every
(subject + MIN_EPISODE_BARS) bars regardless of the music; here the key journey's arrivals, the
walked panels' seams, the far point and the tonic return place them, and the trade cells between
them draw their links from the corpus.

The types are pure data with their own consistency asserted (`__post_init__`); the placement lives
in `planner.development_placer`.
"""
from __future__ import annotations

from dataclasses import dataclass

# Why an entry is where it is. Every development entry carries exactly one of these, and
# `plan_invariants_development.EveryEntryCaused` refuses a plan whose entry carries none.
ENTRY_CAUSES: frozenset[str] = frozenset({
    "exposition",    # the opening statement chain (one per voice); not in DevelopmentPlan.causes
    "arrival",       # a key-journey arrival bar: the new key is ESTABLISHED by a statement in it
    "trade",         # the imitative fabric itself: a cell inside a ground block
    "pile",          # the far-point exhibition pile: entries one subject-length apart
    "panel_start",   # a sequence/modulate/pedal/solo panel DEPARTS from a statement
    "panel_end",     # ... and LANDS on one
    "peroration",    # the tonic return's climactic entry
    "pair",          # the PARTNER stating the subject again at once in the key of the middle entry before it
                     # (planner.entry_pairs, the capriccio's fugue; toccata_implement.md S4c item 7)
})

# Ground-class blocks -- the imitative fabric, realised by trade cells. `D.imitate` IS a subject
# statement in the imitative context (the promoted `inventions.yaml` reports it as a per-bar point
# and 8 of its 15 member paths carry it), so it is ground here, not a panel.
GROUND_DEVICES: frozenset[str] = frozenset({"D.trade", "D.imitate"})
GROUND_DEVICE: str = "D.trade"
CLOSE_DEVICE: str = "D.close"

# Panel-class blocks: a device that OCCUPIES its span rather than carrying entries.
PANEL_DEVICES: frozenset[str] = frozenset({
    "D.sequence.down", "D.sequence.up", "D.modulate", "D.pedal", "D.solo",
})

# The panels a voice EXCHANGE can be exhibited on: two voices, both moving. `D.pedal` holds its
# bass and `D.solo` sounds one voice, so neither can exchange -- W2's host set, and the count the
# conditioned walk (planner.development_walk) is drawn against.
EXCHANGE_DEVICES: frozenset[str] = frozenset({
    "D.sequence.down", "D.sequence.up", "D.modulate",
})

LINK_DEVICE: str = "link"           # an episode INSIDE a ground block (between two trade entries)
PREP_DEVICE: str = "dominant_prep"  # the episode after the peroration, outside the development span

_STATIONS: frozenset[str] = frozenset({"middle", "far_point", "return"})


@dataclass(frozen=True)
class DevelopmentBlock:
    """One walked device's span inside the development, after tiling at the journey's arrivals."""
    start_bar: int              # 1-based
    bars: int                   # >= 1
    device: str                 # in GROUND_DEVICES | PANEL_DEVICES
    starts_on_arrival: bool     # a key-journey arrival begins this block
    station: str                # "middle" | "far_point" | "return"

    def __post_init__(self) -> None:
        assert self.start_bar >= 1, f"block start_bar {self.start_bar} < 1"
        assert self.bars >= 1, f"block at bar {self.start_bar} has {self.bars} bars"
        assert self.device in GROUND_DEVICES | PANEL_DEVICES, (
            f"walked device {self.device!r} at bar {self.start_bar} is neither ground "
            f"({sorted(GROUND_DEVICES)}) nor panel ({sorted(PANEL_DEVICES)}): classify it in "
            f"common/domain_development.py before the grammar walks it")
        assert self.station in _STATIONS, (
            f"block at bar {self.start_bar} has station {self.station!r}, not one of "
            f"{sorted(_STATIONS)}")


@dataclass(frozen=True)
class EntryCause:
    """Why one development entry is at its bar."""
    bar: int
    cause: str          # in ENTRY_CAUSES, never "exposition" (that span precedes the development)
    block_index: int    # index into DevelopmentPlan.blocks

    def __post_init__(self) -> None:
        assert self.cause in ENTRY_CAUSES - {"exposition"}, (
            f"entry cause {self.cause!r} at bar {self.bar} is not a development cause "
            f"({sorted(ENTRY_CAUSES - {'exposition'})})")


# The causes a TRAVELLING stretto may stand on (operator ruling 2026-09-28, cap and spread): a
# development entry that is neither an arrival -- a stretto has no independent bass to plant an
# arrival's root (fingerprints W2 S4.3) -- nor the pile's nor the peroration's.
TRAVEL_HOST_CAUSES: frozenset[str] = frozenset({"trade", "panel_start", "panel_end"})


@dataclass(frozen=True)
class DevelopmentPlan:
    """The development's walked blocks and the caused entries inside them."""
    blocks: tuple[DevelopmentBlock, ...]
    causes: tuple[EntryCause, ...]      # sorted by bar; the exposition is NOT here
    link_members: tuple[str, ...]       # the S0 works whose link populations were blended
    link_weights: tuple[float, ...]
    walk_attempts: int = 1              # conditioned-walk draws taken (W2's exchange requirement)
    # The entries hosting the ledger's TRAVELLING strettos (`development_travel.travel_hosts`),
    # one per combination; empty when the pile holds everything the ledger owes.
    travel_bars: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        assert self.blocks, "a development plan with no blocks"
        for a, b in zip(self.blocks, self.blocks[1:]):
            # Ascending and non-overlapping rather than flush: an INTERIOR CADENCE inside the
            # development span owns its own bars, and the blocks tile what is left. LIVE since
            # #0490 (2026-09-19): the invention left the continuous class and takes carried
            # interior cadences, so a development span now really does hold cadence bars -- this
            # branch was written for the case and is exercised by every invention seed.
            assert a.start_bar + a.bars <= b.start_bar, (
                f"blocks overlap: {a.device} at bar {a.start_bar} spans {a.bars} bars but the "
                f"next block starts at bar {b.start_bar}")
        for a, b in zip(self.causes, self.causes[1:]):
            assert a.bar < b.bar, f"causes out of order at bars {a.bar}, {b.bar}"
        for cause in self.causes:
            block = self.blocks[cause.block_index]
            assert block.start_bar <= cause.bar < block.start_bar + block.bars, (
                f"the {cause.cause} cause at bar {cause.bar} is outside its block "
                f"{cause.block_index} ({block.device} bars {block.start_bar}-"
                f"{block.start_bar + block.bars - 1})")
        assert len(self.link_members) == len(self.link_weights), (
            f"{len(self.link_members)} link members against {len(self.link_weights)} weights")
        hosts: frozenset[int] = frozenset(
            c.bar for c in self.causes if c.cause in TRAVEL_HOST_CAUSES)
        assert set(self.travel_bars) <= hosts, (
            f"travel bars {list(self.travel_bars)} include an entry that cannot host a stretto: "
            f"only a {sorted(TRAVEL_HOST_CAUSES)} cause may, and those stand at {sorted(hosts)}")

    def block_at(self, bar: int) -> DevelopmentBlock:
        """The block covering *bar*, or the one before it when an interior cadence owns the bar.

        The caller must be inside the development span: the dominant-prep gap after the
        peroration is outside it and asks `device_at_gap` instead."""
        for block in self.blocks:
            if block.start_bar <= bar < block.start_bar + block.bars:
                return block
        earlier: list[DevelopmentBlock] = [b for b in self.blocks if b.start_bar <= bar]
        if earlier:
            return earlier[-1]
        assert False, (
            f"bar {bar} is outside the development span "
            f"{self.blocks[0].start_bar}-{self.blocks[-1].start_bar + self.blocks[-1].bars - 1}")

    def device_at_gap(self, *, gap_start: int, recap_bar: int) -> str:
        """The DEVICE an episode starting at *gap_start* realises."""
        if gap_start >= recap_bar:
            return PREP_DEVICE
        block: DevelopmentBlock = self.block_at(gap_start)
        return LINK_DEVICE if block.device in GROUND_DEVICES else block.device

    def station_for(self, cause: EntryCause) -> str | None:
        """The EXHIBITION station this caused entry stands at (W2's `treatment_for`), or None.

        One rule, here: the FIRST `arrival` cause is the first non-home arrival, so it takes
        `first_arrival` -- even when its block is also the far-point pile (a journey without V/v
        makes the two coincide; the inversion carries an independent counter-line, #0368, so it may
        open the pile and the pile's combinations fill entries 2..n). A `pile` cause takes
        `far_point_pile`, a `peroration` cause `peroration`, a TRAVEL host (`travel_bars`) the
        `travel` station, and every other cause none."""
        if cause.cause == "peroration":
            return "peroration"
        if cause.cause == "pile":
            return "far_point_pile"
        if cause.bar in self.travel_bars:
            return "travel"
        if cause.cause != "arrival":
            return None
        first: EntryCause | None = next(
            (c for c in self.causes if c.cause == "arrival"), None)
        return "first_arrival" if first is not None and first.bar == cause.bar else None
