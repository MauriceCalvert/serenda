"""Phase -- one node of a sentence tree (doc SS3 phase_sequence).

A phase is atomic (a verb + params), a HOLE (unbound, to be filled by ``bind``),
a transparent GROUP (``verb=None`` with children -- e.g. the root's BODY bound to
the arch, walked inline), or a CONTRAST PANEL (``verb=CONTRAST`` with children,
optionally a ``fresh_frame`` delegate). ``params`` is a key-sorted tuple of pairs
so the phase is frozen + hashable (L022); the Sigma-relevant keys are read out in
``phase_view_of`` (flatten.py). Note-body params ride here too, unread by Sigma.
"""
from dataclasses import dataclass

from baroque_grammar.verb_name import Verb


@dataclass(frozen=True)
class Phase:
    id: str
    verb: "Verb | None" = None
    params: tuple[tuple[str, object], ...] = ()
    hole: bool = False
    optional: bool = False
    weight: int = 1
    fresh_frame: bool = False
    sub: tuple["Phase", ...] = ()

    def get(self, *, key: str) -> object:
        """The value of a param key, or None if the phase does not carry it."""
        for name, value in self.params:
            if name == key:
                return value
        return None


def phase(
    *, id: str, verb: "Verb | None" = None, params: "dict | None" = None,
    hole: bool = False, optional: bool = False, weight: int = 1,
    fresh_frame: bool = False, sub: tuple[Phase, ...] = (),
) -> Phase:
    """Build a Phase, packing ``params`` into the frozen key-sorted pair tuple."""
    items = tuple(sorted((params or {}).items(), key=lambda kv: kv[0]))
    return Phase(
        id=id, verb=verb, params=items, hole=hole, optional=optional,
        weight=weight, fresh_frame=fresh_frame, sub=sub,
    )


def is_group(*, phase: Phase) -> bool:
    """A transparent container (bound BODY): walked inline, not a bracket."""
    return phase.verb is None and not phase.hole and len(phase.sub) > 0


def is_panel(*, phase: Phase) -> bool:
    """A CONTRAST panel: walked as a Sigma bracket (same frame or a delegate)."""
    return phase.verb is Verb.CONTRAST
