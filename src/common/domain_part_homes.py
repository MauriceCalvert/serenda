"""The DRAWN part homes of one piece (docs/Tier3_Design/nvoice_parts.md S3.1; T1c, output/nvoice_parts/t1/design.md
S16).

A `PartHome` is a part's home CENTRE (a whole MIDI semitone) and its home WINDOW's authored half-width, for the
centre-only kinds the draw makes (`bound` today; `mined` with its artefact). Parts whose home comes from elsewhere
-- an `artefact_row` (the register frame's whole frame) or a `band_centre` (the weave's band midpoint) -- are
absent: nothing is drawn for them. Built by `planner.part_home_draw.draw_part_homes`.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PartHome:
    """One part's drawn home: its index in the formation, its centre and its window's half-width."""
    part: int
    centre: int
    half_width: int

    @property
    def window(self) -> tuple[int, int]:
        """The home window, centre +- half-width (what `principal_of`, `partner_side` and the shadow read, S4.5)."""
        return self.centre - self.half_width, self.centre + self.half_width


@dataclass(frozen=True)
class PartHomes:
    """The drawn homes of a piece, in part order; refused: a repeated part, a negative part or half-width."""
    homes: tuple[PartHome, ...]

    def __post_init__(self) -> None:
        parts = [h.part for h in self.homes]
        assert parts == sorted(set(parts)), f"part homes must be one per part, in part order: parts {parts}"
        assert all(h.part >= 0 and h.half_width >= 0 for h in self.homes), (
            f"a part home needs a part index and a half-width >= 0: {self.homes}")

    def centre(self, part: int) -> int:
        """The drawn centre of *part*, refused for a part whose home is not drawn."""
        found = [h.centre for h in self.homes if h.part == part]
        assert found, f"part {part} has no drawn home (drawn: {[h.part for h in self.homes]}); its kind draws none"
        return found[0]


# A formation that draws no home (every shipped one but the trio sonata and the organ trio): the default a reader
# that may meet none takes (`cadence_renderer.render_cadence`, O.1c).
NO_HOMES: PartHomes = PartHomes(homes=())
