"""Where a solo line's rules live: the SLICE its genre names.

A solo line plans from one family's rule files, `data/grammars/<slice>/`, named by the genre file's
`plan_models:` (the passage engine's `frame.yaml` and `passages.yaml`). The harmonic walk's own grammar is named
apart, by `walk_grammar:` (`docs/Tier3_Design/violin_prelude.md` S11.7), so a family may walk on another family's
walk grammar while its plan stays its own: both preludes walk `bowed_prelude`
(`docs/Tier3_Design/cello_prelude_passage.md` S5.3). The weave's model files left with it (S5.5). The Form
never names a slice itself (M010).
"""
from __future__ import annotations

import os

import yaml

from common.constants import _ROOT

_DATA = "data"
_GRAMMARS = "grammars"


def slice_dir(*, slice_name: str) -> str:
    """`data/grammars/<slice_name>`, the slice name refused unless it is one plain path component."""
    assert isinstance(slice_name, str) and slice_name and "/" not in slice_name and "\\" not in slice_name and (
        slice_name not in (".", "..")), (
        f"the slice {slice_name!r} (a genre's plan_models or walk_grammar) must be a plain directory name")
    root = os.path.join(_ROOT, _DATA, _GRAMMARS, slice_name)
    assert os.path.isdir(root), f"no {_GRAMMARS} directory {root!r}; the genre's plan_models or walk_grammar names it"
    return root


def read_grammar(*, slice_name: str, name: str) -> dict:
    """One rule file of the slice -- an authored rule file or the promoted walk grammar -- as a mapping."""
    path = os.path.join(slice_dir(slice_name=slice_name), name)
    assert os.path.isfile(path), f"{path} is missing: the slice the genre names holds no such rule file"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict), f"{path} does not hold a grammar mapping"
    return raw
