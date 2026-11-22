"""Read-only corpus audit for proposed musical grammar relationships."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
from functools import partial
import json
from pathlib import Path
import sys

from analysis.grammar_audit.audit_movement import Result, audit
from analysis.grammar_audit.audit_corpus import open_corpus, roster
from analysis.grammar_audit.audit_types import Movement
from analysis.grammar_audit.audit_manifest import Plan, load_plans
from analysis.grammar_audit.audit_report import document, summary

_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_MANIFEST = _ROOT / "data" / "grammar_audit" / "witnesses.json"


def _audit_movement(path: Path, automatic: bool, job: tuple[Movement, Plan | None]) -> Result:
    return audit(path, *job, automatic=automatic)


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=_ROOT / "corpus" / "canonical.db",
                        help="path to the main checkout's canonical.db")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--automatic", action="store_true", help="derive with the automatic local-metre profile")
    parser.add_argument("--numbers", type=int, nargs="+", help="restrict to these BWV numbers")
    parser.add_argument("--attributed", action="store_true", help="also read movements attributed to J. S. Bach")
    parser.add_argument("--manifest", type=Path, default=_DEFAULT_MANIFEST)
    parser.add_argument("--witnesses-only", action="store_true", help="restrict to the manifest movements")
    parser.add_argument("--no-witnesses", action="store_true", help="fit without any declared material or claims")
    parser.add_argument("--json", type=Path, help="write a movement-by-movement JSON report")
    parser.add_argument("--show-spans", action="store_true", help="print individual witnesses and coverage")
    args = parser.parse_args()
    assert args.workers > 0, "--workers must be positive"
    assert args.json is None or args.json.resolve() not in (args.corpus.resolve(), args.manifest.resolve()), (
        "--json must name an output path separate from the audit inputs")
    return args


def main() -> int:
    args = _arguments()
    plans = load_plans(args.manifest) if not args.no_witnesses or args.witnesses_only else {}
    with closing(open_corpus(args.corpus)) as conn:
        movements = roster(conn, attributed=args.attributed)
    numbers = {str(number) for number in args.numbers or ()}
    jobs = tuple((movement, None if args.no_witnesses else plans.get(movement.key)) for movement in movements
                 if (not numbers or movement.number in numbers)
                 and (not args.witnesses_only or movement.key in plans))
    assert jobs, "no matching movements in the preferred Bach corpus"
    missing = numbers - {movement.number for movement, _plan in jobs}
    assert not args.witnesses_only or numbers or plans.keys() <= {movement.key for movement, _plan in jobs}, (
        "one or more manifest movements are absent from the preferred Bach corpus")
    assert not missing, f"BWV numbers absent from the selected corpus: {sorted(missing)}"
    execute = partial(_audit_movement, args.corpus, args.automatic)
    if args.workers == 1:
        results = tuple(map(execute, jobs))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = tuple(pool.map(execute, jobs, chunksize=1))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(document(results, automatic=args.automatic), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(summary(results, show_spans=args.show_spans, automatic=args.automatic), file=sys.stdout)
    return int(any(not claim.matched and not claim.source_insufficient
                   for result in results for claim in result.claims))


if __name__ == "__main__":
    raise SystemExit(main())
