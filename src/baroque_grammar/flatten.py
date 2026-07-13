"""Flatten a resolved sentence tree into Sigma WalkSteps (doc SS6 stage 2).

A transparent GROUP inlines its children (no bracket); a CONTRAST PANEL becomes a
WalkStep with a nested body (and ``fresh_frame`` for a delegate); an atomic verb
becomes a leaf WalkStep. A surviving HOLE is a hard error -- a resolved sentence
must have every hole bound. ``_view_of`` reads the Sigma-relevant params out of
the phase into a PhaseView; note-body params are ignored here (the type-check is
note-free).
"""
from baroque_grammar.grammar_errors import located
from baroque_grammar.phase import Phase, is_group, is_panel
from baroque_grammar.phase_view import PhaseView, WalkStep


def flatten(*, node: str, phases: tuple[Phase, ...]) -> tuple[WalkStep, ...]:
    """The WalkStep sequence for a resolved sentence tree."""
    steps: list[WalkStep] = []
    for phase in phases:
        steps.extend(_flatten_phase(node=node, phase=phase))
    return tuple(steps)


def flatten_phases(*, node: str, phases: tuple[Phase, ...]) -> tuple[Phase, ...]:
    """The flat ATOMIC-phase sequence for deployment (SS6 stage 8): transparent GROUPs
    inlined, atoms + CONTRAST panels kept as units. Carries every phase param (unlike
    the Sigma WalkSteps); a surviving HOLE is fatal."""
    out: list[Phase] = []
    for phase in phases:
        assert not phase.hole, located(
            node=node, dimension="sentence",
            fix=f"phase {phase.id!r} is a surviving HOLE -- bind it before deploy")
        if is_group(phase=phase):
            out.extend(flatten_phases(node=node, phases=phase.sub))
            continue
        out.append(phase)
    return tuple(out)


def _flatten_phase(*, node: str, phase: Phase) -> list[WalkStep]:
    assert not phase.hole, located(
        node=node, dimension="sentence",
        fix=f"phase {phase.id!r} is a surviving HOLE -- bind it before realisation")
    if is_group(phase=phase):
        return list(flatten(node=node, phases=phase.sub))
    if is_panel(phase=phase):
        return [WalkStep(
            view=_view_of(phase=phase),
            sub=flatten(node=node, phases=phase.sub), fresh_frame=phase.fresh_frame)]
    return [WalkStep(view=_view_of(phase=phase), sub=(), fresh_frame=False)]


def _view_of(*, phase: Phase) -> PhaseView:
    return PhaseView(
        verb=phase.verb,
        referent=phase.get(key="referent"),
        referent_b=phase.get(key="referent_b"),
        target_region=phase.get(key="target_region"),
        purpose=phase.get(key="purpose"),
        finality=phase.get(key="finality"),
        locus_region=phase.get(key="locus_region"),
        recap=bool(phase.get(key="recap")),
        invertible=bool(phase.get(key="invertible")),
        sign=phase.get(key="sign"),
        forces_target=phase.get(key="forces_target"),
        currency_target=phase.get(key="currency_target"),
    )
