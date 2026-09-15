"""Where a slice's data lives. One function, because four callers used to answer it apart.

`data/mined/<slice>/` is the analysis pipeline's ONE data home (operator ruling 2026-08-02):

    all data input and output by the analysis pipeline must live together in
    data/mined/[slice]. src/analysis may not contain any data that changes at each
    mining run.

So the digests the agent step reads, the discovery, the decorated set, the mined grammars
and the payload are one slice's data and sit together, COMMITTED. A mined grammar is corpus
work rather than scratch, and the digests that produced it are the same claim about the same
corpus generation -- separating them is how one half goes stale without the other noticing.

This is its own module rather than another function in `selection.py` for a plain reason:
that module is already 90 statements against an M008 cap of 80, and a shared convention is
not a good excuse to push a module further past a law it already breaks.

It replaces four independent computations of the same path -- the engine, `analyse.py`,
`tools/analysis/detect_eval.py` (now `detect_eval_workset.py`) and `mine_figure_recipes.py` -- three
of which read
`Path(analysis.__file__).parent / "runs"`, putting per-run data inside the INSTALLED package
(A007/L017).
"""
from __future__ import annotations

import os

_MINED = ("data", "mined")
# BOTH separators, always. The guard used to read `os.sep not in slice_name`, which on
# Windows is `\\` alone -- so `../other` passed it and `normpath` then resolved the join to a
# directory OUTSIDE data/mined/, which is the one thing the guard exists to prevent. A
# platform-dependent guard against a platform-independent string is a hole by construction.
_SEPARATORS = ("/", "\\")


def mined_dir(slice_name: str) -> str:
    """`<repo>/data/mined/<slice>/`, absolute. The caller creates it; this only names it."""
    assert slice_name, "a slice needs a name before it can have a data directory"
    assert not os.path.isabs(slice_name) and not any(
            sep in slice_name for sep in _SEPARATORS), (
        f"slice name {slice_name!r} is a path, not a name -- `mined_dir` joins it under "
        f"data/mined/ and a separator would escape that directory")
    assert slice_name not in (os.curdir, os.pardir), (
        f"slice name {slice_name!r} names data/mined/ itself or its parent, not a slice "
        f"inside it")
    here = os.path.dirname(os.path.abspath(__file__))
    # src/analysis/io/ -> three hops to the repo root, as `selection.default_corpus` does.
    return os.path.normpath(os.path.join(here, "..", "..", "..", *_MINED, slice_name))
