"""Harmonic-sequence engines + diatonic triad math (A003: engines are DATA in
``engines.yaml``).

S1 ships the descending-fifths engine (the BWV 784 model): a diatonic circle
of chord roots the figure's cell rides, so strong-beat consonance is automatic
(fortspinnung_operator.md). Triads are built on the MAJOR / HARMONIC-MINOR
scale of the home key -- the exact pitch-class arithmetic the S1 probe proved
"pure Bach". This is deliberately NOT ``theory.harmony.degrees_to_midi`` (which
is natural-minor and degree-indexed): the figure rides absolute chord-tone
pitch classes on a register ladder, not scale degrees. The degree-based bridge
to the shared realisation is a later (wiring) concern.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

# Chromatic offsets of the seven scale degrees from the tonic. Harmonic minor
# (raised 7th, ``11``) so the dominant triad carries its leading tone.
_MAJOR: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
_MINOR_HARMONIC: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 11)

_ENGINES_PATH: Path = Path(__file__).resolve().parent / "engines.yaml"
_CACHE: dict[str, object] = {}


@dataclass(frozen=True)
class Engine:
    """A harmonic-sequence rule: the diatonic scale degrees (1-7) its chord
    roots visit, in order."""

    name: str
    circle: tuple[int, ...]


@dataclass(frozen=True)
class RegisterProfile:
    """The calibrated register + ladder-width recipe (see engines.yaml)."""

    soprano_anchor: int
    arch: int
    ladder_half: int
    bass_base: int
    bass_anchor: int
    leap_threshold: int
    leap_reach: int
    step_reach: int


def _data() -> dict:
    if "data" not in _CACHE:
        assert _ENGINES_PATH.exists(), f"fortspinnung engines missing: {_ENGINES_PATH}"
        raw = yaml.safe_load(_ENGINES_PATH.read_text(encoding="ascii"))
        assert isinstance(raw, dict), f"{_ENGINES_PATH}: top level must be a mapping"
        for key in ("engines", "registers", "head_selector"):
            assert key in raw, f"{_ENGINES_PATH}: missing top-level key {key!r}"
        _CACHE["data"] = raw
    return _CACHE["data"]  # type: ignore[return-value]


def load_engine(name: str) -> Engine:
    """The named engine from ``engines.yaml`` (defensive: external data)."""
    engines = _data()["engines"]
    assert isinstance(engines, dict), f"{_ENGINES_PATH}: 'engines' must be a mapping, got {engines!r}"
    assert name in engines, f"{_ENGINES_PATH}: engine {name!r} not defined (have {sorted(engines)})"
    entry = engines[name]
    assert isinstance(entry, dict) and "circle" in entry, (
        f"{_ENGINES_PATH}: engine {name!r} must be a mapping with a 'circle', got {entry!r}"
    )
    circle = entry["circle"]
    assert isinstance(circle, list) and circle, (
        f"engine {name!r}: circle must be a non-empty list, got {circle!r}"
    )
    assert all(isinstance(d, int) and 1 <= d <= 7 for d in circle), (
        f"engine {name!r}: circle degrees must be ints in 1-7, got {circle!r}"
    )
    return Engine(name=name, circle=tuple(circle))


def load_register(name: str) -> RegisterProfile:
    """The named register profile from ``engines.yaml`` (defensive)."""
    registers = _data()["registers"]
    assert isinstance(registers, dict), f"{_ENGINES_PATH}: 'registers' must be a mapping, got {registers!r}"
    assert name in registers, f"{_ENGINES_PATH}: register {name!r} not defined (have {sorted(registers)})"
    r = registers[name]
    assert isinstance(r, dict), f"register {name!r}: must be a mapping, got {r!r}"
    fields = ("soprano_anchor", "arch", "ladder_half", "bass_base", "bass_anchor",
              "leap_threshold", "leap_reach", "step_reach")
    for f in fields:
        assert f in r, f"register {name!r}: missing field {f!r}"
        assert isinstance(r[f], int), f"register {name!r}: field {f!r} must be an integer, got {r[f]!r}"
    return RegisterProfile(**{f: r[f] for f in fields})


def head_selector() -> dict:
    """The shipped head-selection criteria (archetype / running-16th / notes)."""
    sel = _data()["head_selector"]
    assert isinstance(sel, dict), f"{_ENGINES_PATH}: head_selector must be a mapping, got {sel!r}"
    notes = sel.get("notes")
    assert isinstance(notes, list) and notes and all(isinstance(n, int) for n in notes), (
        f"{_ENGINES_PATH}: head_selector.notes must be a non-empty list of ints, got {notes!r}"
    )
    return sel


def scale_pcs(key_pc: int, mode: str) -> tuple[int, ...]:
    """The seven pitch classes of ``key_pc``'s scale (major / harmonic minor)."""
    assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
    offs = _MAJOR if mode == "major" else _MINOR_HARMONIC
    return tuple((key_pc + x) % 12 for x in offs)


def triad(key_pc: int, mode: str, degree: int) -> tuple[frozenset[int], int]:
    """The (pitch-class set, root pitch class) of the diatonic triad on
    ``degree`` (1-7) of ``key_pc``'s scale -- stacked thirds 1-3-5."""
    sp = scale_pcs(key_pc, mode)
    i = degree - 1
    return frozenset({sp[i % 7], sp[(i + 2) % 7], sp[(i + 4) % 7]}), sp[i % 7]
