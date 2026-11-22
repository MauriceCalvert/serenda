"""Public API for the standalone tree composer."""
from .adapters import exact_events, plan_digest, report, scoring_for
from .loader import GenreGrammar, ResourceStore, load_grammar
from .tree_values import TreeComposition, TreeError, TreeRequest
from .planner import plan_tree
from .viability import execute
from .tree_playability import physical_for


def compose_tree(request: TreeRequest, grammar: GenreGrammar, resources: ResourceStore,
                 *, plan_only: bool = False) -> TreeComposition:
    """Bind one complete plan and optionally realize and check its attacks."""
    scoring = scoring_for(request.consort, request.formation)
    ranges = scoring.voice_planning_band()
    plan, harmony, certificate = plan_tree(request, grammar, resources, ranges, {}, physical_for(scoring))
    if plan_only:
        return TreeComposition(plan, (), {})
    actuators = {part: instrument.name for part, instrument in scoring.assignments.items()}
    try:  # lawcheck: L001 Preserve the bound plan and typed diagnostics for execution failures.
        notes = execute(certificate, actuators)
        exact_events(notes)
        return TreeComposition(plan, notes, report(notes, plan, harmony, scoring))
    except TreeError as error:
        diagnostic = {"severity": "error", "kind": error.kind, "addresses": (error.address,),
                      "detail": str(error)}
        return TreeComposition(plan, (), {"plan_sha256": plan_digest(plan), "failure_kind": error.kind,
                                          "attack_count": 0, "error_count": 1, "warning_count": 0,
                                          "diagnostics": (diagnostic,)})


__all__ = ["GenreGrammar", "ResourceStore", "TreeComposition", "TreeError",
           "TreeRequest", "compose_tree", "load_grammar"]
