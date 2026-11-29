# Duration convention: whole-note units.

"""The READER for the canon rhythm mine (`data/mined/_corpus/canon_rhythm.yaml`, spec S1.2).

Split from `gesture_rhythm` so the DRAW and the table it draws from are each small enough to read
whole (M008), and so the loader can be exercised on a hand-written table without a composer.

Defensive throughout, because this is external data: a missing file, a class the mine marked
`insufficient_n`, a share distribution that does not sum to one, or a value off the composer's
1/16 cell grid all REFUSE with the fix named (L021). None of them falls back to the invention
constants -- a canon composed on the invention grammar is the defect this table exists to remove.
"""

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import yaml

from common.constants import CANON_MINE_SHARE_PRECISION, MINED_DIR

_TABLE_PATH = MINED_DIR / "_corpus" / "canon_rhythm.yaml"
_GRID_UNIT: Fraction = Fraction(1, 16)
# The mine rounds each share to `CANON_MINE_SHARE_PRECISION` decimals, so a distribution of N
# values can only sum to 1 within N of those quanta. The tolerance is DERIVED from that rather than
# authored beside it: an absolute 1e-6 was tighter than the file the emitter can write, and called
# a correct thirteen-value table corrupt. A real corruption misses by orders of magnitude more.
_SHARE_QUANTUM: float = 10.0 ** -CANON_MINE_SHARE_PRECISION
_CANONIC: str = "canonic"


@dataclass(frozen=True)
class CanonRhythmTable:
    """One metre class's drawable rhythm shares for one role."""

    cls: str
    role: str
    movements: int
    window_minim_share: float
    window_rest_share: float
    long_value_share: dict[Fraction, float]
    rest_length_share: dict[Fraction, float]


@lru_cache(maxsize=1)
def _document() -> dict:
    assert _TABLE_PATH.is_file(), (
        f"missing {_TABLE_PATH}; the canon subject rhythm is DRAWN from it -- regenerate it with "
        f"`python tools/research/mine_canon_rhythm.py --db <main checkout>/corpus/canonical.db` (the corpus "
        f"is gitignored and lives in the main checkout only)")
    doc = yaml.safe_load(_TABLE_PATH.read_text(encoding="utf-8"))
    classes = (doc or {}).get("classes")
    assert classes, f"{_TABLE_PATH} has no `classes` section; regenerate it"
    return doc


def _shares(raw: object, *, field: str, cls: str) -> dict[Fraction, float]:
    """A `{value: share}` distribution, validated: on the 1/16 grid and summing to one."""
    assert isinstance(raw, dict) and raw, (
        f"{_TABLE_PATH} class {cls!r} `{field}` must be a non-empty mapping, got {raw!r}")
    out: dict[Fraction, float] = {Fraction(str(k)): float(v) for k, v in raw.items()}
    off_grid = [v for v in out if (v / _GRID_UNIT).denominator != 1]
    assert not off_grid, (
        f"{_TABLE_PATH} class {cls!r} `{field}` carries value(s) {off_grid} off the composer's "
        f"1/16 cell grid; the mine must quantise before writing, so re-mine rather than round here")
    assert abs(sum(out.values()) - 1.0) <= len(out) * _SHARE_QUANTUM, (
        f"{_TABLE_PATH} class {cls!r} `{field}` shares sum to {sum(out.values())}, not 1 (within "
        f"the {len(out)} x {_SHARE_QUANTUM} the mine's own rounding allows); the table is corrupt "
        f"-- re-mine it with tools/research/mine_canon_rhythm.py")
    return out


def canon_rhythm_table(*, cls: str, role: str = _CANONIC) -> CanonRhythmTable:
    """The mined table for one metre class and role, or a refusal naming the mine."""
    classes: dict = _document()["classes"]
    assert cls in classes, (
        f"{_TABLE_PATH} has no metre class {cls!r} (it holds {sorted(classes)}); the corpus canons "
        f"attest no piece in that metre -- compose the canon in an attested metre, or widen the "
        f"mine's population")
    block = classes[cls].get(role)
    assert isinstance(block, dict) and not block.get("insufficient_n"), (
        f"{_TABLE_PATH} class {cls!r} role {role!r} is {block!r}: the corpus carries too few "
        f"movements there for a grammar. Compose in an attested metre class, or widen the mine's "
        f"population -- there is no fallback table")
    return CanonRhythmTable(
        cls=cls, role=role, movements=int(block["movements"]),
        window_minim_share=float(block["two_bar_window"]["with_minim"]),
        window_rest_share=float(block["two_bar_window"]["with_rest"]),
        long_value_share=_shares(block["long_value_share"], field="long_value_share", cls=cls),
        rest_length_share=_shares(block["rest_length_share"], field="rest_length_share", cls=cls))
