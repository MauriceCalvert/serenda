"""Run the new composer with python -m tree_model."""
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path
from sys import stderr

from .tree_composer import TreeError, TreeRequest, compose_tree, load_grammar
from .adapters import publish, scoring_for
from .loader import named


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--genre", required=True)
    parser.add_argument("--variant")
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument("--key", required=True)
    parser.add_argument("--consort", required=True)
    parser.add_argument("--formation")
    parser.add_argument("--metre", nargs=2, type=int, metavar=("NUM", "DEN"))
    parser.add_argument("--tempo", type=int)
    for bound in ("min", "max"):
        parser.add_argument(f"--{bound}-bars", type=int)
        parser.add_argument(f"--{bound}-seconds", type=Fraction)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args()
    try:  # lawcheck: L001 The CLI reports diagnostics without a traceback.
        named(args.genre, "request/genre")
        grammar, resources = load_grammar(Path(__file__).with_name("genres") / f"{args.genre}.yaml")
        scoring = scoring_for(args.consort, args.formation)
        request = TreeRequest(args.genre, args.seed, args.key, scoring.formation.name, args.consort,
                              args.variant, tuple(args.metre) if args.metre else None, args.tempo,
                              args.min_bars, args.max_bars, args.min_seconds, args.max_seconds)
        result = compose_tree(request, grammar, resources, plan_only=args.plan_only)
        publish(result, request, args.out, plan_only=args.plan_only)
    except (TreeError, AssertionError, OSError) as error:
        print(error, file=stderr)
        return 1
    return 0
