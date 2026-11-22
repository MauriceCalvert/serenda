"""Select the first structurally ranked plan with a viable execution proof."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import GenreGrammar, ResourceStore, freeze
from .schedule import Expansion
from .tree_candidate import bind_candidate
from .tree_encoding import encode, encode_tree
from .tree_frame import Frame
from .tree_request_domains import bounded, structure_domains, structure_orders
from .tree_structure import structure
from .tree_plan_records import plan_records
from .tree_playability import Physical
from .tree_budget import Budget
from .tree_values import TreeError, TreeRequest, ranked, require
from .viability import Certificate

def plan_tree(request: TreeRequest, grammar: GenreGrammar, resources: ResourceStore,
              ranges: Mapping, reach: Mapping, physical: Physical | None = None) -> tuple[dict, tuple, Certificate]:
    data = grammar.data
    require(request.genre == data["genre"] and type(request.seed) is int and 0 <= request.seed < 1 << 64,
            "request", "genre must match grammar and seed must be unsigned 64-bit")
    for low, high in ((request.min_bars, request.max_bars), (request.min_seconds, request.max_seconds)):
        require((low is None or low > 0) and (high is None or high > 0)
                and (low is None or high is None or low <= high), "request", "invalid duration bounds")
    budget = Budget(data["limits"])
    variants = data["variants"]
    require(request.variant is None or request.variant in variants, "request/variant", f"unknown variant {request.variant}")
    options = [(key, variant["weight"]) for key, variant in variants.items() if variant["automatic"]]
    names = (request.variant,) if request.variant else tuple(ranked(request.seed, request.genre, "variant", options))
    excluded = []
    for name in names:
        variant = variants[name]
        try:  # lawcheck: L001 Exhaust finite alternatives before returning an infeasibility diagnostic.
            choice = next(variant_solution(request, variant, resources, ranges, reach, name, budget, excluded, physical), None)
            if choice is not None:
                return seal_plan(request, grammar, resources, name, budget, excluded, choice, names)
        except TreeError as error:
            if error.kind != "infeasible":
                raise
            excluded.append({"address": name, "proof": str(error)})
    raise TreeError("infeasible", request.genre, f"no complete plan; {excluded}")


def variant_solution(request: TreeRequest, variant: Mapping, resources: ResourceStore, ranges: Mapping,
                     reach: Mapping, name: str, budget: Budget, excluded: list[dict], physical: Physical | None) -> Iterator[tuple]:
    require(request.formation in variant["formations"], name,
            f"formation {request.formation} outside {tuple(variant['formations'])}", "infeasible")
    roles = variant["formations"][request.formation]
    require(set(roles.values()) == set(ranges), name, "formation part IDs do not cover the scoring")
    for env in structure_domains(request, name, variant, budget.limits["max_domain"]):
        bar = budget.time(F(*env["metre"]), name)
        kinds = {key: domain["type"] for key, domain in variant["vars"].items()}
        expansion = Expansion(request.seed, env, roles, bar, budget, kinds)
        yield from ranked_candidates(request, variant, resources, expansion, name, ranges, reach, excluded, physical)


def ranked_candidates(request: TreeRequest, variant: Mapping, resources: ResourceStore, expansion: Expansion,
                      name: str, ranges: Mapping, reach: Mapping, excluded: list[dict], physical: Physical | None) -> Iterator[tuple]:
    env, bar = expansion.env, expansion.bar
    for root in structure(variant, expansion, name, excluded):
        if not bounded(request, root, bar, env["tempo"]):
            excluded.append({"address": root.address, "domain": encode(env), "proof": "duration bounds"})
            continue
        try:  # lawcheck: L001 A failed ledger or reference rejects just this expansion.
            result = next(bind_candidate(request, variant, resources, root, expansion, ranges, reach, physical), None)
        except TreeError as error:
            if error.kind != "infeasible":
                raise
            excluded.append({"address": root.address, "domain": encode(env), "proof": str(error)})
            continue
        if result is None:
            excluded.append({"address": root.address, "domain": encode(env), "choices": selected_options(root), "proof": "no viable completion"})
            continue
        yield root, env, result


def seal_plan(request: TreeRequest, grammar: GenreGrammar, resources: ResourceStore, name: str,
              budget: Budget, excluded: list[dict], chosen: tuple, variant_order: tuple) -> tuple[dict, tuple, Certificate]:
    root, env, result = chosen
    data = grammar.data
    harmony, bound, certificate, continuation, references = result
    plan = {"grammar_version": data["version"], "grammar_sha256": grammar.digest,
            "resource_sha256": dict(resources.digests), "request": encode(request),
            "variant": name, "bindings": encode(env), "tree": encode_tree(root, F(*env["metre"])),
            "metre_map": [{"start": "0", "metre": env["metre"]}],
            "harmony": encode(harmony), "continuations": encode(continuation), "references": references,
            "ports": {address: encode(device.ports) for address, device in bound.items()},
            "viability": [[{"state": encode(state), "options": encode(edges)}
                           for state, edges in sorted(layer.items())] for layer in certificate.policy],
            "trace": {"excluded": excluded, "states": budget.states, "steps": budget.steps}}
    orders = structure_orders(request, name, data["variants"][name], data["limits"]["max_domain"])
    trace = [{"address": request.genre, "decision": "variant", "order": variant_order, "selected": name}]
    trace.extend({"address": name, "decision": key, "order": encode(order), "selected": encode(env[key])}
                 for key, order in orders.items())
    plan["trace"]["choices"] = (*trace, *selected_options(root))
    return freeze(plan | plan_records(root, bound, harmony, certificate, continuation, grammar.sources)), harmony, certificate


def selected_options(root: Frame) -> tuple[dict, ...]:
    return tuple({"address": frame.address, "decision": "option", "order": frame.choice_order,
                  "selected": frame.selected_option} for frame in root.walk() if frame.choice_order)
