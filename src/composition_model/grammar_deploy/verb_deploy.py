"""Deploy a resolved+drawn grammar into FigurationSpec spans (doc SS6 stage 8, pure).

Flattens the sentence to atomic phases, sizes them over the body bars, resolves
each span's local key, and runs the registered verb body -- collecting the
non-None spans (CLOSE returns None, reserving the cadence window). Importing the
verb-body modules registers STATE/SPIN/SWAP/GATHER/CLOSE before ``body_for`` is
called. No RNG, no note-making here: the FigurationSpecs go to the shared
figuration renderer verbatim (A007).
"""
from baroque_grammar.flatten import flatten_phases
from baroque_grammar.ground_grammar import GroundGrammar
from baroque_grammar.plan import Plan
from baroque_grammar.verb_contract import body_for
from common.domain import FigurationSpec, GestureCell
from composition_model.grammar_deploy import verb_bodies_frame  # registers GATHER/CLOSE
from composition_model.grammar_deploy import verb_bodies_material  # registers STATE/SPIN/SWAP
from composition_model.grammar_deploy.deploy_sizing import size_phases
from composition_model.grammar_deploy.deploy_tonal import resolve_key

_REGISTERED = (verb_bodies_material, verb_bodies_frame)  # keep the import (side-effect)


def deploy_specs(
    *, ground: GroundGrammar, plan: Plan, body_end: int,
) -> list[FigurationSpec]:
    """The FigurationSpec spans for the sentence, sized to cover [1, body_end]."""
    phases = flatten_phases(node=ground.node_id, phases=ground.sentence)
    sized = size_phases(node=ground.node_id, phases=phases, body_end=body_end)
    cell = GestureCell(intervals=plan.cell.intervals, durations=plan.cell.durations)
    specs: list[FigurationSpec] = []
    for item in sized:
        key = resolve_key(region=item.phase.get(key="target_region"), plan=plan)
        spec = body_for(verb=item.phase.verb)(
            phase=item.phase, start_bar=item.start_bar, bars=item.bars,
            from_key=key, cell=cell)
        if spec is not None:
            specs.append(spec)
    return specs
