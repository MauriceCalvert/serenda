# lawcheck: M008 analysis tool -- the plan mirror's printer: builds every plan of the S0 N=2 population through compose's plan prefix and prints its stage, turns, texture and line-plan door counts
"""nvoice_plan_mirror -- THE PLAN MIRROR (docs/Tier3_Design/figure_memory.md S3.5, S8.1; A.0 R25): build every plan
of the N=2 census population (`data/mined/nvoice/plan_census_2v/plan_population.yaml`; 82 plans: preludes, toccatas,
arches, inventions) through compose's plan prefix (`nvoice_plan_read.plan_read`, its `lines` stage included) and print
one line per plan, then the line-plan door's counts for every plan past the `lines` stage. Run it on two trees and diff
the outputs; a refusal message carrying `WITNESS` is a transient witness firing.

    .venv\\Scripts\\python.exe tools\\nvoice_plan_mirror.py > mirror.txt

It reads ITS OWN tree (the population and the code). It brings under the repo the out-of-repo
`serenda-wt\\_prompts\\nvoice_parts_tools\\mirror_run.py`, whose plan line it prints unchanged (stage history: identical
at K3-K9d, 82 plans, 78 built, 4 refused), so that line diffs against a tree that has only that script. NEW:
- per built plan, `  lines runner= principal= shifted= departures= residuals=`: the door's windows per class, the
  runner windows on a non-zero octave shift (the rows A1's seat read can move), and the principal's departures and
  residuals. A plan with no door (no spun span) counts zeros;
- a refusal at `lines` prints on the plan line like any stage's, and the closing `refusals` line counts them by stage.
"""
from __future__ import annotations

from collections import Counter

from common.domain import FormalPlan
from nvoice_code_state import REPO
from nvoice_plan_population_load import load_plan_population
from nvoice_plan_read import DONE, STAGES, PlanRead, plan_read

POPULATION = REPO / "data" / "mined" / "nvoice" / "plan_census_2v"
WITNESS = "WITNESS"           # a transient witness's refusal names itself so
_WHY_CHARS = 160              # the refusal message's printed head, as mirror_run.py prints it


def plan_lines(read: PlanRead) -> list[str]:
    """One plan's mirror lines: the plan line, and the door counts where the plan passed the `lines` stage."""
    why = "" if read.refusal is None else f"{read.refusal.stage} {read.refusal.message_first_line[:_WHY_CHARS]}"
    turns = "" if read.plan is None or read.plan.owner_schedule is None else len(read.plan.owner_schedule.turns)
    textured = "" if read.plan is None else sum(f.texture is not None for f in read.plan.figurations)
    head = f"{read.genre} {read.seed} {read.home_key} {read.stage_reached} turns={turns} textured={textured} {why}"
    return [head] if read.stage_reached != DONE or read.plan is None else [head, f"  lines {door_counts(read.plan)}"]


def door_counts(plan: FormalPlan) -> str:
    """The line-plan door's counts (every span carries the one door; a plan with none counts zeros)."""
    door = next((f.gait_variant.line_plan for f in plan.figurations
                 if f.gait_variant is not None and f.gait_variant.line_plan is not None), {})
    # A window's provenance is its class's (PlannedWindow asserts it): `runner` iff runner, `line` iff principal.
    runners = [w.runner for held in door.values() for w in held.values() if w.runner is not None]
    lines = [w.line for held in door.values() for w in held.values() if w.line is not None]
    return (f"runner={len(runners)} principal={len(lines)} shifted={sum(r.shift != 0 for r in runners)} "
            f"departures={sum(len(p.departures) for p in lines)} residuals={sum(len(p.residuals) for p in lines)}")


def main() -> None:
    keys = load_plan_population(POPULATION)
    fired, refused = 0, Counter[str]()
    for genre, seed, home in keys:
        read = plan_read(genre, seed, home)
        fired += read.refusal is not None and WITNESS in read.refusal.message_first_line[:_WHY_CHARS]
        refused.update([] if read.refusal is None else [read.refusal.stage])
        print("\n".join(plan_lines(read)))
    print(f"plans {len(keys)} witness_fired {fired}\nrefusals " + " ".join(f"{s}={refused[s]}" for s in STAGES))


if __name__ == "__main__":
    main()
