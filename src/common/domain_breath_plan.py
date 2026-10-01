"""The BREATH PLAN: every phrase end a spun piece's walk considered and the breaths it took (stage BR, the BR design's
S3.2 and S8) -- the record the `L2br` trace lines print, carried on the plan (`PlanSpans.breath_plan` ->
`FormalPlan.breath_plan`) so the device schedule's trace tree, which is re-derived from the frozen plan after the
render (and replaces the flat decision lines), prints the same lines the arch's flat trace does.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants_breath import BREATH_KINDS, BREATH_TIER_PLAIN
from common.domain_breath import BreathSite, PhraseBreath


@dataclass(frozen=True)
class PhraseEndVerdict:
    """One phrase end, as the walk saw it: its kinds and chord, its site where it is suitable (else why not), and the
    walk's verdict on it (it breathes, it is passed for a comma, or it falls before 30 s of motion). *comma_why*: why
    the plan's own V -> I there breathes plain and not as a comma (BR.1b: an upper runner's seats disagree), else
    None."""
    bar: int
    kinds: frozenset[str]
    chord: str                        # W's chord: "<numeral> in <local key>"
    site: BreathSite | None           # its tier and geometry where suitable
    why: str | None                   # why it is unsuitable, None where it is suitable
    verdict: str                      # the walk's verdict
    comma_why: str | None = None      # why its V -> I is no comma (a plain site only), None where nothing is refused

    def __post_init__(self) -> None:
        assert self.kinds and self.kinds <= BREATH_KINDS and (self.site is None) == (self.why is not None), (
            f"phrase end b{self.bar}: kinds {sorted(self.kinds)} within {sorted(BREATH_KINDS)}, and exactly one of a "
            f"site ({self.site is not None}) and a reason it is unsuitable ({self.why!r})")
        assert self.comma_why is None or (self.site is not None and self.site.tier == BREATH_TIER_PLAIN), (
            f"phrase end b{self.bar}: a refused comma ({self.comma_why!r}) breathes plain, so only a plain site "
            f"carries the reason")
        assert self.site is None or (self.site.bar == self.bar and self.site.kinds == self.kinds), (
            f"phrase end b{self.bar}: its site is bar {self.site.bar if self.site else None}'s")


@dataclass(frozen=True)
class BreathPlan:
    """A spun piece's breath plan at the brief's one clock (*tempo_bpm*, *metre*, the felt beat): every phrase end in
    time order with its verdict, the breaths taken, and *motion_end*, the body's last barline, where the last stretch
    of motion ends."""
    tempo_bpm: int
    metre: tuple[int, int]
    felt: Fraction
    motion_end: Fraction
    ends: tuple[PhraseEndVerdict, ...]
    breaths: tuple[PhraseBreath, ...]

    def __post_init__(self) -> None:
        bars = [end.bar for end in self.ends]
        assert bars == sorted(set(bars)), f"the phrase ends {bars} are not in time order, each once"
        sites = {end.bar: end.site for end in self.ends if end.site is not None}
        assert all(b.bar in sites and b.landing == sites[b.bar].landing for b in self.breaths), (
            f"breaths at bars {[b.bar for b in self.breaths]} are not all suitable phrase ends {sorted(sites)}")
        assert all(a.barline <= b.landing for a, b in zip(self.breaths, self.breaths[1:])), (
            f"the breaths at bars {[b.bar for b in self.breaths]} overlap or are out of time order")
