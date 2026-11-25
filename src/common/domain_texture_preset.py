"""A genre's TEXTURE PRESET (prelude_voices.md S4.3): the `texture:` key's one file under
`data/grammars/device_schedule/textures/`, loaded by `planner.texture_preset_load`.

A preset states its voice count, its contract, its CLOCK (the tenure law and where that law's population
lives), and where its device table and holder weights live. At N=2 every value already has a home the
engine reads, so a preset REFERENCES the home and restates nothing (RQ2); S2's N=3 presets list measured
population rows, held to the hull floor. Split from `common.domain_span_texture` (M008), which holds what
the law PLANS -- the owner schedule and the span textures. The line plan (figure_memory.md S5) adds the hand-off
palette (`HandoffPolicy`).
"""
from dataclasses import dataclass

from common.artefact_gates import assert_population_floor
from common.constants_texture import (
    DEVICE_TABLE_REFERENCES,
    FIGURE_CARRIES,
    CO_RUN_CAUSES,
    FIGURE_ENTRIES,
    HANDOFF_MODE_HARD,
    HANDOFF_MODES,
    HOLDER_REFERENCES,
    LAW_POPULATION_REFERENCE,
    OWNER_SELECTORS,
    PRE_CADENCE_GATHERS,
    TENURE_LAWS,
)
from common.constants_two_voice_contract import CONTRACTS_BUILT


@dataclass(frozen=True)
class TextureClock:
    """WHO-owns-when law: the tenure law, and its population -- a REFERENCE to the home that law reads
    (`LAW_POPULATION_REFERENCE`, N=2) or measured ROWS held to the hull floor unless a
    `floor_exception` ruling is stamped (N=3, S2). Exactly one of the two."""
    law: str
    population_reference: str
    population_rows: tuple[float, ...]
    floor_exception: str | None
    source: str             # the artefact this clock was read from, for every refusal

    def __post_init__(self) -> None:
        assert self.law in TENURE_LAWS, (
            f"{self.source}: tenure law {self.law!r} is not one of {sorted(TENURE_LAWS)}")
        assert bool(self.population_reference) != bool(self.population_rows), (
            f"{self.source}: a clock population is EITHER a reference to its home or measured rows, "
            f"never both and never neither (an empty population is refused)")
        if self.population_reference:
            assert self.population_reference == LAW_POPULATION_REFERENCE[self.law], (
                f"{self.source}: law {self.law!r} reads its population from "
                f"{LAW_POPULATION_REFERENCE[self.law]!r}, not {self.population_reference!r}")
            assert self.floor_exception is None, (
                f"{self.source}: a floor_exception rules on measured rows; a referenced population has none")
            return
        assert_population_floor(population=len(self.population_rows),
                                floor_exception=self.floor_exception, source=self.source)


@dataclass(frozen=True)
class OwnerSelectors:
    """WHO leads, by SELECTOR over the formation's data, never a part name (nvoice_parts.md S4.1): the
    `rotation` a tenure law alternates (first entry first), and the part a pedal, a develop rosalia, a plain
    spin and the break plan's migration run each seat. Resolved against a formation by
    `planner.owner_clock.owner_parts`."""
    rotation: tuple[str, ...]
    pedal: str
    develop: str
    spin: str
    migration: str
    source: str

    def __post_init__(self) -> None:
        named = (*self.rotation, self.pedal, self.develop, self.spin, self.migration)
        assert set(named) <= OWNER_SELECTORS, (
            f"{self.source}: owner selectors {sorted(set(named) - OWNER_SELECTORS)} are not in {sorted(OWNER_SELECTORS)}")
        assert len(self.rotation) >= 2 and len(set(self.rotation)) == len(self.rotation), (
            f"{self.source}: a rotation names two or more distinct selectors, got {list(self.rotation)}")


@dataclass(frozen=True)
class HandoffPolicy:
    """The marks a preset's plan may stamp on a hand-off (`palette`, HANDOFF_MARKS) and their policy PER MARK
    (`modes`, (mark, hard | report) in palette order, KB3.3), the `formations` it covers and its `provenance`:
    figure_memory.md S5. Parsed and refused, the realisability table included, by `planner.texture_preset_handoffs`."""
    palette: tuple[str, ...]
    modes: tuple[tuple[str, str], ...]
    formations: tuple[str, ...]
    provenance: str

    def __post_init__(self) -> None:
        assert [m for m, _mode in self.modes] == list(self.palette) and all(
            mode in HANDOFF_MODES for _m, mode in self.modes), (
            f"hand-off policy modes {self.modes} must give each palette mark {self.palette}, in order, one of "
            f"{sorted(HANDOFF_MODES)}")

    def hard(self, mark: str) -> bool:
        """Whether *mark* is GUARANTEED by this policy (in its palette, under `hard`)."""
        return dict(self.modes).get(mark) == HANDOFF_MODE_HARD


@dataclass(frozen=True)
class TexturePreset:
    """A genre's texture at one voice count (prelude_voices.md S4.3). The resolver asserts its
    `voice_count` and `contract` against the brief's; each Form asserts it can run `clock.law`. The hand-off key
    (`handoffs`, figure_memory.md S5) is validated by its parser (`planner.texture_preset_handoffs`)."""
    name: str
    voice_count: int
    contract: str
    clock: TextureClock
    devices: str            # where the device table lives (DEVICE_TABLE_REFERENCES)
    holders: str            # where the pedal holder's weights live (HOLDER_REFERENCES)
    owners: OwnerSelectors  # who leads, by selector (S4.1)
    pre_cadence_gather: str  # does the texture close on the held-foundation gather (PRE_CADENCE_GATHERS)
    figure_entry: str       # how the running figure enters each bar (FIGURE_ENTRIES)
    figure_carry: str       # how fill 1 carries its statements (FIGURE_CARRIES, M1c)
    seat_targets: str       # the Form's seat-target file (data/seat_targets/<name>.yaml, S3.3)
    provenance: str
    handoffs: HandoffPolicy  # the hand-off marks the plan may stamp, and their policy
    co_run_causes: frozenset[str] = frozenset()  # the owner causes whose turn runs two parts at once (A3b)
    figure_rhythm: str = ""  # the running figure's sectional-rhythm grammar (figure_rhythms/<name>.yaml); "" = none

    def __post_init__(self) -> None:
        assert self.name and self.provenance and self.seat_targets, (
            f"texture preset {self.name!r}: a preset names itself, its seat targets and its provenance")
        assert self.voice_count >= 2, (
            f"texture preset {self.name!r}: voice_count {self.voice_count} is under the two a texture needs")
        assert self.contract in CONTRACTS_BUILT, (
            f"texture preset {self.name!r}: contract {self.contract!r} is not one of the built "
            f"contracts {sorted(CONTRACTS_BUILT)}")
        assert self.devices in DEVICE_TABLE_REFERENCES, (
            f"texture preset {self.name!r}: device table {self.devices!r} names no home in "
            f"{sorted(DEVICE_TABLE_REFERENCES)}")
        assert self.holders in HOLDER_REFERENCES, (
            f"texture preset {self.name!r}: holder weights {self.holders!r} name no home in "
            f"{sorted(HOLDER_REFERENCES)}")
        assert self.pre_cadence_gather in PRE_CADENCE_GATHERS, (
            f"texture preset {self.name!r}: pre_cadence_gather {self.pre_cadence_gather!r} is not one of "
            f"{sorted(PRE_CADENCE_GATHERS)}")
        assert self.figure_entry in FIGURE_ENTRIES, (
            f"texture preset {self.name!r}: figure_entry {self.figure_entry!r} is not one of {sorted(FIGURE_ENTRIES)}")
        assert self.figure_carry in FIGURE_CARRIES, (
            f"texture preset {self.name!r}: figure_carry {self.figure_carry!r} is not one of {sorted(FIGURE_CARRIES)}")
        assert self.co_run_causes <= CO_RUN_CAUSES, (
            f"texture preset {self.name!r}: co_run_causes {sorted(self.co_run_causes)} name a cause outside the co-run "
            f"causes {sorted(CO_RUN_CAUSES)} (constants_texture)")
