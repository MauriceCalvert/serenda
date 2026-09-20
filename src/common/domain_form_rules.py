# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The FORM rules of a model-following Form: what the family constrains, as data (see common.domain).

Operator ruling **R10** (`docs/Tier3_Design/cello_prelude_rules_layer.md`): study is free to be per
piece, RULES are not, and composing reads only the rules. This is the rules layer for the FORM --
promoted into `data/grammars/<slice>/form*.yaml` and read by `solo_line_form_rules`. It replaces the
one thing the solo line still took from a named Bach piece: its whole architecture.

Two kinds of statement, and they are not interchangeable. A LAW is an invariant every prelude of the
spec obeys -- there is nothing to draw, and a synthesis that cannot meet one rejects itself rather
than bending it (L021, L030). A BAND is an observed minimum and maximum, inclusive: "no member of
the family lies outside this", never an estimated distribution. At n = 3 nothing here carries a
confidence, so a band is drawn within and never fitted.

`by_mode` is the one place the two modes may not be pooled -- `III` is not a degree a major piece
can reach -- so a synthesis reads the record for its own mode and nothing else.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class FormMode:
    """The key itinerary the family attests for ONE mode: whole, pooled, and how many pieces deep."""
    mode:         str
    itineraries:  tuple[tuple[str, ...], ...]
    away_counts:  tuple[tuple[str, int], ...]
    first_away:   tuple[str, ...]
    pieces:       int

    def __post_init__(self) -> None:
        assert self.itineraries and all(len(i) >= 3 for i in self.itineraries), (
            f"{self.mode}: an itinerary leaves home and returns, so it has at least three regions")
        assert len({len(i) for i in self.itineraries}) == 1, (
            f"{self.mode}: the attested itineraries disagree on their region count "
            f"{sorted({len(i) for i in self.itineraries})}; the count is read, not drawn")
        assert self.away_counts and self.first_away, f"{self.mode}: no departure is attested"
        assert self.pieces == len(self.itineraries), (
            f"{self.mode}: {self.pieces} pieces behind {len(self.itineraries)} itineraries")

    @property
    def regions(self) -> int:
        """How many key regions a piece of this mode has -- the length of any attested itinerary."""
        return len(self.itineraries[0])


@dataclass(frozen=True)
class FormRules:
    """Every FORM rule of one slice: the laws first, then the bands, then the mode-bound itinerary.

    Bands are `(lo, hi)` pairs, inclusive, over the spec population -- `population` says how many
    pieces that is, and it is three. `block_at` is one band per pedal block in bar order;
    `phase_weights` is the phase-length histogram as weights on `phase_centres`, each bin
    `phase_bin` wide."""
    population:        int
    pedal_blocks:      int
    apex_midi:         int
    final_span:        int
    metre:             tuple[tuple[int, int], ...]
    figure_windows:    tuple[str, ...]
    windowed_pieces:   int
    by_mode:           tuple[FormMode, ...]
    first_departure:   tuple[int, int]
    final_return_at:   tuple[float, float]
    home_share:        tuple[float, float]
    away_length:       tuple[float, float]
    phase_count:       tuple[int, int]
    bars_per_phase:    tuple[float, float]
    phase_weights:     tuple[int, ...]
    phase_centres:     tuple[float, ...]
    phase_bin:         float
    shortest_phase:    tuple[int, int]
    longest_phase:     tuple[float, float]
    close_bars:        tuple[int, int]
    block_at:          tuple[tuple[float, float], ...]
    block_bars:        tuple[int, int]
    long_fractions:    tuple[float, ...]
    long_in_pieces:    int
    dominant_count:    tuple[int, int]
    dominant_at:       tuple[float, float]
    dominant_bars:     tuple[int, int]
    dominant_ordinary: tuple[int, int]

    def __post_init__(self) -> None:
        assert len(self.block_at) == self.pedal_blocks, (
            f"{len(self.block_at)} placement bands for {self.pedal_blocks} pedal blocks")
        assert len(self.phase_weights) == len(self.phase_centres) and sum(self.phase_weights) > 0, (
            "the phase histogram needs one weight per bin and at least one observation")
        assert 0 <= self.windowed_pieces <= self.population, (
            f"{self.windowed_pieces} of {self.population} pieces carry a figure window")
        assert {m.mode for m in self.by_mode} and len({m.mode for m in self.by_mode}) == len(self.by_mode)

    def mode(self, mode: str) -> FormMode:
        """The itinerary rules for one mode, refusing a mode the family never wrote."""
        found = [m for m in self.by_mode if m.mode == mode]
        assert found, (
            f"the family attests no {mode} itinerary, only {[m.mode for m in self.by_mode]}; a "
            f"prelude cannot be composed in a mode no member of it is in")
        return found[0]
