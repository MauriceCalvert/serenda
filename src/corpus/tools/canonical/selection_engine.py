"""The selection rule engine: data in, one winner out (A001/A003, SPEC section 6).

Loads selection_rules.yaml into frozen rule objects and applies them in order to a
(work, ordinal) set's candidate movements -- the set E18 makes a QUERY rather
than a stored fusion. The engine knows six KINDS, each a small pure function; adding a
criterion means adding a rule to the YAML, never an elif here.

The `most_voices` kind is GONE with the voice excision (SPEC section 4, 2026-07-29). It
ranked on a count of inferred lines, and the criterion it wanted -- "more of the
music resolved" -- was never measurable: it decided 0 of 1,226 selections while the
column stayed NULL, and the pass that would have filled it degraded every axis it was
measured against (finding 0209). `tracks` remains as the certain, GIVEN actuator
count, admitted only as a ratio (SPEC section 14) like every other count key.

SPEC section 14 is enforced at LOAD: a ranked key naming a raw count column without
`ratio: true` is refused, because an encoding with a written-out repeat must not read
as richer.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable

import yaml

from corpus.tools.canonical.canonical_constants import DCML_FILE_PREFIX

# Columns that grow with the amount of music; ranking on them raw would prefer a
# written-out repeat, which is not modelled. Admitted only as ratios over `notes`.
_COUNT_COLUMNS = frozenset({"notes", "junk_notes", "duration_doubt",
                            "onsets_displaced", "nonbinary_durations", "actuators"})

# The columns a ranked key may name -- exactly what canonical_select projects onto a
# candidate. A key outside this set would compare every candidate equal and disappear
# without a word, so it is refused at load rather than silently ignored.
#
# `tempo_events` is GONE: tempo is dropped entire (E13), so a rule preferring expression
# in the tempo map over expression baked into onsets has nothing left to read. It was
# the last key in the ranked rule and broke no ties the earlier keys had not.
# `gate_constant` was never ranked (it stores a REGIME, not a magnitude -- ruling D6) and
# is not stored at all now; `tick_lo`/`tick_hi` went with the windows.
RANKABLE = frozenset({"grid_class", "onsets_displaced", "duration_doubt",
                      "metre_reliable", "onset_dispersion", "nonbinary_durations",
                      "notes", "actuators", "is_junk", "ordinal_stated", "substantial"})
_KINDS = ("operator", "score_source", "only_file", "ranked", "named_source",
          "fallback_lowest_file_id")
_BWV_PREFIX = "bwv"          # the bare-catalogue filename family (POP section 1b)


@dataclass(frozen=True)
class RankKey:
    column: str
    order: str                       # 'asc' | 'desc'
    ratio: bool
    rank: tuple[str, ...]            # explicit value order; () when numeric


@dataclass(frozen=True)
class Rule:
    reason: str
    kind: str
    keys: tuple[RankKey, ...]


def load_rules(path: str) -> tuple[Rule, ...]:
    assert os.path.isfile(path), f"selection rules not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("rules"), list), (
        f"{path}: expected a mapping with a 'rules' list")
    rules = tuple(_rule(entry=entry, path=path) for entry in raw["rules"])
    assert rules, f"{path}: the rule table is empty -- nothing would ever be selected"
    return rules


def _rule(*, entry: dict, path: str) -> Rule:
    kind, reason = str(entry.get("kind", "")), str(entry.get("reason", ""))
    assert kind in _KINDS, f"{path}: unknown rule kind {kind!r}; use one of {_KINDS}"
    assert reason, f"{path}: every rule needs a reason (it is stored on the winner)"
    return Rule(reason=reason, kind=kind,
                keys=tuple(_rank_key(raw=k, path=path)
                           for k in entry.get("keys", ())))


def _rank_key(*, raw: dict, path: str) -> RankKey:
    column = str(raw["column"])
    ratio = bool(raw.get("ratio", False))
    assert column in RANKABLE, (
        f"{path}: ranked key {column!r} is not a column the selector reads. A key "
        f"naming an unknown column would sort every candidate equal and vanish "
        f"silently -- use one of {sorted(RANKABLE)}."
    )
    assert column not in _COUNT_COLUMNS or ratio, (
        f"{path}: ranked key {column!r} is a raw count. Written-out repeats are not "
        f"modelled (SPEC section 14), so a longer encoding must not read as better -- give "
        f"the key 'ratio: true' so it is measured per note, or drop it."
    )
    order = str(raw.get("order", "asc"))
    assert order in ("asc", "desc"), f"{path}: {column!r} order must be asc or desc"
    return RankKey(column=column, order=order, ratio=ratio,
                   rank=tuple(str(v) for v in raw.get("rank", ())))


def _sort_value(*, candidate: dict, key: RankKey) -> tuple[int, float]:
    """(missing?, value) -- a NULL always sorts last, never wins a comparison."""
    value = candidate.get(key.column)
    if value is None:
        return (1, 0.0)
    if key.rank:
        assert str(value) in key.rank, (
            f"{key.column} = {value!r} is not in the declared rank order "
            f"{list(key.rank)}; extend the rule table or fix the writer.")
        numeric = float(key.rank.index(str(value)))
    else:
        numeric = float(value) / float(candidate["notes"] or 1) if key.ratio \
            else float(value)
    return (0, -numeric if key.order == "desc" else numeric)


def _ranked(candidates: list[dict], *, keys: tuple[RankKey, ...]) -> list[dict]:
    ordered = sorted(candidates, key=lambda c: tuple(
        _sort_value(candidate=c, key=k) for k in keys))
    best = tuple(_sort_value(candidate=ordered[0], key=k) for k in keys)
    return [c for c in ordered
            if tuple(_sort_value(candidate=c, key=k) for k in keys) == best]


def _score_source(candidates: list[dict]) -> list[dict]:
    """An edited SCORE's transcription over any performance of the same movement (operator ruling
    R1, 2026-10-08, dcml_programme.md): its notes, durations, metre and repeats are the text,
    and its harmony is an expert's. Narrows to the score files; leaves the pool alone where none."""
    return [c for c in candidates
            if os.path.basename(str(c["path"])).startswith(DCML_FILE_PREFIX)]


def _named_source(candidates: list[dict]) -> list[dict]:
    named = [c for c in candidates
             if not os.path.basename(str(c["path"])).lower().startswith(_BWV_PREFIX)]
    return named or candidates


_APPLIERS: dict[str, Callable[[list[dict], Rule], list[dict]]] = {
    "operator": lambda cands, rule: [c for c in cands if c.get("pinned")],
    "score_source": lambda cands, rule: _score_source(cands),
    "only_file": lambda cands, rule: cands if len(cands) == 1 else [],
    "ranked": lambda cands, rule: _ranked(cands, keys=rule.keys),
    "named_source": lambda cands, rule: _named_source(cands),
    "fallback_lowest_file_id": lambda cands, rule: [
        min(cands, key=lambda c: int(c["file"]))],
}


def choose(candidates: list[dict], *, rules: tuple[Rule, ...]) -> tuple[dict, str]:
    """Apply the table in order; returns (winner, reason). Never returns None.

    A rule that narrows the pool without settling it hands the survivors to the next
    rule; a rule that matches nothing leaves the pool alone. The table's last rule is
    a deterministic tiebreak, so the loop always settles -- the closing line is the
    belt for a table whose author forgot to end with one.
    """
    assert candidates, "choose needs at least one candidate movement"
    pool = list(candidates)
    for rule in rules:
        survivors = _APPLIERS[rule.kind](pool, rule)
        if len(survivors) == 1:
            return survivors[0], rule.reason
        if survivors:
            pool = survivors
    return min(pool, key=lambda c: int(c["file"])), rules[-1].reason
