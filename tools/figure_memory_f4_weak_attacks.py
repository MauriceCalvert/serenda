"""figure_memory_f4_weak_attacks -- M1.0 item F4, the slower voice's weak attacks (figure_memory.md sec 2.1 F4).

Reads the registered `read` population (prel2fig) and, staged apart, its POST-HOC `sensitivity` (accepted_2v_
preludes) through F4's reader (`figure_memory_f4_surface`) and statistic (`figure_memory_f4_attacks`), and stages
per movement and per population: the weak attacks, their ranks, the held dissonances and the held-and-unresolved
ones, over all weak attacks and at a weak beat, each per 100 bars. Context, never a target.

THE REPRODUCTION (a stop): the `read` population must reproduce the beat-parallels archive's values, registered
as `prior` (c2b_bach/report.txt, report2.txt), each at the precision the prior is WRITTEN in -- an integer
exactly, a decimal to its written places (0.246 to three, the printed 24.6%; 18.15 to two). Any mismatch writes
nothing: the reader or the corpus moved, and the per-movement rows diff against report.txt's per-work table.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Callable, Mapping

from figure_memory_corpus import FmMovement
from figure_memory_f4_attacks import COUNTS, weak_tallies
from figure_memory_f4_surface import Surface, per_100_bars, surfaces
from figure_memory_item import Corpus, ItemCheck, ItemResult

NAME = "f4_weak_attacks"
_ARCHIVE = "D:/projects/serenda-wt/_archive/beat-parallels/c2b_bach"    # dies at M1.2: harvested here
DEFINITIONS: dict[str, str] = {
    "upper and lower voice (higher mean midi), top-note convention": f"{_ARCHIVE}/bach_run.py:72, gcore.py:101-111",
    "slower voice per bar (fewer distinct onsets; a tie names none)": f"{_ARCHIVE}/gcore.py:220-234",
    "weak attack (slower onset, faster sounding, not is_strong_beat_onset)": f"{_ARCHIVE}/gcore.py:159-177, 236-244",
    "rank imperfect / perfect / dissonant": f"{_ARCHIVE}/gcore.py:152-156, report2.py:23-31",
    "held (dissonant, outlasts the faster voice's next onset)": f"{_ARCHIVE}/gcore.py:178-190, report.py:46",
    "held and not resolved by the faster voice's step into a consonance": (
        f"{_ARCHIVE}/gcore.py:188-192, report.py:57-59"),
    "at a weak beat (on the beat grid)": f"{_ARCHIVE}/gcore.py:174",
    "bars (last note end / bar length), per 100 bars": f"{_ARCHIVE}/gcore.py:216-217, report.py:23-24",
}
_TEXT = ("source", "population", "precision", "as_written")    # the prior's keys that carry no value
_PRIOR_READS: dict[str, Callable[[Mapping[str, object]], float]] = {
    "bars": lambda p: p["bars"],
    "weak_attacks": lambda p: p["all"]["weak"],
    "dissonant": lambda p: p["all"]["dissonant"],
    "dissonant_share": lambda p: p["all"]["dissonant"] / p["all"]["weak"],
    "perfect_share": lambda p: p["all"]["perfect"] / p["all"]["weak"],
    "held": lambda p: p["all"]["held"],
    "held_unresolved": lambda p: p["all"]["held_unresolved"],
    "held_unresolved_per_100_bars": lambda p: p["per_100_bars"]["all"]["held_unresolved"],
}


def _row(name: str, m: FmMovement, s: Surface) -> dict[str, object]:
    return {"population": name, "movement": m.key.as_triple(), "metre": list(m.metre), "bars": float(s.bars),
            "double_stops": [a.double_stops for a in m.actuators], **weak_tallies(s)}


def _population(corpus: Corpus, name: str) -> tuple[dict[str, object], list[dict[str, object]]]:
    read, pairs = surfaces(corpus, name)
    rows = [_row(name, m, s) for m, s in pairs]
    bars = sum((s.bars for _, s in pairs), Fraction(0))
    sums = {w: {k: sum(r[w][k] for r in rows) for k in COUNTS} for w in ("all", "at_weak_beat")}
    rates = {w: {k: per_100_bars(n, bars) for k, n in c.items()} for w, c in sums.items()}
    return {"population": name, "read": read.counts(), "bars": float(bars), **sums, "per_100_bars": rates}, rows


def places(value: object) -> int:
    """The decimal places a prior is WRITTEN to: an integer 0, a decimal its written digits."""
    assert isinstance(value, (int, float)) and not isinstance(value, bool), f"a prior value is a number, got {value!r}"
    text = repr(value)
    assert "e" not in text.lower(), f"prior {value!r}: write it as a plain decimal, its places are its precision"
    return 0 if isinstance(value, int) else len(text.split(".")[1])


def reproduction(summary: Mapping[str, object], prior: Mapping[str, object]) -> tuple[ItemCheck, ...]:
    """One STOP check per registered prior value: the measure at the prior's written precision equals it."""
    values = {k: v for k, v in prior.items() if k not in _TEXT}
    assert set(values) == set(_PRIOR_READS), (
        f"{NAME}: the prior registers {sorted(values)}; this module reproduces {sorted(_PRIOR_READS)}. A registered "
        f"value it cannot read is a design edit to figure_memory_f4_weak_attacks._PRIOR_READS, never ignored")
    got = {k: float(read(summary)) for k, read in _PRIOR_READS.items()}
    return tuple(ItemCheck(label=f"F4 {prior['population']} reproduces the archive's {k}",
                           ok=round(got[k], places(v)) == v, stop=True,
                           detail=f"measured {got[k]!r} (at {places(v)} places {round(got[k], places(v))}) against "
                                  f"the prior {v} ({prior['source']})") for k, v in values.items())


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    roles, prior = registration["populations"], registration["prior"]
    assert prior["population"] == roles["read"], (
        f"{NAME}: the prior is {prior['population']}'s and the reading is {roles['read']}'s; a reproduction compares "
        f"one population with itself -- fix preregistration.yaml")
    read, rows = _population(corpus, roles["read"])
    sensitivity, sensitivity_rows = _population(corpus, roles["sensitivity"])
    summary = {"read": read, "sensitivity": {"post_hoc": registration["sensitivity"], **sensitivity}}
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows + sensitivity_rows},
                      checks=reproduction(read, prior))
