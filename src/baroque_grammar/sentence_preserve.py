"""The preservation invariant + spine-only guard (doc SS2.4).

Preservation: a child's resolved sentence must contain every ANCESTOR phase id,
in the ancestors' relative order (a subsequence embedding). This is the checkable
meaning of "sentence refinement" -- the naive subset claim is false for this
stratum. Spine-only: a mixin may not patch the sentence at all. Both ship the
fixtures they must reject (E007).
"""
from baroque_grammar.grammar_errors import located
from baroque_grammar.phase import Phase
from baroque_grammar.sentence_tree import all_ids

_DIM = "sentence"


def _is_subsequence(*, sub: list[str], seq: list[str]) -> bool:
    """True iff ``sub`` embeds in ``seq`` in order (a shared consuming iterator)."""
    it = iter(seq)
    return all(any(x == y for y in it) for x in sub)


def assert_preservation(
    *, node: str, ancestor_phases: tuple[Phase, ...], child_phases: tuple[Phase, ...],
) -> None:
    """The child sentence must embed every ancestor id, in order."""
    ancestor_ids = all_ids(phases=ancestor_phases)
    child_ids = all_ids(phases=child_phases)
    assert _is_subsequence(sub=ancestor_ids, seq=child_ids), located(
        node=node, dimension=_DIM,
        fix=(f"child dropped or reordered an ancestor phase; ancestor ids "
             f"{ancestor_ids} must be an in-order subsequence of {child_ids}"))


def assert_spine_only(*, node: str, is_mixin: bool, patch_count: int) -> None:
    """A mixin may not patch the sentence (constraint + default only, SS2.4)."""
    assert (not is_mixin) or patch_count == 0, located(
        node=node, dimension=_DIM,
        fix="a MIXIN may not patch the sentence -- move the phase to a spine node")
