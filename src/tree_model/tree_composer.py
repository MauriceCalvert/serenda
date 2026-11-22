"""Public API for the standalone tree composer."""
from .adapters import report, scoring_for
from .loader import GenreGrammar, ResourceStore, load_grammar
from .tree_values import TreeComposition, TreeError, TreeRequest
from .planner import plan_tree
from .viability import execute


def compose_tree(request: TreeRequest, grammar: GenreGrammar, resources: ResourceStore,
                 *, plan_only: bool = False) -> TreeComposition:
    """Bind one complete plan and optionally realize and check its attacks."""
    scoring = scoring_for(request.consort, request.formation)
    ranges = scoring.voice_planning_band()
    plan, harmony, certificate = plan_tree(request, grammar, resources, ranges, {})
    if plan_only:
        return TreeComposition(plan, (), {})
    actuators = {part: instrument.name for part, instrument in scoring.assignments.items()}
    notes = execute(certificate, actuators)
    return TreeComposition(plan, notes, report(notes, plan, harmony, scoring))


__all__ = ["GenreGrammar", "ResourceStore", "TreeComposition", "TreeError",
           "TreeRequest", "compose_tree", "load_grammar"]
