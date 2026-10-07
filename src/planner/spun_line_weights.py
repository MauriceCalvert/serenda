"""The WEIGHTS of the second voice's solve (`planner.spun_line_tiers` holds its terms; figure_memory.md S4.2):
one finite weighted sum in ONE unit, "one checker warning" (the out-of-the-rut rulings, 2026-10-07;
workflow/todo.md "Gather the generators' COST terms").

A weight is the unit or a corpus measurement, never tuned by ear (the todo's guard). Three bases, `BASIS` per term:

| basis | terms | weight |
|---|---|---|
| `unit` -- the term IS a checker warning, or the one cause of it | `d013` (parallel_perfect), `class` (metric_parallels / beat_octaves), `pinned` (chord_not_stated / unrooted_arrival: the plan's root left), `role` (unrooted_arrival: a breath landing off its member), `apex` (the register plan's apex, C3 S2.2: a planned structural fact the checker cannot see) | `UNIT` |
| `bach` -- Bob- or design-named, no checker kind | `repeat`, `tritone`, `pdiss` (a parallel second / seventh, Bob's b30 of arch Bb_1021), `leap` (graded by size, below), `persist`, `contrary`, `seesaw`, `diss`, `perf`, `hidden`, `attack`, `sits`, `shape`, `rub` (a semitone against a figure note sounding over the note: no checker kind -- `exposed_second_over_sustain` needs an attacked second left by leap), `clear` (inside the figure's audible gap, #0264: no crossing) | `UNIT x min(1, r(parallel_perfect) / r(term))`: Bach's own rate of the term against his rate of the unit's kind, read on the 2-part inventions (`data/mined/inventions/spun_cost_rates.yaml`, `tools/mine_spun_cost_rates.py`) |
| `move` -- a plan fact or a size, read at every opportunity | `lane`, `floor`, `contour`, `want` (per note), `step` (per diatonic step of a move) | `UNIT x r(parallel_perfect)`: the price of a term Bach would write at EVERY opportunity, the least a `bach` term can cost |
| `tie` -- M1w's last tie-break, never a price | `seat` (per diatonic position from the seat) | 1 point: no span's total can outweigh one point of any other term |

So a parallel fifth costs what Bach's parallels cost, and a term he writes a hundred times as often costs a hundredth
of it; a run of small costs can now outweigh one large one, which the old lexicographic tiers (65536^k, survey
2026-10-07 S3 item 4) never let happen. `d013` is the TOP cost, never exceeded: every `bach` weight is capped at it.

**ONE leap cost** (his answer 7, 2026-10-07): a move wider than its family's step cap pays `leap(s) = unit x min(1,
r(parallel_perfect) / S(s))`, S(s) Bach's share of moves of s diatonic steps or more (the mined `leap` table) -- so
a ninth costs what Bach's ninths cost against his parallels, a thirteenth a whole unit. It replaces the three
overlapping patches Bob's bars had grown (`tier` beyond the cap, `compound` beyond the octave with its eleventh at
a hand-over, `octave_carry`, B_006 b28): an octave carried a second octave pays two octave leaps. The cap is the
family's (`LineProfile.max_step`: a sixth, the bass an octave); a HAND-OVER join -- a hand taking a new role, not a
leap in a line (Bb_1010 b25, Bb_8 b12) -- is priced only beyond an eleventh.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from common.constants_root import MINED_DIR

# ONE checker warning, in integer points (the solve stays in exact integer arithmetic). Large enough that the `tie`
# term's span total (a span's summed distance from its seat, well under a thousand positions) stays under one point
# of the cheapest priced term (`move`, UNIT x r(parallel_perfect)).
UNIT: int = 10_000_000
RATES_PATH: Path = MINED_DIR / "inventions" / "spun_cost_rates.yaml"
_RATES_SCHEMA: str = "spun_cost_rates/1"
BASIS_UNIT: str = "unit"
BASIS_BACH: str = "bach"
BASIS_MOVE: str = "move"
BASIS_TIE: str = "tie"
BASIS: dict[str, str] = {
    **dict.fromkeys(("d013", "class", "pinned", "role", "apex"), BASIS_UNIT),
    **dict.fromkeys(("repeat", "tritone", "pdiss", "persist", "contrary", "seesaw", "diss", "perf", "hidden", "attack",
                     "sits", "shape", "rub", "clear"), BASIS_BACH),
    **dict.fromkeys(("lane", "floor", "contour", "want", "step"), BASIS_MOVE),
    "seat": BASIS_TIE,
}


def weights(*, path: Path = RATES_PATH) -> dict[str, int]:
    """Every term's weight in points (module docstring), its `bach` and `move` terms read from Bach's rates at
    *path*; refused where the table is not the miner's, or names no rate a `bach` term needs."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and raw.get("schema") == _RATES_SCHEMA, (
        f"{path}: not a {_RATES_SCHEMA} table -- re-mine it with tools/mine_spun_cost_rates.py")
    unit_rate = raw["unit"]["rate"]
    assert isinstance(unit_rate, float) and 0 < unit_rate < 1, f"{path}: the unit's rate {unit_rate!r} is no rate"
    terms = raw["terms"]
    out: dict[str, int] = {}
    for name, basis in BASIS.items():
        if basis == BASIS_UNIT:
            out[name] = UNIT
            continue
        if basis == BASIS_TIE:
            out[name] = 1
            continue
        if basis == BASIS_MOVE:
            out[name] = round(UNIT * unit_rate)
            continue
        assert name in terms and isinstance(terms[name].get("rate"), (int, float)) and terms[name]["rate"] >= 0, (
            f"{path}: no Bach rate for the `{name}` term -- re-mine with tools/mine_spun_cost_rates.py")
        rate: float = float(terms[name]["rate"])
        out[name] = UNIT if rate <= unit_rate else round(UNIT * unit_rate / rate)
    assert all(0 < w <= UNIT for w in out.values()), f"{path}: a weight outside (0, UNIT]: {out}"
    return out


def leap_weights(*, path: Path = RATES_PATH) -> tuple[int, ...]:
    """The one leap cost per diatonic size, `unit x min(1, r(parallel_perfect) / S(s))` (module docstring), its last
    entry every larger move; refused where the table carries no survival row per size."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    unit_rate: float = raw["unit"]["rate"]
    survival = raw.get("leap", {}).get("survival")
    assert isinstance(survival, dict) and survival and sorted(survival) == list(range(len(survival))), (
        f"{path}: no `leap.survival` row per size 0..n -- re-mine with tools/mine_spun_cost_rates.py")
    return tuple(UNIT if share <= unit_rate else round(UNIT * unit_rate / share)
                 for share in (float(survival[s]) for s in range(len(survival))))


W: dict[str, int] = weights()
LEAP: tuple[int, ...] = leap_weights()
# The step caps: a peer move wider than a sixth (diatonic positions), #0278's near tier; the bass: beyond an octave.
PEER_MAX_STEP: int = 5
BASS_MAX_STEP: int = 7
# A hand-over join is a leap only beyond an eleventh (M1w.3).
HAND_OVER_MAX_STEP: int = 10
