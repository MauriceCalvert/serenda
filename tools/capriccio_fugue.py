"""Compose a CAPRICCIO WITH ITS FUGUE INSIDE, one work (docs/Tier3_Design/toccata.md S6o.1; his "Harpsichord, fugue
inside", after Bach's manualiter toccatas BWV 910-916): the `capriccio_fugue` assembly (data/taxonomy/suites.yaml: the
capriccio, then a `fugue4` in its key), or another capriccio suite (`--occasion`: `capriccio_imitation_fugue` puts a
slow imitative section between them,
toccata_implement.md S4e; `capriccio_arioso_fugue` makes the capriccio's body an arioso, S4f), its movements joined in
order (`assembly.section_join`), checked whole and rendered -- or PUBLISHED (`--publish`, runbook section 4).

    .venv\\Scripts\\python.exe tools\\capriccio_fugue.py --home-key Dm --seed 1002 --fugue-seed 1002 --out output\\t3
    .venv\\Scripts\\python.exe tools\\capriccio_fugue.py --occasion capriccio_work --home-key Am --seed 1001 --publish

The movements compose one after the other in this process (`assembly.suite_composer`), each at its suite seed (the
fugue's is the capriccio's plus the suite salt, or `--fugue-seed` outright), so a fugue the planner refuses fails the
run, naming it -- no other seed is tried behind his back. Writes `<out>/<occasion>_<key>_<seed>.*` (`.note`,
`.mid`, `.human.mid`, `.formation`, `.trace`, `.brief`, `.flac`), the movements' own runs under `<out>/_sections/`:
- the joined `.note`, `.mid`, `.human.mid`, `.formation` and `.trace` (`assembly.work_join`);
- the `.brief`: the work's inputs (occasion, key, seed, the fugue's seed and consort as given) and, for the record,
  each movement's genre, seed, consort and subject -- what recomposes the work.
`--publish` composes in a staging folder instead and, on an error-clean work, bundles it under `publish/` through
`publisher.publish_work`: the tagged FLAC with reverb, ONE PDF of the movements (each under its heading), one
MusicXML a movement. Exit 0 on a whole, error-clean piece.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from assembly.suite_composer import SuiteResult, compose_suite
from assembly.suite_plan import movement_genres as _movement_genres
from assembly.work_join import join_work
from publisher.publish_work import WorkMovement, publish_work
from publisher.render import render_flac

_REPO: Path = Path(__file__).resolve().parents[1]
_OCCASION: str = "capriccio_fugue"           # the default suite; --occasion names another (S4e)
_CONSORT: str = "harpsichord"       # the suite's one consort (suites.yaml), read by the render
_FUGUE_CONSORTS: dict[str, str] = {"sinfonia": _CONSORT}  # a genre's consort when --fugue-consort names none
_FUGUES: frozenset[str] = frozenset({"fugue4", "sinfonia"})  # the woven movements' genres: the four-part fugues (and
# S4e's slow imitative section), and the three-part one (toccata.md S6aa: Bach's toccata fugues sound three voices at
# 23-69% of onsets, four at 0-16%)
_HEADINGS: dict[str, str] = {"capriccio": "Capriccio", "fugue4": "Fugue", "sinfonia": "Fugue"}  # engraved, a genre
_TITLE: str = "Capriccio_and_Fugue"        # a published work's title (underscores read as spaces)
_METRE: str = "4/4"                        # both movements compose in 4/4 only


def _work_brief(args: argparse.Namespace, suite: SuiteResult) -> dict:
    """The work's `.brief` (module docstring): its inputs as given, then each movement as it composed."""
    movements: list[dict] = []
    for m in suite.movements:
        assert m.result.brief is not None, f"movement {m.index} ({m.occasion}) surfaced no resolved brief"
        movements.append({"genre": m.occasion, "seed": m.result.brief.seed, "consort": m.result.brief.consort,
                          "consort_layout": m.result.brief.consort_layout, "subject": m.result.drawn_subject})
    return {"occasion": args.occasion, "home_key": args.home_key, "seed": args.seed, "fugue_seed": args.fugue_seed,
            "fugue_consort": args.fugue_consort, "fugue_layout": args.fugue_layout, "chain": suite.chain, "movements": movements}


def _compose(args: argparse.Namespace, *, out: Path) -> tuple[SuiteResult, Path, int]:
    """Compose and join the work into *out*, its `.brief` beside it, and check it whole: the suite, the work's stem
    and the checker's exit (0: error-clean)."""
    # Every fugue4 movement is woven (the fugues, and the slow imitative section of toccata_implement.md S4e), so the
    # fugue's consort names each one's; a capriccio movement keeps the suite's. --fugue-seed names the LAST fugue's seed;
    # an earlier fugue (capriccio_work's two-fugue chains, S4g) takes its salted seed.
    genres: list[str] = _movement_genres(args.occasion, seed=args.seed)
    last: int = max(i for i, g in enumerate(genres) if g in _FUGUES)
    suite = compose_suite(occasion=args.occasion, home_key=args.home_key, seed=args.seed,
                          output_dir=out / "_sections",
                          seeds=tuple(args.fugue_seed if i == last else None for i in range(len(genres))),
                          consorts=tuple(args.fugue_consort or _FUGUE_CONSORTS.get(g) if g in _FUGUES else None
                                         for g in genres),
                          consort_layouts=tuple(args.fugue_layout if g in _FUGUES else None for g in genres))
    results = [m.result for m in suite.movements]
    # A publish stages the work alone in its own folder: the bundle takes every file there (publish.rehome).
    home: Path = out / "work" if args.publish else out
    home.mkdir(exist_ok=True)
    work: Path = home / f"{args.occasion}_{args.home_key}_{args.seed}"
    starts = join_work(results, work=work)
    work.with_suffix(".brief").write_text(yaml.safe_dump(_work_brief(args, suite), sort_keys=False), encoding="utf-8")
    print(f"{work.name}: the chain {suite.chain or '(one list)'}: {' | '.join(genres)}")
    check = subprocess.run([sys.executable, str(_REPO / "tools" / "check_piece_cli.py"), "--metre", _METRE,
                            str(work.with_suffix(".note"))], capture_output=True, text=True, check=False, cwd=_REPO)
    print(check.stdout[-2000:] + check.stderr[-2000:])
    print(f"{work.name}: " + "; ".join(f"{r.trace_path.stem} from bar {b}" for r, b in zip(results, starts))
          + f"; checker exit {check.returncode}")
    return suite, work, check.returncode


def _publish(args: argparse.Namespace) -> int:
    """Compose the work in a staging folder and, error-clean, publish it (`publisher.publish_work`)."""
    with tempfile.TemporaryDirectory() as tmp:
        suite, work, checked = _compose(args, out=Path(tmp))
        assert checked == 0, (
            f"{work.name}: the checker exits {checked} on the joined work, so it is not fit for audition (E010) and "
            f"is not published; compose it with --out to read its faults")
        bundle: Path = publish_work(
            staging=work.parent, work_name=work.name, title=_TITLE, home_key=args.home_key, consort=_CONSORT, consort_layout="four_hands",
            index=args.index, movements=tuple(WorkMovement(heading=_HEADINGS[m.occasion], result=m.result)
                                              for m in suite.movements))
    print(f"published {bundle}")
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home-key", required=True, help="the work's key, e.g. D or Dm")
    parser.add_argument("--seed", type=int, required=True, help="the work's seed (the capriccio's)")
    parser.add_argument("--fugue-seed", type=int, default=None,
                        help="the fugue's seed outright (default: the suite's salted seed)")
    parser.add_argument("--fugue-layout", help="Explicit layout for the fugue consort.")
    parser.add_argument("--fugue-consort", default=None,
                        help="the fugue's consort (default: the suite's one player)")
    parser.add_argument("--occasion", default=_OCCASION, help="the suite (data/taxonomy/suites.yaml): capriccio_fugue, "
                        "capriccio_imitation_fugue (toccata_implement.md S4e), capriccio_arioso_fugue (S4f), "
                        "capriccio_fast_arioso_fugue (toccata.md S6s) or "
                        "capriccio_work (S4g: one of Bach's chains drawn by the seed, its fugue in three parts, toccata.md "
                        "S6aa), or capriccio_work_four (its fugue in four)")
    parser.add_argument("--out", type=Path, default=None, help="the folder to write the work into (not with --publish)")
    parser.add_argument("--no-render", action="store_true", help="skip the REAPER render")
    parser.add_argument("--publish", action="store_true",
                        help="publish the work under publish/ (runbook section 4) instead of writing it to --out")
    parser.add_argument("--index", type=int, default=None,
                        help="with --publish: the bundle's index (default the next free one; refuses a taken one)")
    args = parser.parse_args()
    assert args.publish != (args.out is not None), "give --out (compose to a folder) or --publish, exactly one"
    assert args.publish or args.index is None, "--index numbers a published bundle: it needs --publish"
    assert not (args.publish and args.no_render), "--publish renders the FLAC it bundles: drop --no-render"
    if args.publish:
        return _publish(args)
    args.out.mkdir(parents=True, exist_ok=True)
    _suite, work, checked = _compose(args, out=args.out)
    if checked or args.no_render:
        return checked
    flac = render_flac(human_mid=Path(f"{work}.human.mid"), out_flac=work.with_suffix(".flac"), consort=_CONSORT, consort_layout="four_hands")
    work.with_suffix(".rpp").unlink(missing_ok=True)
    print(f"rendered {flac}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
