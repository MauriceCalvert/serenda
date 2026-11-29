"""The weave's PARTS (docs/Tier3_Design/nvoice_parts.md S10.6 items 141-142; the parts core's W).

A woven complex seats one line per PART: a voice key is the part's index (= its track). Which part sounds above
which, which parts lie between two others, and which parts lead and follow a stretto are read HERE, from the
formation, never from an index, save the declared home order (part i holds line i; nvoice_parts.md S10.6 item 142,
T1's to convert). `weave_parts(scoring)` resolves them once per piece onto `WeaveComplex.parts`:

- `order`: the parts top to bottom (`common.imitative_parts.vertical_order`: part order, which every body's
  declared order must agree with, until T1 reads the drawn home windows; a formation whose body order contradicts
  it is refused there, naming T1);
- `first`: the formation's first part (`Formation.first_in_order`); `foundation`: its foundation.

The WHO reads (the stretto's lead and follower, `weave_stretto.stretto_parts`) take the functions, as K10's
`imitative_parts.episode_lead` does; every WHERE read (above, below, between, the tessitura roles) takes `order`.
On every shipped formation `order` is the part order, `first` part 0 and `foundation` the last part (the loader
keeps the foundation last, item 62), so every read equals the old index read.

`TESSITURA_ROLES` names the mined weave grammar's three roles top to bottom
(`data/mined/sinfonias/weave_grammar.yaml`, measured by tessitura over Bach's 15 keyboard sinfonias): the support
rotation's shares (`weave_support`) and the rest pass's cell-length targets (`weave_rest_pass`) are keyed by them,
and `WeaveParts.tessitura()` maps them onto a three-part weave's vertical order. A FOUR-part weave (the N=4 fold:
two parts weave, two support) reads `TESSITURA_ROLES_4` (soprano, alto, tenor, bass), the roles of the mined 4-part
support grammar (`data/mined/nvoice/weave_support_4v/`, `tools/research/mine_weave_support_4v.py`); `tessitura_roles(count)`
names the table for a part count.
"""
from dataclasses import dataclass

from common.domain import Scoring
from common.domain_formation import Formation
from common.imitative_parts import vertical_order

TESSITURA_ROLES: tuple[str, ...] = ("treble", "inner", "bass")
TESSITURA_ROLES_4: tuple[str, ...] = ("soprano", "alto", "tenor", "bass")
_ROLES_BY_COUNT: dict[int, tuple[str, ...]] = {len(TESSITURA_ROLES): TESSITURA_ROLES,
                                               len(TESSITURA_ROLES_4): TESSITURA_ROLES_4}


def tessitura_roles(count: int) -> tuple[str, ...]:
    """The mined tessitura roles, top to bottom, of a weave of *count* parts."""
    assert count in _ROLES_BY_COUNT, (
        f"the mined weave grammars name tessitura roles for {sorted(_ROLES_BY_COUNT)} parts, not {count}: a weave of another "
        f"part count has no mined role for every part (nvoice_parts.md S7 branch 5)")
    return _ROLES_BY_COUNT[count]


@dataclass(frozen=True)
class WeaveParts:
    """A woven complex's parts: `order` top to bottom, its `first` part and its `foundation` (`weave_parts`)."""
    order: tuple[int, ...]
    first: int
    foundation: int

    def __post_init__(self) -> None:
        assert isinstance(self.order, tuple) and len(self.order) >= 2, (
            f"a weave's parts are a tuple of two or more part indices top to bottom, got {self.order!r}: build "
            f"them from the scoring (weave_parts)")
        assert len(set(self.order)) == len(self.order), (
            f"the weave's vertical order {self.order} repeats a part: each part sits once, top to bottom")
        assert self.first in self.order and self.foundation in self.order, (
            f"the first part {self.first} and the foundation {self.foundation} must be parts of the vertical order "
            f"{self.order}: name them from the formation that seats those parts")
        assert self.first != self.foundation, (
            f"the first part and the foundation are both part {self.first} (order {self.order}): the weave pairs "
            f"its first part with its foundation, which the loader keeps the LAST part (nvoice_parts.md item 62)")

    def _assert_member(self, part: int) -> None:
        assert part in self.order, f"part {part} is not one of the weave's parts {self.order}"

    def _assert_pair(self, a: int, b: int) -> None:
        self._assert_member(a)
        self._assert_member(b)
        assert a != b, f"part {a} named twice: a vertical relation holds between two distinct parts of {self.order}"

    def above(self, upper: int, lower: int) -> bool:
        """True iff part *upper* sounds above part *lower* in the vertical order."""
        self._assert_pair(upper, lower)
        return self.order.index(upper) < self.order.index(lower)

    def between(self, a: int, b: int) -> tuple[int, ...]:
        """The parts strictly between *a* and *b* in the vertical order, top first."""
        self._assert_pair(a, b)
        top, bottom = sorted((self.order.index(a), self.order.index(b)))
        return self.order[top + 1:bottom]

    def others(self, part: int) -> tuple[int, ...]:
        """Every part but *part*, top first."""
        self._assert_member(part)
        return tuple(p for p in self.order if p != part)

    def tessitura(self) -> tuple[int, ...]:
        """The part taking each of its count's tessitura roles (`tessitura_roles`), role by role (top to bottom)."""
        tessitura_roles(len(self.order))
        return self.order


def weave_parts(scoring: Scoring) -> WeaveParts:
    """The parts of the weave *scoring* seats: its assigned parts top to bottom, its formation's first part and
    its foundation."""
    formation: Formation | None = scoring.formation
    assert formation is not None, (
        "the weave reads its parts from the scoring's formation, and this scoring carries none; score the piece "
        "from its formation binding (driver_scoring.scoring_from_formation)")
    order: tuple[int, ...] = vertical_order(formation, sorted(scoring.assignments))
    return WeaveParts(order=order, first=formation.first_in_order(), foundation=formation.foundation())
