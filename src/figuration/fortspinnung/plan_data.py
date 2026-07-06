"""The planner's data loaders (A003: the ending and the connectors are DATA
in ``engines.yaml``; see prelude_planner_design.md sections 4d and 4f).

Split from ``engine.py`` (M008): this module owns the PLANNER's vocabulary --
the doorstep lock the final key rides before the PAC, and the Monte/Fonte
bridge motors -- parsed through the engine module's public YAML seam."""

from dataclasses import dataclass

from figuration.fortspinnung.engine_library import EngineStep, parse_step, yaml_section


@dataclass(frozen=True)
class Connector:
    """A bridge motor (engines.yaml ``connectors``): a leaning-chord cell
    replicated across keys stepping ``semitones`` per cell, one cell per mode
    in ``modes`` (the local tonic quality), the last cell landing on the
    destination -- Monte climbs (+2), Fonte falls (-2, minor then major)."""

    name: str
    cell: tuple[EngineStep, ...]
    semitones: int
    modes: tuple[str, ...]


def load_ending_lock() -> tuple[EngineStep, ...]:
    """The doorstep-lock steps (engines.yaml ``ending.lock``) -- the Ponte the
    planner appends in the final key before the PAC close (defensive)."""
    ending = yaml_section("ending")
    assert isinstance(ending, dict) and "lock" in ending, (
        "engines.yaml: missing 'ending.lock' -- the planner's doorstep lock "
        "(prelude_planner_design.md section 4f) must be defined as data"
    )
    lock = ending["lock"]
    assert isinstance(lock, list) and lock, (
        f"engines.yaml: 'ending.lock' must be a non-empty list of steps, got {lock!r}"
    )
    return tuple(parse_step("ending.lock", s) for s in lock)


def load_connector(name: str) -> Connector:
    """The named connector from ``engines.yaml`` (defensive: external data)."""
    connectors = yaml_section("connectors")
    assert isinstance(connectors, dict) and name in connectors, (
        f"engines.yaml: connector {name!r} not defined "
        f"(have {sorted(connectors) if isinstance(connectors, dict) else 'none'})"
    )
    c = connectors[name]
    assert isinstance(c, dict) and set(c) == {"cell", "semitones", "modes"}, (
        f"connector {name!r}: must be a mapping with exactly 'cell', 'semitones' "
        f"and 'modes', got {c!r}"
    )
    cell, semitones, modes = c["cell"], c["semitones"], c["modes"]
    assert isinstance(cell, list) and cell, (
        f"connector {name!r}: 'cell' must be a non-empty list of steps, got {cell!r}"
    )
    assert isinstance(semitones, int) and semitones != 0, (
        f"connector {name!r}: 'semitones' must be a nonzero int, got {semitones!r}"
    )
    assert (isinstance(modes, list) and modes
            and all(m in ("major", "minor") for m in modes)), (
        f"connector {name!r}: 'modes' must be a non-empty list of major|minor "
        f"(one local-tonic quality per cell), got {modes!r}"
    )
    return Connector(name=name, cell=tuple(parse_step(name, s) for s in cell),
                     semitones=semitones, modes=tuple(modes))
