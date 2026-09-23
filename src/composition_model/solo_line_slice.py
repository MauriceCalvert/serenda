"""Where a solo line's data lives: the SLICE its genre names.

A solo line plans from one corpus family's promoted grammar and reads only the surface tables of the
piece's own metre from that family's model files -- no model piece is followed (R10 retired ruling R4,
`docs/Tier3_Design/cello_prelude_rules_layer.md` S12.1; `cello_prelude.md` S8.9). The genre file names
the family with `plan_models:`; its models are `data/models/<slice>/` and its grammar
`data/grammars/<slice>/`. The harmonic walk's own grammar is named apart, by `walk_grammar:`
(`docs/Tier3_Design/violin_prelude.md` S11.7), so a family may walk on another family's walk grammar
while its plan stays its own; every other grammar file is the `plan_models:` slice's. The Form never
names a slice itself (M010).
"""
from __future__ import annotations

import os

import yaml

from common.constants import _ROOT

_DATA = "data"
_KINDS = ("models", "grammars")


def slice_dir(*, kind: str, slice_name: str) -> str:
    """`data/<kind>/<slice_name>`, the slice name refused unless it is one plain path component."""
    assert kind in _KINDS, f"a slice holds {_KINDS}, not {kind!r}"
    assert isinstance(slice_name, str) and slice_name and "/" not in slice_name and "\\" not in slice_name and (
        slice_name not in (".", "..")), (
        f"the slice {slice_name!r} (a genre's plan_models or walk_grammar) must be a plain directory name")
    root = os.path.join(_ROOT, _DATA, kind, slice_name)
    assert os.path.isdir(root), f"no {kind} directory {root!r}; the genre's plan_models or walk_grammar names it"
    return root


def read_grammar(*, slice_name: str, name: str) -> dict:
    """One promoted grammar file of the slice, as a mapping."""
    path = os.path.join(slice_dir(kind="grammars", slice_name=slice_name), name)
    assert os.path.isfile(path), f"{path} is missing: the slice's grammar is promoted before it is read (R7)"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path} does not hold a grammar mapping"
    return raw
