"""nvoice_s1_5b_reporter -- S1.5b's DARK seam reporter: every spun-path plan of the S0 census population composed as
production composes it (A), in process, and read seam by seam before anything is built at a pedal entry
(prelude_voices.md sec 10 S1.5b; the S1.5b build plan, "Commit M" and "Commit M-data").

    .venv\\Scripts\\python.exe tools\\nvoice_s1_5b_reporter.py --approved <genre>:<seeds> ...
    .venv\\Scripts\\python.exe tools\\nvoice_s1_5b_reporter.py --topic output\\s1_5b_trial --plans <genre>:<seeds>

THE POPULATION is S1.5a's: the S0 plan census's plans of the genres on a spun-path Form (`spun_models`, read off the
genre files, M010), narrowed by `--plans` for a trial (a plan of any other genre is refused); the P4-APPROVED plans
are the census registration's referent plus each `--approved genre:seeds`, marked per plan. The CLI shell (the
arguments, the spun-path population and its models, the approved plans, census (vii)'s rows with their digest, the
provenance record, the staging order) is the nvoice reporters' shared one (`nvoice_reporter_shell`). Per plan
S1.5a's render layer composes A (`nvoice_s1_5a_render.render`, whose body equality is ASSERTED: the instrument's own
check, aborting the run before anything is staged) and the rows layer (`nvoice_s1_5b_seams`) reads every seam.

THE TOTALS: the seam classes; the gaps over every seam; the acting seams, the refusals and the possible refusals, the
P4-approved ones named; and E011's CEILING. It is taken over the REACHABLE plans (those a pedal-entered seam reaches)
less the refused ones, which are counted apart and never inside a share: the ceiling and the loose ceiling against
E011's share of their A notes (`probe_notes_moved.E011_MIN_SHARE`), and each reachable piece's shares, in percent.

THE CROSS-CHECK: the spun_pedal seams' (genre, seed, pedal start, first holder class) must EQUAL census (vii)'s S1.5b
rows (`plan_census_2v/s1_5_candidates.yaml`) on the plans A composed -- a set equality, never a count (the class
counts are the design's predictions, in its text, never coded: E008); a plan production refused to compose is its own
stop, never a mismatch too. A mismatch and every stop (the rows layer's
`SEAM_STOPS`, and a plan production refused to compose) is PRINTED LOUDLY and staged; the tool exits 0 either way --
a measurement, not a gate.

THE ARTEFACTS, under the topic (default `data/mined/nvoice/s1_5b_seam/`; a trial goes under the gitignored
`output/`): `s1_5b_seam.yaml` ({summary: {totals, cross_check}, per_plan}), then `provenance.json` LAST (the shell's
`stage`), stamping the sha256 of the registration, the population and census (vii). It reads A alone, so it asks no
landed precondition of its own, and its artefact is reproduced at the commit its provenance names. But it composes A
through S1.5a's render layer, which hands `render_spans` S1.5a's `thread_companions` gate: S1.5a's commit B deletes
that gate, so B must re-point that layer, and this reporter follows it. The draw path is ASSERTED clean
(`nvoice_code_state.plan_draw_state`) before the first plan and again before anything is written.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Mapping, Sequence

import census_nvoice_plans as census
import nvoice_s1_5a_render as render_layer
import nvoice_s1_5b_seams as seams_layer
import plan_census_candidates as candidates
from composition_model.base import CompositionModel
from nvoice_code_state import REPO, plan_draw_state
from nvoice_plan_read import brief_dict, tally
from nvoice_reporter_shell import (MATCH, MISMATCH, approved_plans, plan_seeds, provenance_record,
                                   spun_population, stage, staged_rows)
from probe_notes_moved import E011_MIN_SHARE, PERCENT

TOOL = "tools/nvoice_s1_5b_reporter.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s1_5b_seam"
CENSUS_TOPIC = census.DEFAULT_TOPIC   # the S0 plan census: the population, the P4 referent, census (vii)
ARTEFACT = "s1_5b_seam.yaml"
CENSUS_KEYS = ("genre", "seed", "pedal_start", "holder_class")   # the census (vii) S1.5b columns read here
COMPOSE_REFUSAL = "compose_refusal"   # a plan production refused to compose: nothing of it can be read


def measure_plan(*, genre: str, seed: int, home_key: str | None, model: CompositionModel,
                 approved: bool) -> dict[str, object]:
    """One plan composed as production composes it (A), read seam by seam."""
    piece = render_layer.render(request=brief_dict(genre=genre, seed=seed, home_key=home_key, overlay=None),
                                model=model)
    return {"genre": genre, "seed": seed, "stem": piece.stem, "p4_approved": approved,
            **seams_layer.plan_rows(piece=piece)}


def cross_check(*, per_plan: Sequence[Mapping[str, object]],
                census_rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """The spun_pedal seams against census (vii)'s S1.5b rows on the plans A composed (a refused one is the
    `compose_refusal` stop, never a mismatch too). A census row lacking a column read here is refused -- re-stage the
    census, or fix this."""
    assert all("kind" in r and (r["kind"] != candidates.KIND_B or all(k in r for k in CENSUS_KEYS))
               for r in census_rows), f"S1.5b reporter: a census (vii) row lacks `kind` or one of {CENSUS_KEYS}"
    measured = {(p["genre"], p["seed"]) for p in per_plan if p["a_refusal"] is None}
    census_set = {(str(r["genre"]), int(r["seed"]), int(r["pedal_start"]), str(r["holder_class"]))
                  for r in census_rows
                  if r["kind"] == candidates.KIND_B and (str(r["genre"]), int(r["seed"])) in measured}
    ours = {(p["genre"], p["seed"], s["bar"], s["holder_classes"][0]) for p in per_plan for s in p["seams"]
            if s["class"] == candidates.SPUN_PEDAL}
    return {"verdict": MATCH if ours == census_set else MISMATCH, "seams": len(ours), "census": len(census_set),
            "missing": sorted(list(k) for k in census_set - ours), "extra": sorted(list(k) for k in ours - census_set)}


def totals(*, per_plan: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """What M-data's section 10 entry reads, over the population (module docstring)."""
    seams = [(p, s) for p in per_plan for s in p["seams"]]
    entries = [([p["genre"], p["seed"], s["bar"]], p, s) for p, s in seams if s["class"] in candidates.PEDAL_ENTRY]
    counted = [p for p in per_plan if p["reachable"] and not p["refused"]]
    bar = sum(int(p["notes"]) for p in counted) * E011_MIN_SHARE / PERCENT
    ceiling, loose = (sum(int(p[column]) for p in counted) for column in ("ceiling", "loose_ceiling"))
    return {"plans": len(per_plan), "seams": len(seams), "classes": tally(values=[s["class"] for _p, s in seams]),
            "acting": [key for key, _p, s in entries if s["acts"]],
            "p4_approved_refusals": [[*key, name] for key, p, s in entries if p["p4_approved"]
                                     for name in (seams_layer.STOP_REFUSAL, seams_layer.STOP_POSSIBLE_REFUSAL)
                                     if name in s["stops"]],
            "e011": {"reachable": len(counted), "refused_apart": [[p["genre"], p["seed"]] for p in per_plan
                                                                  if p["refused"]],
                     "notes": sum(int(p["notes"]) for p in counted), "min_share_percent": E011_MIN_SHARE,
                     "bar": bar, "ceiling": ceiling, "loose_ceiling": loose, "ceiling_under_bar": ceiling < bar,
                     "loose_under_bar": loose < bar,
                     "shares": [{"genre": p["genre"], "seed": p["seed"], "notes": p["notes"], "ceiling": p["ceiling"],
                                 "loose_ceiling": p["loose_ceiling"],
                                 "ceiling_percent": PERCENT * int(p["ceiling"]) / int(p["notes"]),
                                 "loose_percent": PERCENT * int(p["loose_ceiling"]) / int(p["notes"])}
                                for p in counted]},
            "stops": {COMPOSE_REFUSAL: [[p["genre"], p["seed"]] for p in per_plan if p["a_refusal"] is not None],
                      **{name: [[p["genre"], p["seed"], s["prev_start"], s["bar"]] for p, s in seams
                                if name in s["stops"]] for name in seams_layer.SEAM_STOPS}}}


def report(*, per_plan: Sequence[Mapping[str, object]], total: Mapping[str, object],
           check: Mapping[str, object]) -> None:
    for p in (p for p in per_plan if p["a_refusal"] is not None or any(s["stops"] for s in p["seams"])):
        print(f"{p['genre']:>16} {p['seed']:>4}{' P4' if p['p4_approved'] else '   '}  refusal {p['a_refusal']}  stops "
              f"{[(s['bar'], s['stops']) for s in p['seams'] if s['stops']]}")
    e011 = total["e011"]
    print(f"plans {total['plans']}  classes {total['classes']}  acting {total['acting']}  E011 over "
          f"{e011['reachable']} reachable plans: ceiling {e011['ceiling']}  loose {e011['loose_ceiling']}  "
          f"against {e011['bar']:.1f} notes; refused apart {e011['refused_apart']}")
    fired = {name: seams for name, seams in total["stops"].items() if seams}
    print(f"CROSS-CHECK against census (vii): {check['verdict']}; stops fired: {fired or 'none'}")
    if check["verdict"] != MATCH or fired:
        print("!" * 100 + f"\n!!! S1.5b M-DATA STOP -- census (vii) missing {check['missing']} extra {check['extra']}; "
              f"stops {sorted(fired)}; P4-approved refusals {total['p4_approved_refusals']}\n" + "!" * 100)


def main(*, argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S1.5b's dark seam reporter (prelude_voices.md sec 10 S1.5b).")
    ap.add_argument("--approved", type=plan_seeds, action="append", default=[],
                    help="genre:seeds heard and approved at P4, beyond the census registration's referent")
    ap.add_argument("--plans", type=plan_seeds, action="append", default=[],
                    help="genre:seeds -- measure only these census plans (a trial); default every spun-path plan")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC, help="the folder the artefacts are written to")
    args = ap.parse_args(argv)
    topic = args.topic.resolve()
    plan_draw_state(out_dir=topic)   # a dirty draw path refuses before a single plan is composed
    reg = census.registration(topic=CENSUS_TOPIC)
    (models, keys), (rows, rows_sha256) = (spun_population(census_topic=CENSUS_TOPIC, filters=args.plans),
                                           staged_rows(census_topic=CENSUS_TOPIC, name=candidates.ARTEFACT))
    approved = approved_plans(census_topic=CENSUS_TOPIC, referent_genre=reg.referent_genre, referent=reg.p4_approved,
                              extra=args.approved)
    started, per_plan = time.perf_counter(), []
    for genre, seed, home_key in keys:
        per_plan.append(measure_plan(genre=genre, seed=seed, home_key=home_key, model=models[genre],
                                     approved=(genre, seed) in approved))
        print(f"[{len(per_plan)}/{len(keys)}] {genre} {seed}: seams {len(per_plan[-1]['seams'])}", flush=True)
    check, total = cross_check(per_plan=per_plan, census_rows=rows), totals(per_plan=per_plan)
    record = provenance_record(   # the shell's record, its draw path asserted clean again before anything is written
        tool=TOOL, topic=topic, census_topic=CENSUS_TOPIC, keys=keys, approved=approved,
        census_shas={"registration_sha256": reg.sha256, "candidates_sha256": rows_sha256},
        artefacts=[ARTEFACT], extra={})
    stage(topic=topic, name=ARTEFACT, artefact={"summary": {"totals": total, "cross_check": check},
                                                "per_plan": per_plan}, record=record)
    report(per_plan=per_plan, total=total, check=check)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
