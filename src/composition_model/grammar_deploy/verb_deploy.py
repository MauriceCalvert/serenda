"""Deploy a resolved+drawn grammar into FigurationSpec spans + the key journey (SS6 stage 8).

Flattens the sentence to atomic phases, sizes them once, then derives BOTH the
spans (via the registered verb bodies) AND the key journey (home->away->home) from
that SAME sized list, so each span's from_key equals key_at_bar(journey,
start_bar) BY CONSTRUCTION -- they are computed independently from one source
(phase region -> resolve_key) and cannot disagree. No RNG, no note-making here.
Importing the verb-body modules registers the verbs before ``body_for`` runs.
"""
from baroque_grammar.flatten import flatten_phases
from baroque_grammar.grammar_errors import located
from baroque_grammar.ground_grammar import GroundGrammar
from baroque_grammar.plan import Plan
from baroque_grammar.verb_contract import body_for, has_body
from common.domain import FigurationSpec
from composition_model.grammar_deploy import verb_bodies_frame  # registers GATHER/CLOSE
from composition_model.grammar_deploy import verb_bodies_material  # registers STATE/SPIN/SWAP/RESTATE/TRANSIT
from composition_model.grammar_deploy.deploy_sizing import SizedPhase, size_phases
from composition_model.grammar_deploy.deploy_tonal import resolve_key

_REGISTERED = (verb_bodies_material, verb_bodies_frame)  # keep the imports (side-effect)


def _specs_from_sized(
    *, sized: tuple[SizedPhase, ...], plan: Plan, node: str,
) -> list[FigurationSpec]:
    specs: list[FigurationSpec] = []
    for item in sized:
        # An emitted phase whose verb has no registered body is a LOUD, LOCATED error
        # naming the sentence + phase + verb -- never a silent skip (L021). This is the
        # gate: every flattened phase reaches here (flatten/size drop nothing), so a verb
        # can never do nothing by omission -- adding it to a sentence without a body fails.
        assert has_body(verb=item.phase.verb), located(
            node=node, dimension="verb-body",
            fix=(f"phase {item.phase.id!r} uses verb {item.phase.verb.name} which has no "
                 f"realisation body -- implement it and register_body it (build step 9)"))
        key = resolve_key(region=item.phase.get(key="target_region"), plan=plan)
        spec = body_for(verb=item.phase.verb)(
            phase=item.phase, start_bar=item.start_bar, bars=item.bars,
            from_key=key, cell=plan.cell)
        if spec is not None:
            specs.append(spec)
    return specs


def project_key_journey(
    *, sized: tuple[SizedPhase, ...], plan: Plan,
) -> list[tuple[int, str]]:
    """The (bar, key) anchors: one per key change as the phases resolve their region.
    Zero-bar phases (the elided medial, the cadence reservation) occupy no time and
    never anchor -- otherwise a 0-width blip would corrupt the journey."""
    anchors: list[tuple[int, str]] = []
    prev: "str | None" = None
    for item in sized:
        if item.bars == 0:
            continue
        key = resolve_key(region=item.phase.get(key="target_region"), plan=plan)
        if key != prev:
            anchors.append((item.start_bar, key))
            prev = key
    return anchors


def deploy(
    *, ground: GroundGrammar, plan: Plan, body_end: int,
) -> tuple[list[FigurationSpec], list[tuple[int, str]]]:
    """The spans + the key journey, both projected from one sized phase list."""
    phases = flatten_phases(node=ground.node_id, phases=ground.sentence)
    sized = size_phases(node=ground.node_id, phases=phases, body_end=body_end)
    return (
        _specs_from_sized(sized=sized, plan=plan, node=ground.node_id),
        project_key_journey(sized=sized, plan=plan),
    )


def deploy_specs(*, ground: GroundGrammar, plan: Plan, body_end: int) -> list[FigurationSpec]:
    """The FigurationSpec spans only (the key journey comes from ``deploy``)."""
    return deploy(ground=ground, plan=plan, body_end=body_end)[0]
