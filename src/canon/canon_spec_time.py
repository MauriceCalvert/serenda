# Duration convention: whole-note units.

"""Time-structure and solver parsing for the canon v2 block (spec section 2, design
sections 3.3, 4.3). Split from `canon_spec_parse` (M008): the time shape and the
search weights, each defensive against faulty external data.
"""

from math import gcd

from common.constants import CANON_DEFAULT_BODY_CYCLES, CANON_SOLVER_DEFAULTS
from common.domain_canon import SolverWeights, TimeStructure

_SEMITONES_PER_OCTAVE = 12


def _int_field(*, raw: object, field: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool), (
        f"canon {field} must be an integer, got {raw!r}"
    )
    return raw


def _cycles_for(*, raw: dict, mode: str, step: int) -> int:
    """The number of turns: explicit `cycles`, or (a spiral only) the least turn count
    that returns the key home (12 / gcd(step, 12))."""
    if "cycles" in raw:
        return _int_field(raw=raw["cycles"], field="time_structure.cycles")
    assert mode == "spiral", (
        f"a {mode} time_structure needs an explicit `cycles`; only a spiral derives it"
    )
    assert step != 0 and step % _SEMITONES_PER_OCTAVE != 0, (
        f"a spiral with step_semitones {step} does not rise (it is periodic); give a "
        f"nonzero step that is not a whole octave, or set mode: periodic with `cycles`"
    )
    return _SEMITONES_PER_OCTAVE // gcd(abs(step), _SEMITONES_PER_OCTAVE)


def time_structure_from_block(
    *, raw: object, sections: int, exchange: tuple[tuple[int, ...], ...],
) -> TimeStructure:
    """Build the TimeStructure from the `time_structure:` sub-block plus the canon-level
    `sections`/`exchange`. An `open` structure ignores cycle/step; periodic and spiral
    read them."""
    assert isinstance(raw, dict) and "mode" in raw, (
        f"canon time_structure must be a mapping with a `mode`, got {raw!r}"
    )
    mode = str(raw["mode"])
    body_cycles = _int_field(
        raw=raw.get("body_cycles", CANON_DEFAULT_BODY_CYCLES),
        field="time_structure.body_cycles")
    if mode == "open":
        return TimeStructure(
            mode="open", cycle_bars=0, step_semitones=0, cycles=1, body_cycles=body_cycles,
            sections=sections, exchange=exchange,
        )
    step = _int_field(raw=raw.get("step_semitones", 0), field="time_structure.step_semitones")
    return TimeStructure(
        mode=mode,
        cycle_bars=_int_field(raw=raw.get("cycle_bars"), field="time_structure.cycle_bars"),
        step_semitones=step, cycles=_cycles_for(raw=raw, mode=mode, step=step),
        body_cycles=body_cycles, sections=sections, exchange=exchange,
    )


def solver_from_block(*, raw: object) -> SolverWeights:
    """The solver weights: the constants default, overlaid by a `solver:` block's keys."""
    base: dict[str, float] = dict(CANON_SOLVER_DEFAULTS)
    assert raw is None or isinstance(raw, dict), (
        f"canon `solver` must be a mapping of weights, got {raw!r}"
    )
    unknown = set(raw or {}) - set(base)
    assert not unknown, (
        f"unknown canon.solver key(s) {sorted(unknown)}; the keys are {sorted(base)}"
    )
    base.update(raw or {})
    return SolverWeights(
        node_budget=int(base["node_budget"]), w_clash=float(base["w_clash"]),
        w_arch=float(base["w_arch"]), w_fidelity=float(base["w_fidelity"]),
        max_fast_run=int(base["max_fast_run"]),
    )
