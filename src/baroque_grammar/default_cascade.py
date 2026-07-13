"""The ranked default cascade (doc SS2.3).

Defaults are last-writer-wins, pinned by the total order spine < mode < national <
character. Spine nodes cascade root->leaf (later spine writers legally override
earlier ones). Mixins are applied in rank order, so a higher-rank mixin overrides
a lower one. Two mixins of the SAME class writing the SAME default key is a hard
error (no intra-class tie-break) -- the one place the cascade refuses to guess.
"""
from baroque_grammar.grammar_node import GrammarNode

_SPINE = "spine"
_RANK: dict[str, int] = {"spine": 0, "mode": 1, "national": 2, "character": 3}


def _write(*, acc: dict, source: GrammarNode, klass: str) -> None:
    rank: int = _RANK[klass]
    for key, value in source.default_map().items():
        prior = acc.get(key)
        assert not (prior is not None and prior[1] == klass and klass != _SPINE), (
            f"two {klass} mixins both write default {key!r} -- no intra-class tie-break")
        acc[key] = (rank, klass, value)


def cascade_defaults(
    *, chain: list[GrammarNode], mixins: list[GrammarNode],
) -> tuple[tuple[str, object], ...]:
    """Fold spine defaults (root->leaf) then mixins (by rank) into sorted pairs."""
    acc: dict = {}
    for node in chain:
        _write(acc=acc, source=node, klass=_SPINE)
    for mixin in sorted(mixins, key=lambda m: _RANK[m.mixin_class]):
        _write(acc=acc, source=mixin, klass=mixin.mixin_class)
    return tuple(sorted(((key, cell[2]) for key, cell in acc.items()), key=lambda kv: kv[0]))
