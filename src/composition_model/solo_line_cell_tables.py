"""The cell grammar's REALISATION tables, read and checked (S4d, `docs/Tier3_Design/cello_prelude.md` 12).

What turns a shape into pitches, all of it promoted from `line_realise.yaml`: the diatonic step a cell's
first note takes above its chord root, how often each PROFILE TOKEN's interval landed on a chord tone,
and the diatonic sizes each token takes. Split from `solo_line_cell_grammar` at M008.

Two of these readings are load-bearing and both are explained where they are applied
(`solo_line_cell_weights`): the opening table already carries slot 0's chord-tone rate, so the two are
never multiplied; and a size that cannot state its own token is dropped here, because the mine counts
Bach's SEMITONE intervals in diatonic steps and the two readings disagree on his chromatic inflections.
"""
from __future__ import annotations

from dataclasses import dataclass

from composition_model import solo_line_plan_parts as part

_DIATONIC_STEPS = 7
_SLOT, _TOKEN = "slot_", "token_"
_STEP_TOKEN = 1                   # the profile alphabet: 1 a step, 2 a leap, 0 a repeat
_LEAP_STEPS = 2                   # the fewest diatonic steps that must sound as a leap


@dataclass(frozen=True)
class CellTables:
    """What the per-cell transfer pass reads, as tuples so it can key a cache (`solo_line_cell_weights`).

    `opening[s]`: the share of cells whose first note sits `s` diatonic steps above the chord root --
    what a cell's FIRST note is weighed by. `arrivals`: per profile token, how often the family's
    interval of that token LANDED on a chord tone -- what every other note is weighed by, because that
    is the measurement describing what a token does (a leap down lands on one 0.83 of the time, a step
    down 0.32). `sizes`: per profile token, each signed size in DIATONIC steps with its share.

    `slots` and `pooled` are the family's `(cells, chord tones)` per slot and over every note, and they
    are the GATE's reference rather than a weight: a slot's share is a MARGINAL over the tokens that
    reach it, so weighing by it states a consequence as if it were a cause, and measured that way the
    leaps landed on chord tones 0.56 of the time against Bach's 0.72 and 0.83."""
    opening:    tuple[float, ...]
    arrivals:   tuple[tuple[int, tuple[int, int]], ...]
    slots:      tuple[tuple[int, int], ...]
    pooled:     float
    sizes:      tuple[tuple[int, tuple[tuple[int, float], ...]], ...]

    def size_table(self, token: int) -> tuple[tuple[int, float], ...]:
        found = [sizes for name, sizes in self.sizes if name == token]
        assert found, f"the family never made a profile token {token}; a shape offering one is undrawable"
        return found[0]

    def arrival(self, token: int) -> float:
        """How often the family's interval of that token landed on a chord tone."""
        landed, intervals = self.arrival_counts(token)
        return landed / intervals

    def arrival_counts(self, token: int) -> tuple[int, int]:
        """`(intervals landing on a chord tone, intervals)` -- the counts, so a gate can band them."""
        found = [counts for name, counts in self.arrivals if name == token]
        assert found, f"the family never made a profile token {token}; a shape offering one is undrawable"
        return found[0]

    def share(self, slot: int) -> float:
        """How often the family made slot `slot` a chord tone, with the pooled rate as a prior -- the
        gate's reference (see the class docstring), never a weight on the draw."""
        n, tones = self.slots[min(slot, len(self.slots) - 1)]
        return (tones + self.pooled) / (n + 1)


def parse_tables(*, realise: dict, where: str) -> CellTables:
    """The realisation tables: where a cell opens, what each slot carries, how far a token moves."""
    opening = _shares(part.need(part.need(part.need(
        realise, "opening", dict, where), "family", dict, where), "step_above_the_root", dict, where),
        where=where, keys=tuple(str(s) for s in range(_DIATONIC_STEPS)))
    block = part.need(part.need(realise, "chord_tone_by_slot", dict, where), "family", dict, where)
    names = sorted((k for k in block if k.startswith(_SLOT)), key=lambda k: int(k.removeprefix(_SLOT)))
    assert names, f"{where}: chord_tone_by_slot names no slot"
    whole = part.need(part.need(block, "whole_cells", dict, where), "value", dict, where)
    sizes = part.need(realise, "interval_sizes", dict, where)
    return CellTables(
        opening=opening,
        arrivals=tuple((int(name.removeprefix(_TOKEN)), _arrival(sizes, name, where))
                       for name in sorted(sizes) if name.startswith(_TOKEN)),
        slots=tuple(_slot(part.need(part.need(block, name, dict, where), "value", dict, where),
                          where=f"{where} {name}") for name in names),
        pooled=_ratio(whole, "chord_tones", "notes", where=f"{where} whole_cells"),
        sizes=tuple((int(name.removeprefix(_TOKEN)), _sizes(sizes, name, where))
                    for name in sorted(sizes) if name.startswith(_TOKEN)))


def _slot(block: dict, *, where: str) -> tuple[int, int]:
    """One slot's `(cells, chord tones)`, read from its counts rather than its rounded share."""
    n, tones = part.need(block, "n", int, where), part.need(block, "chord_tones", int, where)
    assert 0 < n and 0 <= tones <= n, f"{where}: a slot counts {tones} chord tones of {n}"
    return n, tones


def _ratio(block: dict, top: str, bottom: str, *, where: str) -> float:
    over, under = part.need(block, top, int, where), part.need(block, bottom, int, where)
    assert 0 < under and 0 <= over <= under, f"{where}: {over} of {under}"
    return over / under


def _sizes(block: dict, name: str, where: str) -> tuple[tuple[int, float], ...]:
    """One profile token's diatonic sizes, held to the ones that can REALISE it, and renormalised.

    The mined histogram counts what Bach's semitone intervals came to in diatonic steps, and the two
    readings do not always agree: 8 of the 405 step-down tokens move ZERO diatonic steps, because a
    chromatic inflection is a semitone that keeps its scale step, and 4 of the leap-up tokens move ONE,
    an augmented second. A line that writes natural pitches can state neither -- it would sound a
    repeated note where the shape says step, and a step where the shape says leap -- and the design
    already drops Bach's chromatic inflections (section 12). So a step token keeps the size one, a leap
    token the sizes of two or more, and a repeat the size zero, each in its own direction; what is left
    is renormalised, and a realisation then walks its shape by construction."""
    token = int(name.removeprefix(_TOKEN))
    counts = part.need(part.need(part.need(block, name, dict, where), "steps", dict, where),
                       "value", dict, where)
    assert counts and all(type(n) is int and n > 0 for n in counts.values()), (
        f"{where}: interval_sizes.{name}.steps {counts} must count diatonic sizes, each seen")
    found = {int(size): n for size, n in counts.items() if realises(token=token, size=int(size))}
    assert found, f"{where}: no diatonic size of interval_sizes.{name} can realise the token {token}"
    total = sum(found.values())
    return tuple((size, n / total) for size, n in sorted(found.items()))


def _arrival(block: dict, name: str, where: str) -> tuple[int, int]:
    """One profile token's `(arrivals on a chord tone, intervals)`, read from its own counts."""
    found = part.need(block, name, dict, where)
    landed = part.need(part.need(found, "arrives_on_a_chord_tone", dict, where), "value", int, where)
    intervals = part.need(part.need(found, "n", dict, where), "value", int, where)
    assert 0 < intervals and 0 <= landed <= intervals, f"{where} {name}: {landed} of {intervals}"
    return landed, intervals


def realises(*, token: int, size: int) -> bool:
    """Whether a diatonic size states what the profile token says: ONE step for a step token, TWO or
    more for a leap (two diatonic steps is a third, three semitones at least, so never a step), and
    none at all for a repeat -- each in the token's own direction."""
    if token == 0:
        return size == 0
    if (size > 0) != (token > 0):
        return False
    return abs(size) == 1 if abs(token) == _STEP_TOKEN else abs(size) >= _LEAP_STEPS


def _shares(block: dict, *, where: str, keys: tuple[str, ...]) -> tuple[float, ...]:
    counts = part.need(block, "value", dict, where)
    assert set(counts) == set(keys) and all(type(n) is int and n >= 0 for n in counts.values()), (
        f"{where}: opening.step_above_the_root {counts} must count each of {keys}")
    total = sum(counts.values())
    assert total > 0, f"{where}: the opening table counts nothing"
    return tuple(counts[k] / total for k in keys)


