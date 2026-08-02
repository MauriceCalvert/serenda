"""Frozen record types for a loaded program table (the Form-program YAML layer).

Parsing lives in the program loader, the load-time closure checks in program
validation. Generic across grammars: a program is ranges + parity set + rung
draw/ladders + the ordered part entries.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FieldRange:
    """One stretchable-length field: [field, lo, hi] in program.yaml order
    (the seed-draw order AND the adjustment walk order)."""

    field: str
    lo: int
    hi: int


@dataclass(frozen=True)
class Entry:
    """One ordered segment entry. Exactly one of `recipe` (a name, optionally
    carrying one $field substitution) or `foreach` ("rungs", expanding to the
    ladder with `rung_recipes` naming the launch/major/minor recipes)."""

    kind: str
    recipe: str | None
    key_symbol: str | None
    foreach: str | None
    rung_recipes: tuple[tuple[str, str], ...]   # (slot, recipe) pairs
    params: tuple[tuple[str, object], ...]      # SegmentParams bindings


@dataclass(frozen=True)
class ProgramTable:
    """The whole parsed program: ranges, parity set, rung draw + ladders, N NAMED PARTS
    and a performance block.

    `parts` replaced a fixed `a_entries`/`b_entries` pair at E2. That pair was the
    ritornello da-capo shape written into the SCHEMA, so no other form could be expressed:
    a binary dance has two parts that are not the A and B of a da capo, a rondeau has a
    refrain and N couplets, and a through-composed prelude has one. The pair survives as
    the accessors below because ritornello's own model, plan builder and replay read them,
    and because generalising a schema must not move a note (S13's E1/E2 split: re-home
    byte-identical, then generalise).

    `performance` names the parts a PERFORMANCE repeats, and it is separate from the parts
    for A004's reason: repeats are performance, not composition. The composed notes state
    each part once; only the rendered .mid sounds a listed part twice. It is empty for
    ritornello, whose da capo is a COMPOSED replay -- `plan_builder` shifts the A segments
    and truncates at the final-cadence boundary -- and therefore is not a repeat at all.
    """

    ranges: tuple[FieldRange, ...]
    odd_delta: frozenset[str]
    rung_field: str
    rung_choices: tuple[int, ...]
    ladders: tuple[tuple[int, tuple[str, ...]], ...]   # (step, symbols)
    parts: tuple[tuple[str, tuple[Entry, ...]], ...]   # (name, entries), in program order
    performance: tuple[str, ...] = ()                  # part names a repeat sounds twice

    def entries(self, name: str) -> tuple[Entry, ...]:
        """One named part's entries; throws naming the parts this program has."""
        found = [e for n, e in self.parts if n == name]
        assert found, (
            f"program has no part {name!r}; it declares {[n for n, _ in self.parts]}"
        )
        return found[0]

    @property
    def a_entries(self) -> tuple[Entry, ...]:
        """The first part. Named `a_entries` because ritornello's model, plan builder and
        replay all speak of an A and a B, and a two-part program is what they mean."""
        return self._two_part(0)

    @property
    def b_entries(self) -> tuple[Entry, ...]:
        """The second part -- see `a_entries`."""
        return self._two_part(1)

    def _two_part(self, index: int) -> tuple[Entry, ...]:
        assert len(self.parts) == 2, (
            f"a_entries/b_entries are the TWO-PART reading of a program and this one "
            f"declares {len(self.parts)} part(s) ({[n for n, _ in self.parts]}). A form "
            f"with a different part count reads `entries(<name>)` instead."
        )
        return self.parts[index][1]
