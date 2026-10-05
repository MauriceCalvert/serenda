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
from common.domain_realisation import Owner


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
    # The KEY this note's (pitch, degree) was minted in -- the STATION key, which is the key the
    # plan sounds at this onset and need NOT be the piece's home key (#0411: a woven block is a
    # REAL transposition to its station, not a diatonic rotation inside the home scale). Empty on
    # a note whose minter named no key; ``to_notes`` then falls back to the caller's key, which
    # keeps the grid-free frame/prototype path byte-identical.
    local_key: str = ""
    # The semitones the minter added to the natural pitch (``weave_place.realize_line``: a tonal answer's one-note
    # repair), so the record reads the ficta the producer applied instead of inferring it from the pitch.
    ficta: int = 0
    # The planned fact that placed this note (``common.domain_realisation``), stamped where the search accepts its
    # block (``weave_record.owned``); None until then.
    owner: Owner | None = None

    @property
    def off(self) -> Fraction:
        return self.onset + self.duration


def to_notes(placed: list[Placed], key: str) -> list[Note]:
    """The ``common.domain.Note`` surface the gate and the writer read (provenance dropped). Each
    note carries the key it was MINTED in (``Placed.local_key``), so the speller letters a station's
    degree in that station's own key instead of re-deriving it from the home key (L017 single source
    of truth, finding #0179); ``key`` is the fallback for a note minted without one."""
    return [Note(pitch=p.pitch, onset=p.onset, duration=p.duration, voice=p.voice,
                 degree=p.degree, local_key=p.local_key or key) for p in placed]


def last_pitches(placed: list[Placed]) -> dict[int, int]:
    """Each voice's LAST sounding pitch in ``placed`` -- the note that voice's line continues from
    when the next block is laid. The dwell law reads it (finding #0430): a device's FIRST held tone
    is drawn nearest its voice's own previous note and within an octave of it, so the hold sits in
    the line's register instead of at the floor of its lane. A voice that has not sounded yet is
    absent, and the dwell then falls back to the lane's lowest-first order (the tables' own path,
    which has no surface in front of it)."""
    latest: dict[int, tuple[Fraction, int]] = {}
    for p in placed:
        if p.voice not in latest or p.onset > latest[p.voice][0]:
            latest[p.voice] = (p.onset, p.pitch)
    return {voice: pitch for voice, (_, pitch) in latest.items()}


def overlaps(prefix: list[Placed], block: list[Placed]) -> frozenset[tuple]:
    """The notes of *block* that sound in a part *prefix* still sounds there (a part is monophonic), keyed
    ("voice_overlap", onset, (voice,)) -- empty when the block can follow the prefix."""
    return frozenset(("voice_overlap", b.onset, (b.voice,)) for b in block for a in prefix
                     if a.voice == b.voice and a.onset < b.off and b.onset < a.off)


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
