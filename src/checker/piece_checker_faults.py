"""Piece-checker domain records: the fault, the span, the vertical pair.

The shared vocabulary of the piece-level hard-fault checker (spec
docs/Tier4_Specs/piece_checker.md), split out of piece_checker so every
check-group sibling depends on the records without a cycle back through the
facade. Re-exported from checker.piece_checker for external callers.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note


@dataclass(frozen=True)
class PieceSpan:
    """A contiguous span of the piece with an exclusive end boundary.

    crossing_exempt marks intentional inverted-register spans (L004:
    invertible counterpoint -- entries whose lead is the lower voice),
    where the voice_crossing check stays silent.

    exempt_pairs narrows that exemption to named voice pairs. None -- the default and
    the imitative entry span's value -- exempts EVERY pair, which is right there: an
    entry is the whole texture rearranging itself. A canon names its pairs instead
    (#0356): its IMAGES are each other's invertible image by construction, but the
    accompanied canon's free bass is composed against them, so a crossing between the
    bass and a strict voice is unplanned and must still be reported. Pairs are
    ascending voice-index tuples, matching the applicator's canonical vertical."""
    name:  str
    start: Fraction
    end:   Fraction
    crossing_exempt: bool = False
    exempt_pairs: frozenset[tuple[int, int]] | None = None


@dataclass(frozen=True)
class PieceFault:
    kind:     str                # one of PIECE_FAULT_KINDS
    onset:    Fraction           # where the fault is reported
    voices:   tuple[int, ...]    # 0-based voice indices involved
    detail:   str                # human-readable diagnosis
    severity: str = "error"      # D012 tier; assigned by check_piece


@dataclass(frozen=True)
class MetricMember:
    """One member of the METRIC CLASS (`piece_checker_beat_octaves.metric_members`, the class's one home):
    the grid pair t1 -> t2 on its grid (`beat` or `subdivision`, whose length is `step`), the voice pair
    higher first, the four sounding notes (`a1`/`b1` at t1, `a2`/`b2` at t2 -- the ARRIVAL), and whether
    a sibling (D013 or W4) already REPORTS that arrival. The kind is the members with `reported` false."""
    t1: Fraction
    t2: Fraction
    grid: str
    step: Fraction
    va: int
    vb: int
    a1: Note
    b1: Note
    a2: Note
    b2: Note
    reported: bool

    def __post_init__(self) -> None:
        assert self.grid in ("beat", "subdivision"), f"MetricMember: grid {self.grid!r} is not beat or subdivision"
        assert self.step > 0 and self.t2 - self.t1 == self.step, (
            f"MetricMember: t1 {self.t1} -> t2 {self.t2} is not one {self.grid} ({self.step}) apart -- a member "
            f"is two grid points exactly one step apart")


@dataclass(frozen=True)
class VerticalPair:
    """One common offset of a voice pair where both voices sound (D013).

    The realised vertical the simultaneous-pair applicator
    (`for_simultaneous_pairs`) hands to a rule: the two sounding notes at
    offset `t`, the higher voice (`va`, lower index = upper staff)
    canonical-first. A rule that needs the previous vertical (parallels)
    walks consecutive items; a rule with run state (crossing) folds over
    the sequence. The context selection that produces these -- which voice
    pairs, which offsets, what is sounding -- lives in the applicator and
    nowhere else (docs/Tier3_Design/strasheela.md S2.3)."""
    va: int
    vb: int
    t:  Fraction
    na: Note
    nb: Note
