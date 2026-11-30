"""A placed thematic line, timed in felt beats and seated as intervals from one root."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class GestureTone:
    offset: Fraction
    length: Fraction
    interval: int


@dataclass(frozen=True)
class ItineraryLine:
    role: str
    voice: int
    start: Fraction
    root: int
    tones: tuple[GestureTone, ...]
    scale: Fraction
