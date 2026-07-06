"""Harmonic-sequence engines (A003: engines are DATA in ``engines.yaml``).

An engine is a diatonic circle of chords the figure's cell rides, so strong-beat
consonance is automatic (fortspinnung_operator.md). S1 ships the descending-
fifths engine (the BWV 784 model); the library grows in engines.yaml, each
engine grounded in a dissected bach.db exemplar. The diatonic triad math the
circle resolves to lives in ``scale.py``.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

_ENGINES_PATH: Path = Path(__file__).resolve().parent / "engines.yaml"
_CACHE: dict[str, object] = {}


@dataclass(frozen=True)
class EngineStep:
    """One chord of an engine's circle: the diatonic degree (1-7) its triad is
    built on, plus an optional PINNED BASS scale degree and a FOLLOW flag.

    A plain root-position wheel leaves ``bass`` None (the voicing is free --
    the S1 behaviour); a stepwise/rosalia engine pins each step's bass to spell
    the descending line, and a pedal engine pins every step to the same degree.
    The pin binds whichever voice is in the LOW register at that chord.

    ``follow`` marks a chord that CONTINUES a sequence: the running figure
    seats one diatonic step below its previous seat instead of re-anchoring --
    the exact per-unit cell transposition of the BWV 779 rosalia (verified:
    12/12 notes transposed down one step per bar, bars 21-22).

    ``seventh`` stacks the diatonic 7th onto the triad (1-3-5-7): the dominant/
    diminished sevenths the rosalia (779: C7-B(o)7-A7-Gm7-F7) and the pedal
    (846: G7 / V7sus4) actually ride -- the 7th is the dissonance that drives
    each resolution, absent from a bare triad."""

    degree: int
    bass: int | None
    follow: bool = False
    seventh: bool = False


@dataclass(frozen=True)
class Engine:
    """A harmonic-sequence rule: the ordered chords its circle visits.

    ``spinning`` (engines.yaml, required there) classifies the engine for
    journey-leg legality (prelude_refactor_plan.md section 9.1): a spinning
    engine sequences onward and may carry any leg; a cadential oscillator
    (False) is legal only as the OPENING leg -- anywhere later it would
    manufacture interior closes. The dataclass default (True) serves
    hand-built test engines; external data must declare it."""

    name: str
    circle: tuple[EngineStep, ...]
    spinning: bool = True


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


def parse_step(name: str, raw: object) -> EngineStep:
    """One circle entry from YAML (defensive: external data). A plain int is a
    root-position chord with a free bass; a mapping ``{chord: d, bass: b,
    follow: bool}`` pins the bass to scale degree ``b`` (inversions / stepwise
    lines / pedals) and/or marks a sequence-continuation chord (``follow``)."""
    if isinstance(raw, int):
        assert 1 <= raw <= 7, f"engine {name!r}: circle degree must be in 1-7, got {raw!r}"
        return EngineStep(degree=raw, bass=None)
    assert isinstance(raw, dict) and "chord" in raw, (
        f"engine {name!r}: circle entry must be an int degree or a mapping "
        f"with a 'chord' key (optional 'bass', 'follow', 'seventh'), got {raw!r}"
    )
    assert set(raw) <= {"chord", "bass", "follow", "seventh"}, (
        f"engine {name!r}: a mapping circle entry takes only the keys "
        f"'chord', 'bass', 'follow', 'seventh'; got {sorted(raw)}"
    )
    chord, bass = raw["chord"], raw.get("bass")
    follow, seventh = raw.get("follow", False), raw.get("seventh", False)
    assert isinstance(chord, int) and 1 <= chord <= 7, (
        f"engine {name!r}: 'chord' must be an int degree in 1-7, got {chord!r}"
    )
    assert bass is None or (isinstance(bass, int) and 1 <= bass <= 7), (
        f"engine {name!r}: 'bass' must be an int scale degree in 1-7, got {bass!r}"
    )
    assert isinstance(follow, bool), (
        f"engine {name!r}: 'follow' must be a bool, got {follow!r}"
    )
    assert isinstance(seventh, bool), (
        f"engine {name!r}: 'seventh' must be a bool, got {seventh!r}"
    )
    return EngineStep(degree=chord, bass=bass, follow=follow, seventh=seventh)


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
    spinning = entry.get("spinning")
    assert isinstance(spinning, bool), (
        f"engine {name!r}: 'spinning' must be declared as a bool (true = sequences "
        f"onward, any leg; false = cadential oscillator, opening leg only -- "
        f"prelude_refactor_plan.md 9.1), got {spinning!r}"
    )
    return Engine(name=name, circle=tuple(parse_step(name, s) for s in circle),
                  spinning=spinning)


def yaml_section(key: str) -> object:
    """A top-level engines.yaml section by ``key`` (None when absent) -- the
    public seam the planner's data loaders (plan_data.py) parse from."""
    return _data().get(key)


def engine_names() -> tuple[str, ...]:
    """All engines defined in ``engines.yaml``, sorted (for CLI choices)."""
    engines = _data()["engines"]
    assert isinstance(engines, dict) and engines, (
        f"{_ENGINES_PATH}: 'engines' must be a non-empty mapping, got {engines!r}"
    )
    return tuple(sorted(engines))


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
