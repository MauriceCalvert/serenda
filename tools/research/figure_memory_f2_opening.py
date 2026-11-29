"""figure_memory_f2_opening -- F2, the opening member, conditioned (figure_memory.md sec 2.1 F2; stages opening.yaml).

M1p's design stop reads it; the unconditional mix is context for M1.1. Both registered populations are read through
the same per-bar statistics (`figure_memory_f2_bars`, whose docstring defines them): `populations.read` (CARRY,
m1_carry) is the reading, and `populations.prior` (m1_pilot) is the population the quoted prior was measured on. The
pilot's pooled opening-over-the-bass mix is set beside the registered prior (third .29, sixth .18, fifth or octave
.24) in a stop=False check: context, never a gate and never a target. No band. Shares are unrounded (no precision is
registered) and every share stands beside the counts behind it.
"""
from __future__ import annotations

from collections import Counter
from typing import Mapping

from figure_memory_corpus import FmMovement
from figure_memory_f2_bars import MEMBERS, OVER_BASS, bar_counts
from figure_memory_f2_root import bass, runner
from figure_memory_item import Corpus, ItemCheck, ItemResult

NAME = "f2_opening"
_PROBE = "output/nvoice_parts/m1/understand/corpus_carry_probe.py"
_BRIEF = "output/nvoice_parts/m1/understand/corpus.md"
DEFINITIONS: dict[str, str] = {
    "runner and its bar line": f"{_PROBE}:89-98",
    "non-circular root": "tools/research/mine_register_m3.py:47-59 (docs/Tier3_Design/planner_authority_measurements.md:1286-1305)",
    "opening member": f"{_BRIEF}:269-272 (statistic 10); tools/research/mine_register_harmony.py:133-148",
    "opening nearest the previous statement's last note": f"{_BRIEF}:269-272",
    "opening over the bass": f"{_PROBE}:183-191",
    "perfect to perfect in similar motion": f"{_BRIEF}:273-274 (statistic 11)",
}
NEAR = ("near_last", "near_opening", "control_b4_last")
BASS_CLASSES = tuple(name for name, _ in OVER_BASS) + ("other",)


def _share(part: int, whole: int) -> float | None:
    return part / whole if whole else None


def pooled(c: Counter[str]) -> dict[str, object]:
    """The F2 tables over a count record (a movement's or a population's), every share beside its counts."""
    classed = sum(c[f"member_{k}"] for k in MEMBERS)
    over = {k: c[f"bass_{k}"] for k in BASS_CLASSES + ("skipped",)}
    read = sum(over[k] for k in BASS_CLASSES)
    return {
        "bars": c["bars"], "pairs": c["pairs"],
        "opening_member": {"counts": {k: c[f"member_{k}"] for k in MEMBERS + ("withheld", "no_window")},
                           "classed": classed, "fifth_perfect": c["fifth_perfect"],
                           "shares": {k: _share(c[f"member_{k}"], classed) for k in MEMBERS}},
        "nearest_member": {k: {"n": c[f"{k}_n"], "hit": c[f"{k}_hit"], "share": _share(c[f"{k}_hit"], c[f"{k}_n"])}
                           for k in NEAR},
        "transitions": {p: {t: c[f"after:{p}:{t}"] for t in MEMBERS} for p in MEMBERS},
        "opening_over_bass": {"counts": over, "read": read, "shares": {k: _share(over[k], read) for k in BASS_CLASSES}},
        "perfect_to_perfect": {
            **{k: c[k] for k in ("bass_pairs", "bass_pairs_perfect_similar", "perfect_prev", "perfect_prev_perfect",
                                 "perfect_prev_perfect_similar")},
            "p_perfect_similar_given_perfect": _share(c["perfect_prev_perfect_similar"], c["perfect_prev"]),
            "p_perfect_similar_any": _share(c["bass_pairs_perfect_similar"], c["bass_pairs"])},
    }


def _row(population: str, m: FmMovement, c: Counter[str]) -> dict[str, object]:
    return {"population": population, "movement": m.key.as_triple(), "metre": list(m.metre), "bars": m.n_bars,
            "actuators": len(m.actuators), "runner": runner(m).ordinal, "bass": bass(m).ordinal,
            "counts": {k: c[k] for k in sorted(c)}}


def _prior_check(measured: Mapping[str, object], prior: Mapping[str, float], population: str) -> ItemCheck:
    shares = measured["opening_over_bass"]["shares"]
    got = {k: None if shares[k] is None else round(shares[k], 2) for k in prior}
    return ItemCheck(label=f"F2 {population} opening over the bass beside the quoted prior (context, no band)",
                     ok=got == dict(prior), stop=False,
                     detail=f"measured {got} of {measured['opening_over_bass']['read']} read "
                            f"({measured['opening_over_bass']['counts']}); prior {dict(prior)}")


def measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult:
    roles, prior, summary, rows = registration["populations"], registration["prior"], {}, []
    assert roles["read"] != roles["prior"] == prior["population"], (
        f"{NAME}: the prior is quoted on populations.prior ({roles['prior']}), which must be prior.population "
        f"({prior['population']}) and differ from the reading ({roles['read']}); fix preregistration.yaml")
    for role in ("read", "prior"):
        pop, total = corpus.population(roles[role]), Counter()
        for m in pop.movements:
            c = bar_counts(m, corpus.harmony(m))
            total.update(c)
            rows.append(_row(pop.name, m, c))
        summary[pop.name] = {"role": role, "refusals": pop.counts(), "pooled": pooled(total)}
    check = _prior_check(summary[prior["population"]]["pooled"], prior["opening_over_bass"], prior["population"])
    return ItemResult(name=NAME, artefact={"summary": summary, "rows": rows}, checks=(check,))
