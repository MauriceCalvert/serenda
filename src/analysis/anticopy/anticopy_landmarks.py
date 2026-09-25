"""The LANDMARK report: where a composed piece sounds a source's pitch, in the same local function and frame role.

A landmark (`docs/Tier3_Design/cello_prelude_passage.md` S7.8, S10.1 fixes 4-5; the lessons critic's X2b,
widened) is a source passage that sounds the SAME ABSOLUTE PITCH, open or stopped, in the SAME LOCAL FUNCTION,
in the SAME FRAME ROLE as bars of ours. The pitch is a pedal, a pin, or the bass of a departure's applied
dominant; the local function is its degree in the key in force there -- the home key in the statement,
approach and arrival, the region in M1, M2, M3, M4 and the home pin -- MODE-FREE, so a parallel key matches (the
same pitch over the same tonic is the same degree). Four role classes: tonic pedal (statement, arrival),
departure applied dominant (the first bar of M1 and of the middle's later keys M3 and M4, its bass: each enters
its key on its own V over a free bass), region pedal (home, M2) and dominant pedal (the approach with the summit,
one hit). Each class fixes the chord the pitch sounds in, so pitch, key and class decide the function; and the
CLASS, not the role, decides which bars a passage's landmark covers (a departure its first bar, the dominant
pedal its whole run, every other class the passage) and that only a departure falls over a free bass.

One HIT is (our role, our bars, source, source bars), every matching row of one source joined. Ours are read
from the piece's `.trace` (the L1 Frame lines, and L1 Surface for a departure's bass); the sources' from the hand-read
table `data/anticopy/landmarks.yaml` (one reader; its `_readme.md` says where each row was read). REPORTED, not
HARD: the registered pieces' reports must equal their committed landmark lists (S7.13; hard stop 5).
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

import yaml

from analysis.anticopy.anticopy_sources import movement_name
from common.constants import _ROOT, KEY_PC, PITCH_CLASS_NAMES
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import parse_key

_TABLE = os.path.join(_ROOT, "data", "anticopy", "landmarks.yaml")
# The four role classes, each named once. A DEPARTURE falls over a free bass: its landmark is that bass on its first
# bar. The DOMINANT pedal's landmark is the whole V pedal run the passage opens. A tonic or region pedal's is the
# passage.
_TONIC, _DEPARTURE, _REGION, _DOMINANT = "tonic", "departure", "region", "dominant"
_CLASS_OF = {"statement": _TONIC, "arrival": _TONIC, "M1": _DEPARTURE, "M3": _DEPARTURE, "M4": _DEPARTURE,
             "home": _REGION, "M2": _REGION, "approach": _DOMINANT}
_ROW_KEYS = frozenset({"source", "role", "bars", "pitch", "key", "from"})
_MIDI_OCTAVE_OFFSET = 1     # MIDI 60 is C4: octave n begins at (n + 1) octaves
_PITCH = re.compile(r"^([A-G]#?)(\d)$")
_KEY = re.compile(r"^([A-G][#b]?) (major|minor)$")
_SPAN = re.compile(r"^(\S+) (?:(\S+) )?bars (\d+)-(\d+)")
_PASSAGE = re.compile(r"^(\S+) bars (\d+)-(\d+) (?:fall over (a free bass|\S+)|pin (?:open|stopped) (\S+),)")
_SURFACE = re.compile(r"^(\d+) (\S+)$")
_FREE_BASS = "a free bass"


@dataclass(frozen=True)
class Landmark:
    """A source's pitch in a role class over bars, in a key whose tonic pitch class is `tonic`."""
    source: str
    role: str
    bars: tuple[int, int]
    pitch: int
    tonic: int


@dataclass(frozen=True)
class Hit:
    """Our frame `role` over `ours` sounds `source`'s landmark at `theirs`."""
    role: str
    ours: tuple[int, int]
    source: str
    theirs: tuple[tuple[int, int], ...]


def midi_of(name: str) -> int:
    """A sharp-spelt pitch (`G2`, `D#3`), the trace's and the table's spelling, as MIDI."""
    match = _PITCH.match(name) if isinstance(name, str) else None
    assert match, f"{name!r} is not a sharp-spelt pitch like G2 or D#3"
    return (int(match.group(2)) + _MIDI_OCTAVE_OFFSET) * PITCH_CLASSES + PITCH_CLASS_NAMES.index(match.group(1))


def _landmark(row: object) -> Landmark:
    assert isinstance(row, dict) and set(row) == _ROW_KEYS, f"a landmark row holds exactly {sorted(_ROW_KEYS)}: {row!r}"
    assert row["role"] in set(_CLASS_OF.values()), f"{row!r}: role is one of {sorted(set(_CLASS_OF.values()))}"
    assert isinstance(row["from"], str) and row["from"].strip(), f"{row!r}: every row says where it was read (from:)"
    bars, key = row["bars"], _KEY.match(row["key"]) if isinstance(row["key"], str) else None
    assert isinstance(bars, list) and len(bars) == 2 and all(isinstance(b, int) for b in bars), f"{row!r}: bars [a, b]"
    assert 1 <= bars[0] <= bars[1], f"{row!r}: bars is [first, last], 1-based and in order"
    assert key and key.group(1) in KEY_PC, f"{row!r}: key is spelt like 'G major' or 'D# minor'"
    assert movement_name(row["source"]) == row["source"], f"{row!r}: source is a movement like 'BWV 1007/1'"
    return Landmark(source=row["source"], role=row["role"], bars=(bars[0], bars[1]), pitch=midi_of(row["pitch"]),
                    tonic=KEY_PC[key.group(1)])


def landmarks_from(doc: object) -> tuple[Landmark, ...]:
    """A landmark table's rows, each one refused unless it is exactly what the table's readme specifies."""
    assert isinstance(doc, dict) and isinstance(doc.get("landmarks"), list) and doc["landmarks"], (
        "a landmark table is a mapping whose `landmarks:` is a non-empty list of rows")
    return tuple(_landmark(row) for row in doc["landmarks"])


def load_landmarks() -> tuple[Landmark, ...]:
    with open(_TABLE, encoding="utf-8") as handle:
        return landmarks_from(yaml.safe_load(handle))


def _entries(trace: str, prefix: str) -> list[str]:
    found = [line[len(prefix):] for line in trace.splitlines() if line.startswith(prefix)]
    assert len(found) == 1, f"the trace carries {len(found)} '{prefix.strip()}' lines, not one"
    return found[0].split(" | ")


def placed_roles(trace: str) -> tuple[tuple[str, tuple[int, int], int, int], ...]:
    """Our (role, bars, pitch, tonic pitch class of the key in force) per landmark-bearing passage of the trace."""
    keys = [_SPAN.match(entry) for entry in _entries(trace, "L1 Frame keys: ")]
    pedals = [_SPAN.match(entry) for entry in _entries(trace, "L1 Frame pedals: ")]
    surface = {int(m.group(1)): min(midi_of(p) for p in m.group(2).split("-"))
               for m in (_SURFACE.match(entry) for entry in _entries(trace, "L1 Surface: ")) if m}
    placed = []
    for entry in _entries(trace, "L1 Frame passages: "):
        match = _PASSAGE.match(entry)
        assert match and match.group(1) in _CLASS_OF, f"a frame passage the landmark reader does not know: {entry!r}"
        role, first, last = match.group(1), int(match.group(2)), int(match.group(3))
        kind, free = _CLASS_OF[role], match.group(4) == _FREE_BASS
        assert free == (kind == _DEPARTURE), (
            f"only a departure-class passage ({sorted(r for r, k in _CLASS_OF.items() if k == _DEPARTURE)}) falls "
            f"over a free bass, and it always does: {entry!r}")
        pitch = surface[first] if free else midi_of(match.group(4) or match.group(5))
        dominant = [(int(p.group(3)), int(p.group(4))) for p in pedals
                    if p and p.group(1) == "V" and int(p.group(3)) == first]
        bars = {_DEPARTURE: (first, first), _DOMINANT: dominant[0] if dominant else None}.get(kind, (first, last))
        assert bars, f"the trace's V pedal does not begin with the approach at bar {first}"
        tonic = [parse_key(k.group(2))[0] for k in keys if k and int(k.group(3)) <= first <= int(k.group(4))]
        assert len(tonic) == 1, f"bar {first} lies in {len(tonic)} of the trace's key spans, not one"
        placed.append((role, bars, pitch, tonic[0]))
    return tuple(placed)


def landmark_hits(*, trace: str, table: tuple[Landmark, ...], sources: frozenset[str]) -> tuple[Hit, ...]:
    """Every hit of the trace's piece against the table's rows for `sources`, in passage order, then by source."""
    hits = []
    for role, bars, pitch, tonic in placed_roles(trace):
        rows = [r for r in table if r.source in sources and r.role == _CLASS_OF[role] and r.pitch == pitch
                and r.tonic == tonic]
        hits.extend(Hit(role=role, ours=bars, source=s, theirs=tuple(sorted(r.bars for r in rows if r.source == s)))
                    for s in sorted({r.source for r in rows}))
    return tuple(hits)
