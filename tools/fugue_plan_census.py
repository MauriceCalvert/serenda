"""MEASUREMENT (toccata_implement.md S4g.1-S4g.2): for fugue4 (woven, the toccata work's fugue overrides) over seeds
and keys, does the planner plan the seed, or refuse it (first_plannable's 8 subjects)? Compose stops right after the
plan (plan_spans raises), so no weave runs. Prints per key the refused seeds (their development areas, far-point area
and opener, and the 64 draws' rejections) and every planned seed (body bars, areas, walk, the draw accepted).

    .venv\\Scripts\\python.exe tools\\machine_lock.py run --label census -- <venv python, absolute> \\
        tools\\fugue_plan_census.py D,Dm 2000 2040

16 processes; run it under the machine lock. The BEFORE of S4g.2 is
`docs/Tier3_Design/toccata/fugue_plan_census_before.txt`.
"""
import io
import logging
import sys
from multiprocessing import Pool

_WORKERS: int = 16
_BRIEF: dict = {"genre": "fugue4", "consort": "harpsichord", "consort_layout": "four_hands", "episode_idiom": "wtc4",
                "restatement_variation": "toccata_fugues"}


class _Planned(Exception):
    pass


def _areas(dd, kw: dict) -> str:
    """The development's key areas, its far point's area and opener, from the draw's own arguments."""
    span = range(kw["dev_start"], kw["recap_bar"])
    segs = dd.segments_of(first_bar=kw["dev_start"], last_bar=kw["recap_bar"] - 1,
                          boundaries=frozenset(b for b, _k in kw["key_journey"] if b in span),
                          cadence_bars=kw["cadence_bars"])
    far = dd.far_point_bar(key_journey=kw["key_journey"], span=span)
    far_i = next((i for i, s in enumerate(segs) if s.start == far), None)
    opener = dd.pile_opener(waves=kw["waves"], entry_bars=kw["entry_bars"])
    return (f"areas {[len(s) for s in segs]} far area #{far_i} "
            f"({len(segs[far_i]) if far_i is not None else '-'} bars, opener {opener}) "
            f"rooms {_rooms(kw=kw, far=far, opener=opener)} cadence bars {sorted(kw['cadence_bars'])}")


def _rooms(*, kw: dict, far: int | None, opener: int) -> list[int]:
    """Each development key area's ROOM as the journey reservation counts it (S4g.2): area 0's tail past
    `first_arrival_min_bar`, every middle area's length less `min_area_bars` and its own extra (the far point's
    pile). The reservation's bounds are rebuilt from the brief exactly as `imitative_reservation` does."""
    from cadence.cadence_interior_span import interior_arrival_bars
    from common.constants import CADENCE_TEMPLATES_PATH, MIN_EPISODE_BARS
    entry: int = kw["entry_bars"]
    min_area: int = entry + MIN_EPISODE_BARS + interior_arrival_bars(
        brief=kw["brief"], templates_path=CADENCE_TEMPLATES_PATH)
    bars: list[int] = [b for b, _k in kw["key_journey"]]
    rooms: list[int] = [bars[1] - (kw["dev_start"] + min_area)]
    for start, end in zip(bars[1:-1], bars[2:]):
        extra: int = opener - (entry + MIN_EPISODE_BARS) if start == far else 0
        rooms.append(end - start - min_area - extra)
    return rooms


def _instrument(seen: list[str]) -> io.StringIO:
    """Record each development draw's areas into *seen*, stop compose at the plan, and capture the planner's refusals."""
    import driver
    import planner.development_draw as dd
    real = dd.draw_development

    def draw(**kw):
        seen.append(_areas(dd, kw))
        got = real(**kw)
        seen.append(f"{seen[-1]}, walk {got.devices}, accepted at draw {got.attempts}")
        return got

    # The development placer imports draw_development by name: patch it wherever it is read.
    for mod in list(sys.modules.values()):
        if getattr(mod, "draw_development", None) is real:
            mod.draw_development = draw

    def stop(*, plan):
        raise _Planned(f"{plan.body_bars} body bars; {seen[-1] if seen else '?'}")

    driver.plan_spans = stop
    log = io.StringIO()
    logging.getLogger("driver_weave_attempt").addHandler(logging.StreamHandler(log))
    logging.getLogger("driver_weave_attempt").setLevel(logging.INFO)
    return log


def one(job: tuple[str, int]) -> tuple[str, int, str]:
    """One seed's outcome: planned (its plan), REFUSED (its areas and the draws' rejections), or another failure."""
    from driver import compose
    seen: list[str] = []
    log = _instrument(seen)
    key, seed = job
    try:  # lawcheck: L001 measurement: a refusal is the datum
        compose(brief_dict={**_BRIEF, "home_key": key, "seed": seed}, output_dir=None, tempo_bpm=None, trace=False,
                humanise_profile=None)
        return key, seed, "composed?"
    except _Planned as p:
        refused: int = sum(1 for ln in log.getvalue().splitlines() if "the planner refused the subject" in ln)
        return key, seed, f"plans ({p}; {refused} subject(s) refused before it)"
    except AssertionError as e:
        if "planner refuses the first" not in str(e):
            return key, seed, "other: " + str(e)[:120]
        first = next((ln for ln in log.getvalue().splitlines() if "key areas of" in ln), "")
        why = first.split("Draws rejected: ")[1].split("}")[0] + "}" if "Draws rejected" in first else "?"
        return key, seed, f"REFUSED {seen[-1] if seen else '?'}; rejected {why}"


def main() -> int:
    keys, seeds = sys.argv[1].split(","), range(int(sys.argv[2]), int(sys.argv[3]))
    with Pool(_WORKERS) as pool:
        results = pool.map(one, [(k, s) for k in keys for s in seeds])
    for k in keys:
        mine = [r for r in results if r[0] == k]
        print(f"{k}: {sum(1 for r in mine if r[2].startswith('REFUSED'))}/{len(mine)} refused")
        for prefix, label in (("REFUSED", "seed"), ("other", "seed"), ("plans", "planned")):
            for _k, s, what in mine:
                if what.startswith(prefix):
                    print(f"    {label} {s}: {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
