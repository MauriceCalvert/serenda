"""The FORMATION's leaf specs (split from `common.domain_formation`, M008: that module sat at its 80-statement
cap): a part, a body, a home group, where a home and a gap come from, and the presence bounds. Re-exported by
`common.domain_formation`, so every importer keeps its import. Frozen, hashable plain data (A009).
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class HomeSource:
    """Where a part's home comes from: an artefact row (a whole frame), a mined spread, an authored position
    bound, or the planning band's centre; `half_width` is the home window's for the centre-only kinds."""
    kind: str
    row: str = ""
    artefact: str = ""
    position: tuple[float, float] | None = None
    half_width: int | None = None


@dataclass(frozen=True)
class GapSource:
    """A home group's coupling: the largest |home(next) - home(previous)|, mined (its p90) or authored."""
    kind: str
    artefact: str = ""
    semitones: int | None = None


@dataclass(frozen=True)
class PartSpec:
    name: str
    body: str
    function: str
    band: str
    home: HomeSource
    label: str
    # The part's PACE (stage O.1b): the shortest inter-onset it plays, in whole notes; the weave realises every line
    # in the part on that grid (`weave_place.realize_line`). None: the line's own rhythm (every part but the organ
    # pedal, whose Bach pedal walks in quavers: output/nvoice_parts/o/design.md S11).
    pace: Fraction | None = None
    # The part's APEX ABOVE ITS HOME (fugue4 W-3): the weave's planned apex is capped at the part's DRAWN home plus
    # this many semitones (`weave_register.planned_apex`), so parts sharing one instrument keep their own registers.
    # None: the arc's apex alone (every formation but the four-voice fugue's).
    apex_above: int | None = None
    # What ACCOMPANIES (`constants_formation.ACCOMPANY_KINDS`): the producer of a part OUTSIDE the formation's
    # `eligible` -- a part that never leads and never states the subject (trio_continuo.md S3). None: an eligible,
    # thematic part (every formation but trio_continuo's).
    accompany: str | None = None


@dataclass(frozen=True)
class BodySpec:
    name: str
    order: tuple[str, ...]
    hand_span: int | None
    staves: str
    staff_of: tuple[tuple[str, int], ...]   # (part, staff) pairs; empty = by order


@dataclass(frozen=True)
class HomeGroup:
    members: tuple[str, ...]
    max_gap: GapSource


@dataclass(frozen=True)
class PresenceSpec:
    tacet_causes: tuple[str, ...]
    silent_bar_share: tuple[float, float] | None
