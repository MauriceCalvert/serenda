"""Recursive helpers over a sentence phase-tree (ids are unique across the tree).

A sentence is a tuple of Phases, each possibly holding children (``sub``). Patch
ops address a phase by id at any depth, so find / replace / insert recurse. Ids
are unique across the whole tree (the insert-collision guard enforces it), so the
first match is the only match.
"""
from dataclasses import replace

from baroque_grammar.phase import Phase


def all_ids(*, phases: tuple[Phase, ...]) -> list[str]:
    """Every phase id in the tree, in walk order (for the preservation check)."""
    out: list[str] = []
    for p in phases:
        out.append(p.id)
        out.extend(all_ids(phases=p.sub))
    return out


def find(*, phases: tuple[Phase, ...], target: str) -> "Phase | None":
    """The phase with id ``target`` anywhere in the tree, or None."""
    for p in phases:
        if p.id == target:
            return p
        hit = find(phases=p.sub, target=target)
        if hit is not None:
            return hit
    return None


def replace_phase(
    *, phases: tuple[Phase, ...], target: str, new: Phase,
) -> tuple[Phase, ...]:
    """A copy of the tree with the phase id ``target`` replaced by ``new``."""
    out: list[Phase] = []
    for p in phases:
        if p.id == target:
            out.append(new)
            continue
        out.append(replace(p, sub=replace_phase(phases=p.sub, target=target, new=new)))
    return tuple(out)


def insert_relative(
    *, phases: tuple[Phase, ...], anchor: str, before: bool, new: Phase,
) -> tuple[Phase, ...]:
    """A copy of the tree with ``new`` spliced before/after the ``anchor`` phase."""
    out: list[Phase] = []
    for p in phases:
        if p.id == anchor:
            out.extend((new, p) if before else (p, new))
            continue
        out.append(replace(
            p, sub=insert_relative(phases=p.sub, anchor=anchor, before=before, new=new)))
    return tuple(out)
