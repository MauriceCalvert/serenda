# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The realizer's working note -- a placed pitch with its transport provenance.

``check_piece`` and the .mid writer speak ``common.domain.Note`` (no provenance); the weave
planner needs to know which material minted each note (which line, whether it bears the subject)
to measure the subject-bearer rotation and to name a fault's block. ``Placed`` carries that
provenance beside the realised pitch; ``to_notes`` drops it at the gate/render boundary.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note


@dataclass(frozen=True)
class Placed:
    """A realised note plus provenance. ``role`` is the material identity ('S', 'CS1', 'CS2',
    'S[3:8]', 'dwell', 'clausula'); ``prov`` is the human trace naming the block."""
    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int
    degree: int
    role: str
    prov: str

    @property
    def off(self) -> Fraction:
        return self.onset + self.duration


def to_notes(placed: list[Placed], key: str) -> list[Note]:
    """The ``common.domain.Note`` surface the gate and the writer read (provenance dropped)."""
    return [Note(pitch=p.pitch, onset=p.onset, duration=p.duration, voice=p.voice,
                 degree=p.degree, local_key=key) for p in placed]


def surface_sorted(placed: list[Placed]) -> list[Placed]:
    """Canonical order (onset, voice, pitch), asserting a voice is monophonic: no two notes of
    one voice share an onset and none overlaps its successor."""
    out: list[Placed] = sorted(placed, key=lambda p: (p.onset, p.voice, p.pitch))
    by_voice: dict[int, list[Placed]] = {}
    for p in out:
        assert p.duration > 0, f"non-positive duration at {p.onset} v{p.voice}: {p.prov}"
        by_voice.setdefault(p.voice, []).append(p)
    for voice, ps in by_voice.items():
        for a, b in zip(ps, ps[1:]):
            assert a.off <= b.onset, (
                f"voice {voice} overlap: {a.prov}@{a.onset} runs into {b.prov}@{b.onset}")
    return out
