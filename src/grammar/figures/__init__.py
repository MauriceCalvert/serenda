"""Genre figure packages for the grammar engine (one sub-package per grammar).

Each `figures/<name>/` package registers its figures into the engine-owned registry
(`grammar.registry`) at import time (the entry-point pattern, like
`composition_model.MODELS`); the shared engine never imports a genre.
"""
