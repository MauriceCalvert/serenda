"""What a FORMATION is to the parts census: the frozen types `data/selection/formations.yaml` hydrates into.

A formation is the class of an ensemble -- which parts, on which bodies, played on which instruments --
and it is DATA, never code: no module of the census names an instrument or a class (M011, ruled
2026-09-28 for the violin lane; M010 for genres). Held apart from its loader the way
`nvoice_population` is held apart from `nvoice_population_load`.

The terms are `docs/Tier4_Specs/nvoice_parts_census.md` (to be folded into `nvoice_parts.md`): a PART is one
line one performer or one hand plays; a BODY is the performer, shared only by one player's hands (or an
organ's manuals and pedal); a DIVISION is the manual or pedal inside one keyboard body, kept so that
"is a manual a body?" is measured rather than coded.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from nvoice_parts_address import PartsAddress

BIND_ORDER = "order"          # the next surviving actuator in source (MIDI) order
BIND_LOWEST = "lowest"        # the surviving actuator with the lowest median pitch (a bass line)
BINDS = (BIND_ORDER, BIND_LOWEST)
BODY_OWN = "own"              # the part is its own body (a separate player)
TOPOLOGY_BODIES = "bodies"    # each pair's topology follows its parts' bodies and divisions
TOPOLOGY_AMBIGUOUS = "ambiguous"  # the scoring is unknown (open score): every pair is reported apart
TOPOLOGIES = (TOPOLOGY_BODIES, TOPOLOGY_AMBIGUOUS)


@dataclass(frozen=True)
class CensusParams:
    """The census thresholds, echoed into every report: the fusion and collision DEFINITIONS (`coincidence_tolerance`,
    `doubling_pc_share`, `proximity_semitones`, the three `fused_*` shares, `sustained_fusion_bars`) from
    `data/formations/_pair_relations.yaml` through `common.pair_relations_load` (moved there at the parts core's K9d,
    values and types unchanged, so the checker's part kinds read the same copy), every other from `formations.yaml`
    -> `census:`."""
    coincidence_tolerance: float      # whole notes: two onsets within this are one attack
    doubling_onset_share: float
    doubling_pc_share: float
    near_miss_margin: float           # a doubling this far under a threshold is flagged for review
    stray_notes_below: int
    sparse_part_share: float          # a bound part with fewer onsets than this share of the fullest part's is flagged
    realisation_chord_size: int
    realisation_chord_share: float
    proximity_semitones: int
    fused_coverage_min: float
    fused_sync_min: float
    fused_semblant_min: float
    sustained_fusion_bars: int
    tenure_bars: int
    cue_window_beats: float
    cue_asynchrony_min: float         # a crossing is asynchronous when at least this share of its nearby onsets differ
    echo_intervals: int
    floor_movements: int


@dataclass(frozen=True)
class PartTemplate:
    """One part a formation declares: its name, how the proposer binds it, its body and division."""
    name: str
    bind: str
    body: str
    division: str

    def body_label(self) -> str:
        return self.name if self.body == BODY_OWN else self.body


@dataclass(frozen=True)
class FormationMember:
    """Movements the class holds, with the instrument each part is played on (`stem` or `stem:actuator`)."""
    addresses: tuple[PartsAddress, ...]
    instruments: Mapping[str, str]
    parts: tuple[PartTemplate, ...] | None     # a member's own template, when its scoring differs
    scored_parts: int                          # the parts the SCORE has (0: the template's count); fewer lines is `reduced`
    note: str


@dataclass(frozen=True)
class FormationClass:
    name: str
    why: str
    topology: str
    continuo_keyboard: bool                     # a chordal KEYBOARD actuator is the realisation
    bind_all: str                               # '' or the body every surviving actuator is given
    parts: tuple[PartTemplate, ...]
    members: tuple[FormationMember, ...]

    def template(self, member: FormationMember) -> tuple[PartTemplate, ...]:
        return member.parts if member.parts is not None else self.parts


@dataclass(frozen=True)
class Formations:
    params: CensusParams
    keyboard_hints: tuple[str, ...]            # source program names that HINT at a keyboard: flags only, never a selection
    classes: Mapping[str, FormationClass]

    def membership(self) -> dict[PartsAddress, tuple[FormationClass, FormationMember]]:
        """Every address once, with its class and member; an address in two classes throws."""
        out: dict[PartsAddress, tuple[FormationClass, FormationMember]] = {}
        for cls in self.classes.values():
            for member in cls.members:
                for address in member.addresses:
                    assert address not in out, (
                        f"formations: {address.label} is in class {out[address][0].name!r} AND {cls.name!r}; "
                        f"a movement belongs to one formation")
                    out[address] = (cls, member)
        return out
