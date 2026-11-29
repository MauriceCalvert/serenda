"""figure_memory_registration -- M1.0's pre-registration, read FIRST and WHOLE (figure_memory.md sec 2.1).

`data/mined/nvoice/figure_memory/preregistration.yaml` (schema `figure_memory`, version 1) is the design's CHOICES
for F1-F8: the populations each item reads BY ROLE, the refusals each population's reading applies, F1's
carry-regime rule, the priors to reproduce (F1 on m1_pilot, F4 on the beat-parallels archive), F3's decision rule
and the quoted context priors. `SPEC` below is its complete key tree, every leaf typed; it is checked whole through
`nvoice_preregistration`'s exact-key reader before canonical.db is opened, so a registration the code does not
implement stops the run there and never mid-way (the S0 convention, `tools/research/nvoice_preregistration.py`).

Cross-checks a per-key reader cannot see: every population an item reads registers its refusals and every
registered population is read (a dead registration is refused as loudly as a missing one); every population is
declared in `data/selection/populations.yaml`; F1's prior rows are exactly its reproduce population's members,
and its regime rule is a threshold with a margin inside it. The digest is the file AS GIT STORES IT (CRLF read
as LF), so the provenance pin reproduces on every checkout.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping

import nvoice_preregistration as pre
from corpus.tools.canonical.canonical_inputs import text_digest_of
from figure_memory_corpus import REFUSALS
from nvoice_movement_key import key_from_triple
from nvoice_provenance import staged_dir
from nvoice_settings import POPULATION_DATA

HOME = staged_dir("figure_memory")
SCHEMA = "figure_memory"
VERSION = 1
F3_RULES = ("own_median_below_outgoing_median",)    # the decision F3 implements
F3_OTHERWISE = ("design_stop",)
F1_ROW_KEYS = (
    "movement", "metre", "bars", "actuators", "off_bar_notes_dropped", "mean_struck_pitches", "pairs", "chord_change",
    "equal_cardinality", "voice_led", "voice_led_at_chord_change", "equal_cardinality_at_chord_change", "rank_strands",
    "rank_strands_chord_change", "rank_strands_b4", "nearest_strands", "nearest_strands_b4", "bass_strand",
    "upper_strands_voice_led", "common_pcs_kept", "common_pcs_kept_b4", "centre_move", "opening_move_le2",
    "runner_literal_pairs", "pattern", "running_line", "opening_over_bass", "literal_repeats")
_TOP_KEYS = ("schema", "version", "source", "refusals", "items")
Leaf = Callable[[object, str], None]


def _text(raw: object, where: str) -> None:
    assert isinstance(raw, str) and raw.strip(), f"{where}: expected non-empty text, got {raw!r}"


def _count(raw: object, where: str) -> None:
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0, f"{where}: expected a count, got {raw!r}"


def _num(raw: object, where: str) -> None:
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool), f"{where}: expected a number, got {raw!r}"


def _share(raw: object, where: str) -> None:
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool) and 0 <= raw <= 1, (
        f"{where}: expected a share in [0, 1], got {raw!r}")


def _flag(raw: object, where: str) -> None:
    assert isinstance(raw, bool), f"{where}: expected true or false, got {raw!r}"


def _null(raw: object, where: str) -> None:
    assert raw is None, f"{where}: M1.0 registers no band on this prior (quoted, never judged); write null, got {raw!r}"


def _pop(raw: object, where: str) -> None:
    assert isinstance(raw, str) and raw in POPULATION_DATA.populations, (
        f"{where}: {raw!r} is not a population declared in data/selection/populations.yaml "
        f"({sorted(POPULATION_DATA.populations)})")


def _token(allowed: tuple[str, ...]) -> Leaf:
    def check(raw: object, where: str) -> None:
        assert raw in allowed, f"{where}: {raw!r} is not implemented; this tool implements {list(allowed)}"
    return check


def _f1_rows(raw: object, where: str) -> None:
    assert isinstance(raw, list) and raw, f"{where}: expected the pilot's rows as a non-empty list, got {raw!r}"
    for i, row in enumerate(raw):
        key_from_triple(pre.exact(row, F1_ROW_KEYS, where=f"{where}[{i}]")["movement"], source=f"{where}[{i}]")


def _refusals(raw: object, where: str) -> None:
    assert isinstance(raw, dict) and raw, f"{where}: expected a mapping population -> refusals, got {raw!r}"
    for name, tokens in raw.items():
        _pop(name, f"{where}.{name}")
        assert isinstance(tokens, list) and len(set(tokens)) == len(tokens) and set(tokens) <= set(REFUSALS), (
            f"{where}.{name}: expected distinct refusals out of {list(REFUSALS)}, got {tokens!r}")


def _roles(*roles: str) -> dict[str, Leaf]:
    return {role: _pop for role in roles}


# The registration's complete key tree: a dict is a block read by exact keys, a callable a typed leaf.
SPEC: Mapping[str, object] = {
    "f1_carry": {"populations": _roles("reproduce", "read"),
                 "regime_rule": {"statistic": _text, "pattern_at_least": _share, "unclassified_margin": _share,
                                 "as_written": _text},
                 "prior": {"source": _text, "population": _pop, "precision": _text, "rows": _f1_rows}},
    "f2_opening": {"populations": _roles("read", "prior"),
                   "prior": {"source": _text, "population": _pop, "band": _null, "as_written": _text,
                             "opening_over_bass": {"third": _share, "sixth": _share, "fifth_or_octave": _share}}},
    "f3_hand_carry": {"populations": _roles("read"),
                      "decision_rule": {"stands_iff": _token(F3_RULES), "otherwise": _token(F3_OTHERWISE),
                                        "as_written": _text},
                      "context": {"value": _text, "source": _text, "reading": _text}},
    "f4_weak_attacks": {"populations": _roles("read", "sensitivity"), "sensitivity": _text,
                        "prior": {"source": _text, "population": _pop, "bars": _count, "weak_attacks": _count,
                                  "dissonant": _count, "dissonant_share": _share, "perfect_share": _share,
                                  "held": _count, "held_unresolved": _count, "held_unresolved_per_100_bars": _num,
                                  "precision": _text, "as_written": _text}},
    "f5_perfect_family": {"populations": _roles("read", "sensitivity"), "context": _text,
                          "prior": {"source": _text, "population": _pop, "family": _text, "per_100_bars": _num,
                                    "band": _null}},
    "f6_voicing": {"populations": _roles("read"), "registration": _text},
    "f7_echo": {"populations": _roles("read"),
                "ruler": {"source": _text, "echo_intervals": _count, "semitone_exact": _flag},
                "prior": {"source": _text, "referent": _text, "value": _share, "band": _null}},
    "f8_rub": {"populations": _roles("read"), "registration": _text},
}


def _check(raw: object, spec: object, where: str) -> None:
    """`raw` against one node of SPEC: a block by exact keys, recursively, or a typed leaf."""
    if not isinstance(spec, dict):
        spec(raw, where)
        return
    body = pre.exact(raw, tuple(spec), where=where)
    for key, sub in spec.items():
        _check(body[key], sub, f"{where}.{key}")


@dataclass(frozen=True)
class Registration:
    path: Path
    sha256: str                                   # as git stores the file (CRLF read as LF)
    refusals: Mapping[str, frozenset[str]]        # population -> the refusals its reading applies
    items: Mapping[str, Mapping[str, object]]     # item name -> its checked block

    def populations(self, item: str) -> Mapping[str, str]:
        """The item's populations by ROLE (`read`, `reproduce`, `sensitivity`, `prior`)."""
        assert item in self.items, f"no registered item {item!r}; registered {sorted(self.items)}"
        return self.items[item]["populations"]


def _cross_check(items: Mapping[str, Mapping[str, object]], refusals: Mapping[str, object], where: str) -> None:
    named = {p for block in items.values() for p in block["populations"].values()}
    named |= {block["prior"]["population"] for block in items.values() if "population" in block.get("prior", {})}
    assert named == set(refusals), (
        f"{where}: every population an item reads registers its refusals, and every registered one is read; "
        f"read {sorted(named)}, registered {sorted(refusals)}")
    f1 = items["f1_carry"]
    rule, prior = f1["regime_rule"], f1["prior"]
    assert 0 < rule["unclassified_margin"] < rule["pattern_at_least"] < 1, (
        f"{where}: f1_carry.regime_rule: the margin must lie inside the threshold, both inside (0, 1): {rule}")
    assert prior["population"] == f1["populations"]["reproduce"], (
        f"{where}: f1_carry.prior.population must be the population F1 reproduces it on")
    rows = [key_from_triple(r["movement"], source=where) for r in prior["rows"]]
    members = POPULATION_DATA.population(prior["population"]).members
    assert sorted(rows) == sorted(members), (
        f"{where}: f1_carry.prior.rows are {[k.label for k in rows]}, not {prior['population']}'s members "
        f"{[k.label for k in members]}; the prior is that population's rows, one each")


def read(directory: Path = HOME) -> Registration:
    """The registration in `directory`, checked whole. Called before the corpus is opened."""
    body = pre.read(directory, schema=SCHEMA, version=VERSION, keys=_TOP_KEYS)
    where = str(directory / pre.REGISTRATION_FILE)
    _text(body["source"], f"{where}: source")
    _refusals(body["refusals"], f"{where}: refusals")
    _check(body["items"], SPEC, f"{where}: items")
    _cross_check(body["items"], body["refusals"], where)
    return Registration(path=directory / pre.REGISTRATION_FILE, sha256=text_digest_of(path=where),
                        refusals={n: frozenset(t) for n, t in body["refusals"].items()}, items=body["items"])
