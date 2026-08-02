"""The engine-owned GRAMMAR registry -- the `data/genres/` bridge (E2, harness S7.4).

`registry` binds a FIGURE name to a callable; this binds a GRAMMAR name to the body
renderer that interprets its four-layer stack. Same inversion, one level up: the engine
owns the table, a grammar package registers into it, and shared code never imports a
genre.

WHY THIS IS THE BRIDGE, and why it is not "the model uses the shallow vector when the
field is absent". A Form model is selected by `form:` through `composition_model.MODELS`
and each model has a SINGLE, fixed `render_body` -- `RitornelloModel` always uses the deep
grammar, and there is no shallow path inside it. So a genre YAML naming `grammar: <name>`
cannot be honoured by any existing model; it needs one dispatch point that consults the
resolved brief, which is `composition_model.base.render_body` (harness S7.4). This is the
table that dispatch reads.

THE FORM-GRAMMAR RELATION, pinned as S7.4 requires a decision rather than a default: a
grammar **overrides the model's body**, and does not imply a form. The model still owns
its per-form ORCHESTRATION -- ritornello's da-capo A B A-prime replay and its cadence
splice stay in `RitornelloModel.render_body` (S7.3), because that shape is the genre's and
not the engine's -- so a grammar that wants that orchestration registers a renderer that
does it. The engine offers segment-level interpretation; it does not offer a form.

EMPTY TODAY, and that is the honest state. `ritornello` is not registered here: it reaches
its grammar through `RitornelloModel`, which E1 kept for byte-identity, and re-pointing it
through this table would move notes for a refactor's convenience. The bridge is built and
proven by its reject fixtures; the first genre to USE it is the first one analysed to a
grammar by the harness this all exists to complete.
"""
from __future__ import annotations

from typing import Callable

# The body renderer a grammar registers: it takes the same keyword arguments
# `composition_model.base.render_body` does and returns the same notes. Typed loosely
# because importing the domain types here would make the engine import the composer, which
# is the direction A009 forbids.
GrammarBody = Callable[..., list]

_GRAMMARS: dict[str, GrammarBody] = {}


def register_grammar(*, name: str, body: GrammarBody) -> None:
    """Bind a grammar name to its body renderer. A duplicate is a wiring bug -- two
    packages claiming one `grammar:` value -- not data, so it throws."""
    assert name, "a grammar must be registered under a non-empty name"
    assert name not in _GRAMMARS, (
        f"grammar {name!r} already registered; each grammar name must be unique across "
        f"the engine registry"
    )
    _GRAMMARS[name] = body


def get_grammar(name: str) -> GrammarBody:
    """The registered body renderer for a grammar name.

    THROWS on an unknown name rather than falling back to the model's own body, and that
    is the whole point of the gate: a genre YAML naming a grammar nobody registered would
    otherwise compose silently as though the field were absent, which is the fallback sin
    in a new place. The message names what IS registered so a typo is one read away from
    its fix.
    """
    body: GrammarBody | None = _GRAMMARS.get(name)
    assert body is not None, (
        f"unknown grammar {name!r}; registered: {sorted(_GRAMMARS) or '<none>'}. A genre "
        f"YAML's `grammar:` names a four-layer stack under data/grammars/ whose package "
        f"must register a body renderer through `grammar.grammar_registry`."
    )
    return body


def registered_grammars() -> tuple[str, ...]:
    """Every registered grammar name, for a diagnostic or a test."""
    return tuple(sorted(_GRAMMARS))
