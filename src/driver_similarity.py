"""The final gate's SOURCE FINGERPRINT: the one a genre's plan slice names, if its slice states a similarity rule
(`checker.source_similarity`, `docs/Tier3_Design/chaconne/_readme.md` S8.6).

A slice holding `similarity.yaml` states a gate against its study source; its `fingerprint` record names the hashed
runs, whose run length must be the rule's. A genre with no plan slice, or a slice with no similarity rule, is checked
against no source.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from checker.source_similarity import Fingerprint, load_fingerprint
from common.constants_root import _ROOT
from composition_model.solo_line_frame_records import checked, value_of

_RULE = "similarity.yaml"
_GRAMMARS = ("data", "grammars")


def source_fingerprint(*, plan_models: str) -> Fingerprint | None:
    """The fingerprint the genre's slice names, its run checked against the slice's rule; None where none is named.
    A genre's `plan_models` may name a slice outside `data/grammars/` (a mined slice, a grammar file); it states no
    similarity rule there."""
    if not plan_models:
        return None
    assert "/" not in plan_models and "\\" not in plan_models and plan_models not in (".", ".."), (
        f"plan_models {plan_models!r} must be one plain directory name")
    rule_path = Path(_ROOT).joinpath(*_GRAMMARS, plan_models, _RULE)
    if not rule_path.is_file():
        return None
    rule = checked(doc=yaml.safe_load(rule_path.read_text(encoding="utf-8")), path=str(rule_path))
    run = value_of(doc=rule, path=("run",), where=str(rule_path))
    fingerprint = load_fingerprint(path=Path(_ROOT) / value_of(doc=rule, path=("fingerprint",), where=str(rule_path)))
    assert fingerprint.run == run, (
        f"{rule_path}: the rule's run is {run} but its fingerprint hashes runs of {fingerprint.run}; rebuild the "
        f"fingerprint with tools/corpus/mine_source_fingerprint.py --run {run}")
    return fingerprint
