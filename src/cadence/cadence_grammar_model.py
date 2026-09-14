"""Cadence-grammar data model (cadence_redesign.md sec 7.1).

The frozen dataclasses and enumeration constants the two grammar files load into.
Split out of `cadence_grammar` for M008; the public names are re-exported from
`cadence.cadence_grammar` so importers are unchanged.
"""

from dataclasses import dataclass

# The scale degrees a final soprano close may land on: 1 (perfect -> octave) or
# 3 (imperfect -> tenth). Keyed in final_family.yaml as land_1 / land_3.
_LANDINGS: dict[str, int] = {"land_1": 1, "land_3": 3}
# The close FUNCTIONS a genre profile may weight.
_FUNCTIONS: frozenset[str] = frozenset({"authentic", "half", "phrygian"})
_MODES: frozenset[str] = frozenset({"major", "minor"})


@dataclass(frozen=True)
class SopranoClose:
    """One soprano-approach clausula in the final menu."""
    close:      str            # "neighbour" | "turn" | "descent" | "grand" | "tenth"
    template:   str            # the templates.yaml entry that stamps it
    modes:      frozenset[str]  # the modes it is legal in ({major} = no raised LT needed)
    suspension: bool           # whether a drawn suspension applies (imperfect => False)
    weight:     str            # the gesture tier it belongs to (full | grand)
    landing:    int            # the degree it lands on (1 | 3)
    # The suspension FIGURE this clausula sounds ("4-3" | "7-6" | "9-8"), when the
    # clausula knows it. The figure is fixed by the template's soprano-degree-over-
    # dominant, not by the planner's tension table, so a clausula that was written FOR
    # a figure declares it here and the spec carries the interval the ear actually gets.
    # None leaves the legacy `cadence_planner.suspension_for` tension draw in charge --
    # every pre-existing close is byte-identical.
    figure:     str | None = None


@dataclass(frozen=True)
class FinalProfile:
    """A genre's region of the final family (the final_family knob, D016)."""
    functions: dict[str, int]  # authentic/half/phrygian -> draw weight
    grand_pct: int             # how often the 3-bar grand flourish is drawn (0..100)


@dataclass(frozen=True)
class FinalFamily:
    soprano_by_landing: dict[int, tuple[SopranoClose, ...]]
    voicing_weights:    dict[str, int]      # octave / tenth
    picardy_major_pct:  int
    profiles:           dict[str, FinalProfile]


@dataclass(frozen=True)
class WeightGesture:
    max_bars:         int
    suspension:       bool
    trill:            bool
    hemiola:          bool
    downbeat_landing: bool


@dataclass(frozen=True)
class WeightModel:
    order:   tuple[str, ...]
    gesture: dict[str, WeightGesture]
    by_slot: dict[str, tuple[str, ...]]
