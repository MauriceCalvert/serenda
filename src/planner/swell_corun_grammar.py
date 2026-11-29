"""Loader for the mined SWELL CO-RUN grammar (stage A3b.0's artefact, `data/mined/<schedule_type>/swell_corun.yaml`,
written by `tools/research/mine_swell_corun.py`, whose docstring holds the rules; `output/nvoice_parts/a3b/design.md` S6.1).

Per swell member of the break grammar: its MECHANISM (`co_run`, `figure_fill`, `ornament`) and, for a co-run, its bar
classes (B both run, F the figure runs, C the second runs), the RELATION of the second's travel to the figure's
(`with` +1, `against` -1), the member's own SIGN (the direction where our runner holds) and the SHAPE of its second
(`line` | `outline`, A3b.3: the co-run's one derivation, `common.domain_corun.CORUN_DERIVATIONS`). Defensive: external YAML is
assumed faulty, every field read is checked, and a drawn member with no row is refused by name.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import MINED_DIR
from common.domain_corun import CORUN_CLASSES, CORUN_DERIVATIONS

_FILE: str = "swell_corun.yaml"
_SCHEMA: str = "swell_corun/1"
MECHANISM_CO_RUN: str = "co_run"
# Every mechanism the mine writes, with the trace's words for it (`swell_corun.swell_clause`): one home for both.
MECHANISM_SAYS: dict[str, str] = {MECHANISM_CO_RUN: "a co-run", "figure_fill": "a figure fill", "ornament": "an ornament"}
_MECHANISMS: frozenset[str] = frozenset(MECHANISM_SAYS)
_RELATIONS: dict[str, int] = {"with": 1, "against": -1}


@dataclass(frozen=True)
class SwellMember:
    work: str                         # "BWV 863"
    mechanism: str
    bar_classes: tuple[str, ...]      # () unless a co-run
    relation: int                     # +1 with / -1 against; 0 unless a co-run
    sign: int                         # the member's own direction, +1 / -1; 0 unless a co-run
    shape: str                        # the second's shape, one of CORUN_DERIVATIONS; "" unless a co-run


@dataclass(frozen=True)
class SwellCorunGrammar:
    members: dict[str, SwellMember]

    def member(self, work: str) -> SwellMember:
        assert work in self.members, (
            f"the drawn swell member {work!r} has no row in {_FILE} (rows: {sorted(self.members)}); re-run "
            f"tools/research/mine_swell_corun.py over the break grammar's swell members")
        return self.members[work]


def swell_corun_path(*, schedule_type: str) -> Path | None:
    """The slice's co-run grammar, beside its break grammar, or None where the slice ships none (its swells keep the
    legacy placement, `swell_corun.place_swell`)."""
    path: Path = MINED_DIR / schedule_type / _FILE
    return path if schedule_type and path.is_file() else None


def load_swell_corun(path: Path | None) -> SwellCorunGrammar:
    assert path is not None, f"a realised or co-run-read swell needs its slice's {_FILE}; this slice ships none"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(raw, dict) and raw.get("schema") == _SCHEMA and isinstance(raw.get("members"), dict), (
        f"{path}: not a {_SCHEMA} file with a `members` map; regenerate it with tools/research/mine_swell_corun.py")
    return SwellCorunGrammar(members={work: _member(work=work, row=row, path=path)
                                      for work, row in raw["members"].items()})


def _member(*, work: str, row: object, path: Path) -> SwellMember:
    tag: str = f"{path} member {work!r}"
    assert isinstance(row, dict) and row.get("mechanism") in _MECHANISMS, (
        f"{tag}: no mechanism of {sorted(_MECHANISMS)}")
    if row["mechanism"] != MECHANISM_CO_RUN:
        return SwellMember(work=work, mechanism=row["mechanism"], bar_classes=(), relation=0, sign=0, shape="")
    classes = row.get("bar_classes")
    assert isinstance(classes, str) and classes and set(classes) <= CORUN_CLASSES, (
        f"{tag}: a co-run with no bar classes over {sorted(CORUN_CLASSES)} (got {classes!r})")
    assert row.get("relation") in _RELATIONS and row.get("sign") in (1, -1), (
        f"{tag}: a co-run needs a relation of {sorted(_RELATIONS)} and a sign of +1 / -1 (got "
        f"{row.get('relation')!r}, {row.get('sign')!r})")
    assert row.get("second_shape") in CORUN_DERIVATIONS, (
        f"{tag}: a co-run needs its second's shape, one of {CORUN_DERIVATIONS} (got {row.get('second_shape')!r}); "
        f"re-run tools/research/mine_swell_corun.py (A3b.3 added the field)")
    return SwellMember(work=work, mechanism=MECHANISM_CO_RUN, bar_classes=tuple(classes),
                       relation=_RELATIONS[row["relation"]], sign=row["sign"], shape=row["second_shape"])
