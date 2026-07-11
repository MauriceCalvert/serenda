"""Genre verb packages for the grammar engine (one sub-package per grammar).

Each `verbs/<name>/` package registers its verbs into the engine-owned registry
(`grammar.registry`) at import time (the entry-point pattern, like
`composition_model.MODELS`); the shared engine never imports a genre.
"""
