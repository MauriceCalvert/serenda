# lawcheck: M008 analysis tool -- the S0 texture grammar's statistics (quantiles, exact tests, the sec 4.3 backoff rule): a flat set of single-purpose functions, one per statistic, read by the texture miners
"""texture_grammar_stats -- the statistics every S0 texture-grammar table is written with.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 4.3 (TextureGrammar: the backoff rule) and
sec 10 S0. Pure functions, no corpus: quantiles by linear interpolation (the wf3 probes' `q`), shares
rounded to three places, exact one-sided binomial and Fisher tests (no scipy in the venv, and an
approximation would move a p-value that decides a pre-stated test), the X2/df overdispersion of per-piece
counts, and the BACKOFF RULE.

THE BACKOFF RULE (sec 4.3, stated once here, applied to every categorical table). A table's cells are
keyed by a tuple of conditioning values, most important first; a cell's PARENT drops the last value. A
conditioning value is KEPT only where, for at least one category, the child's observed share differs from
its parent's observed share by more than 2 binomial standard errors at the CHILD's sample size, the SE
computed from the parent's share (the spread a child of that size drawn from the parent would show).
Otherwise the parent is used, recursively up to the unconditioned root. Every cell records its n, the
parent chain with each level's n and verdict, and how many levels were dropped. This decides WHICH
measured distribution is supported; it is not a musical decision from a fixed number (D018). A chain may be
ROOTED in another table's level (`SharedRoot`): the table's own unconditioned level is then that level, which
must hold every row of the table, category by category (sec 4.6: the legal-only hold exchange is rooted at the
tie_legal level of the plan-option articulation table, so the two share one root).

THE PLAN VOCABULARY (prelude_voices.md sec 8 item 4, sec 10 S2). A plan draw can only produce the outcomes its
options hold, so a table a plan draws from is re-read over those outcomes: every other outcome is EXCLUDED and
COUNTED -- never folded into a kept one -- and the kept counts are backed off by the same rule, so each
distribution is renormalised over the vocabulary. The partition is stated ONCE (`keeps`): a label in neither set
is refused (an unknown label never falls silently to either side). A staged record is validated against the
vocabulary its READER expects, not the one it declares (`assert_vocabulary_record`): it must declare exactly that
vocabulary and exclusion, and keep no outcome outside it.

WHICH ROWS a plan-vocabulary table reads. A condition on ANOTHER voice (the principal's role in the secondary-role
table) is context and is left as measured: a cell keyed by a value no plan produces is kept, feeds its parents, and
is never looked up. A condition on the COUNTED VOICE ITSELF (its own role, in the articulation plan options) is its
population: a row whose counted voice holds a role no plan seats (R') is excluded and counted by the reading that
reads it (`texture_grammar_artic`), since its outcomes would otherwise fold into every parent a kept cell backs off
to.
"""
from __future__ import annotations

import collections
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

QUANTILES_DEFAULT: tuple[float, ...] = (0.1, 0.5, 0.9)
SHARE_PLACES = 3               # every share, and every ratio of two shares, is written to three places
QUANTILE_PLACES = 2            # a quantile, and every summary figure printed BESIDE one (a mean, a
#                                min/max pair, a ratio of means, the X2/df), at the same precision
P_PLACES = 4                   # every reported p-value; ALPHA is read at .05, so four places decide it
ONSET_PLACES = 6               # an onset, or an offset from a bar or half-bar start, on S0's whole-note
#                                grid: `nvoice_corpus`'s own grid (EPS = 1e-6; its decimal count is private)
BACKOFF_SE_MULTIPLE = 2        # sec 4.3: a child is kept only beyond 2 binomial SE of its parent
FLOAT_SLACK = 1e-12            # a difference equal to the bound (e.g. 0 == 0 at SE 0) is not a difference
ALPHA = 0.05                   # the pre-stated level of every test in S0's texture grammar
KEY_SEPARATOR = "|"
NEGATIVE_HOLDS = "negative holds"
NEGATIVE_REFUTED = "negative refuted"
NEGATIVE_UNDECIDED = "not decidable at this n"


def quantiles(values: Sequence[float], ps: Sequence[float] = QUANTILES_DEFAULT,
              places: int | None = QUANTILE_PLACES) -> list[float] | None:
    """Linear-interpolation quantiles (the wf3 probes' `q`); None for no values. `places` is the calling table's
    own rounding: note lengths in whole notes need finer places than semitone gaps do, and `None` is UNROUNDED,
    which is the register mine's own convention (`mine_register_common.quantiles` delegates here, #0524)."""
    assert all(0.0 <= p <= 1.0 for p in ps), f"quantiles: probabilities must lie in [0, 1], got {list(ps)}"
    assert places is None or places >= 0, f"quantiles: places must be a non-negative number of decimals or None, got {places}"
    xs = sorted(values)
    if not xs:
        return None
    out = []
    for p in ps:
        at = p * (len(xs) - 1)
        lo, hi = int(math.floor(at)), int(math.ceil(at))
        got = xs[lo] + (xs[hi] - xs[lo]) * (at - lo)
        out.append(float(got) if places is None else round(got, places))
    return out


def share(part: float, whole: float) -> float | None:
    """part / whole to three places; None for an empty whole (never a silent 0)."""
    assert part >= 0 and whole >= 0, f"share: counts must be non-negative, got {part}/{whole}"
    assert part <= whole, f"share: part {part} exceeds whole {whole}"
    return round(part / whole, SHARE_PLACES) if whole else None


def _binomial_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def binomial_upper(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    assert 0 <= k <= n and 0.0 <= p <= 1.0, f"binomial_upper: need 0 <= k <= n and p in [0, 1], got k={k} n={n} p={p}"
    return min(1.0, sum(_binomial_pmf(x, n, p) for x in range(k, n + 1)))


def binomial_lower(k: int, n: int, p: float) -> float:
    """P(X <= k) for X ~ Binomial(n, p)."""
    assert 0 <= k <= n and 0.0 <= p <= 1.0, f"binomial_lower: need 0 <= k <= n and p in [0, 1], got k={k} n={n} p={p}"
    return min(1.0, sum(_binomial_pmf(x, n, p) for x in range(0, k + 1)))


def fisher_greater(hits_a: int, n_a: int, hits_b: int, n_b: int) -> float:
    """One-sided Fisher exact p that group A's hit share is GREATER than group B's (hypergeometric upper tail)."""
    assert 0 <= hits_a <= n_a and 0 <= hits_b <= n_b, (
        f"fisher_greater: hits must lie within their groups, got {hits_a}/{n_a} vs {hits_b}/{n_b}")
    total, hits = n_a + n_b, hits_a + hits_b
    if total == 0:
        return 1.0
    denominator = math.comb(total, n_a)
    top = min(n_a, hits)
    return min(1.0, sum(math.comb(hits, x) * math.comb(total - hits, n_a - x) for x in range(hits_a, top + 1)) / denominator)


def overdispersion(rows: Sequence[tuple[int, int]]) -> float | None:
    """X2/df of per-piece (hits, trials) against the pooled rate; None when undefined (one piece, or a rate of 0 or 1)."""
    kept = [(h, n) for h, n in rows if n > 0]
    assert all(0 <= h <= n for h, n in kept), f"overdispersion: a row has hits outside its trials: {kept}"
    if len(kept) < 2:
        return None
    rate = sum(h for h, _ in kept) / sum(n for _, n in kept)
    if rate in (0.0, 1.0):
        return None
    x2 = sum((h - n * rate) ** 2 / (n * rate * (1 - rate)) for h, n in kept)
    return round(x2 / (len(kept) - 1), QUANTILE_PLACES)


# --- the backoff rule -----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class BackoffCell:
    key: tuple[str, ...]
    n: int
    observed: dict[str, float]
    used: tuple[str, ...]
    used_n: int
    distribution: dict[str, float]
    chain: tuple[tuple[tuple[str, ...], int, bool], ...]   # (level, n, kept against its parent), finest first
    levels_dropped: int


def _validate_counts(counts: Mapping[tuple[str, ...], Mapping[str, int]]) -> int:
    assert counts, "backoff: no cells"
    widths = {len(k) for k in counts}
    assert len(widths) == 1, f"backoff: every key must condition on the same variables, got key widths {sorted(widths)}"
    width = widths.pop()
    assert width >= 1, "backoff: a key needs at least one conditioning value"
    for key, cell in counts.items():
        assert isinstance(key, tuple) and all(isinstance(v, str) for v in key), f"backoff: key {key!r} is not a tuple of str"
        assert cell and all(isinstance(c, str) for c in cell), f"backoff: cell {key} has no categories or a non-str category"
        assert all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in cell.values()), (
            f"backoff: cell {key} counts must be non-negative ints, got {dict(cell)}")
        assert sum(cell.values()) > 0, f"backoff: cell {key} is empty; an empty cell is not measured, leave it out"
    return width


def _aggregate(counts: Mapping[tuple[str, ...], Mapping[str, int]], level: tuple[str, ...]) -> collections.Counter:
    total: collections.Counter = collections.Counter()
    for key, cell in counts.items():
        if key[:len(level)] == level:
            total.update(cell)
    return total


def _distribution(cell: Mapping[str, int]) -> dict[str, float]:
    n = sum(cell.values())
    return {c: round(v / n, SHARE_PLACES) for c, v in sorted(cell.items(), key=lambda kv: (-kv[1], kv[0])) if v}


def differs(child: Mapping[str, int], parent: Mapping[str, int]) -> bool:
    """The sec 4.3 test: some category's child share lies beyond 2 SE (child n, parent share) of the parent's."""
    n, total = sum(child.values()), sum(parent.values())
    assert 0 < n <= total, f"differs: a child ({n}) must be non-empty and inside its parent ({total})"
    for category in set(parent) | set(child):
        p = parent.get(category, 0) / total
        se = math.sqrt(p * (1 - p) / n)
        if abs(child.get(category, 0) / n - p) > BACKOFF_SE_MULTIPLE * se + FLOAT_SLACK:
            return True
    return False


@dataclass(frozen=True)
class SharedRoot:
    """Another table's level, standing in for a table's own unconditioned root (module docstring)."""
    name: str
    counts: Mapping[str, int]


def _root(counts: Mapping[tuple[str, ...], Mapping[str, int]], shared: SharedRoot | None) -> collections.Counter:
    """The table's own root, or the shared one -- which must contain every row of the table, category by category,
    or the chain would back off into a population the table was never drawn from."""
    own = _aggregate(counts, ())
    if shared is None:
        return own
    root = collections.Counter(shared.counts)
    assert shared.name and all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in root.values()), (
        f"backoff: shared root {shared.name!r} must be named and hold non-negative int counts, got {dict(root)}")
    short = {c: (n, root[c]) for c, n in own.items() if n > root[c]}
    assert not short, (f"backoff: shared root {shared.name!r} does not contain this table: category (table, root) "
                       f"{short}. The root must be a level the table's rows are drawn from")
    return root


def backoff(counts: Mapping[tuple[str, ...], Mapping[str, int]],
            root: SharedRoot | None = None) -> dict[tuple[str, ...], BackoffCell]:
    """Resolve every finest cell to the level the backoff rule supports (see the module docstring)."""
    width = _validate_counts(counts)
    top = _root(counts, root)
    out: dict[tuple[str, ...], BackoffCell] = {}
    for key in sorted(counts):
        levels = [key[:i] for i in range(width, -1, -1)]
        cells = [_aggregate(counts, level) for level in levels[:-1]] + [top]
        verdicts = [differs(cells[i], cells[i + 1]) for i in range(width)] + [True]
        used = next(i for i, kept in enumerate(verdicts) if kept)
        out[key] = BackoffCell(
            key=key, n=sum(cells[0].values()), observed=_distribution(cells[0]), used=levels[used],
            used_n=sum(cells[used].values()), distribution=_distribution(cells[used]),
            chain=tuple((levels[i], sum(cells[i].values()), verdicts[i]) for i in range(width + 1)),
            levels_dropped=used)
    return out


def key_text(key: Sequence[str]) -> str:
    return KEY_SEPARATOR.join(key) if key else "(all)"


def backoff_record(cells: Mapping[tuple[str, ...], BackoffCell], variables: Sequence[str]) -> dict[str, object]:
    """The staged form of a backed-off table: the rule, the conditioning variables, and every cell."""
    widths = {len(k) for k in cells}
    assert widths == {len(variables)}, f"backoff_record: variables {list(variables)} do not name keys of width {widths}"
    return {
        "rule": (f"keep a conditioning value only where some category's child share differs from the parent's by more than "
                 f"{BACKOFF_SE_MULTIPLE} binomial SE (child n, parent share); else use the parent, recursively"),
        "variables": list(variables),
        "cells_backed_off": sum(1 for c in cells.values() if c.levels_dropped),
        "cells": {key_text(k): {"n": c.n, "observed": c.observed, "used": key_text(c.used), "used_n": c.used_n,
                                "distribution": c.distribution, "levels_dropped": c.levels_dropped,
                                "chain": [{"level": key_text(level), "n": n, "kept": kept} for level, n, kept in c.chain]}
                  for k, c in sorted(cells.items())},
    }


def backoff_table(counts: Mapping[tuple[str, ...], Mapping[str, int]], variables: Sequence[str],
                  root: SharedRoot | None = None) -> dict[str, object]:
    """`backoff` then `backoff_record`; a table no bar reached is staged as an empty table, never a refusal."""
    if not counts:
        return {"variables": list(variables), "cells_backed_off": 0, "cells": {}}
    return backoff_record(backoff(counts, root=root), variables)


# --- the plan vocabulary --------------------------------------------------------------------------------------

Cells = dict[tuple[str, ...], dict[str, int]]


def _assert_vocabulary(vocabulary: Sequence[str], excluded: Sequence[str]) -> None:
    kept_set, excluded_set = set(vocabulary), set(excluded)
    assert kept_set and not kept_set & excluded_set, (
        f"plan vocabulary: {sorted(kept_set)} must be non-empty and share no outcome with the excluded "
        f"{sorted(excluded_set)}; an outcome is either a plan option or excluded, never both")


def keeps(label: str, *, vocabulary: Sequence[str], excluded: Sequence[str], where: str) -> bool:
    """THE PLAN VOCABULARY's one partition (module docstring): True when `label` is in the vocabulary, False when it
    is excluded (the caller counts it). A label in neither set is refused by name; `where` names the reading."""
    _assert_vocabulary(vocabulary, excluded)
    assert label in vocabulary or label in excluded, (
        f"plan vocabulary ({where}): {label!r} is in neither the vocabulary {list(vocabulary)} nor the excluded "
        f"{list(excluded)}; name it in one of them")
    return label in vocabulary


def vocabulary_split(counts: Mapping[tuple[str, ...], Mapping[str, int]], *, vocabulary: Sequence[str],
                     excluded: Sequence[str]) -> tuple[Cells, Cells]:
    """Each cell's counts split into its PLAN VOCABULARY outcomes and its EXCLUDED ones, by `keeps`."""
    kept: Cells = {}
    dropped: Cells = {}
    for key, cell in counts.items():
        side = {c: keeps(c, vocabulary=vocabulary, excluded=excluded, where=f"cell {key_text(key)}") for c in cell}
        kept[key] = {c: n for c, n in cell.items() if side[c] and n}
        dropped[key] = {c: n for c, n in cell.items() if not side[c] and n}
    return kept, dropped


def shared_root(counts: Mapping[tuple[str, ...], Mapping[str, int]], *, name: str, vocabulary: Sequence[str],
                excluded: Sequence[str]) -> SharedRoot:
    """A table's unconditioned level over the plan vocabulary, for another table to be ROOTED in: the very kept
    counts `vocabulary_table` backs off (`vocabulary_split`), summed -- never re-filtered by hand."""
    kept, _dropped = vocabulary_split(counts, vocabulary=vocabulary, excluded=excluded)
    total: collections.Counter = collections.Counter()
    for cell in kept.values():
        total.update(cell)
    return SharedRoot(name=name, counts=dict(total))


def vocabulary_table(counts: Mapping[tuple[str, ...], Mapping[str, int]], variables: Sequence[str], *,
                     vocabulary: Sequence[str], excluded: Sequence[str],
                     root: SharedRoot | None = None) -> dict[str, object]:
    """A table re-read over the plan vocabulary: the excluded outcomes counted (in total and per cell), a cell left
    with no vocabulary outcome named and dropped, and the kept counts backed off by the one rule."""
    assert root is None or set(root.counts) <= set(vocabulary), (
        f"plan vocabulary: shared root {root.name!r} holds {sorted(set(root.counts) - set(vocabulary))}, outside "
        f"the vocabulary {list(vocabulary)}; a root is read in the same outcomes as the table it roots")
    kept, dropped = vocabulary_split(counts, vocabulary=vocabulary, excluded=excluded)
    live = {key: cell for key, cell in kept.items() if cell}
    total: collections.Counter = collections.Counter()
    for cell in dropped.values():
        total.update(cell)
    record: dict[str, object] = {
        "vocabulary": list(vocabulary), "excluded": list(excluded),
        "rows": {"kept": sum(sum(c.values()) for c in live.values()), "excluded": sum(total.values())},
        "excluded_counts": {"total": {c: total[c] for c in excluded if total[c]},
                            "by_cell": {key_text(k): dict(sorted(v.items())) for k, v in sorted(dropped.items()) if v}},
        "cells_with_no_vocabulary_outcome": sorted(key_text(k) for k in kept if k not in live),
        **({} if root is None else {"root": {"shared_with": root.name, "n": sum(root.counts.values())}}),
        **backoff_table(live, variables, root=root)}
    assert_vocabulary_record(record, vocabulary=vocabulary, excluded=excluded)
    return record


def assert_vocabulary_record(record: Mapping[str, object], *, vocabulary: Sequence[str],
                             excluded: Sequence[str]) -> None:
    """A staged plan-vocabulary table, read by a reader that expects `vocabulary` and `excluded`: the record must
    declare exactly those (a record listing R' among its kept roles is refused against the roles module's sets, not
    trusted for declaring it), and no cell's observed or backed-off distribution may keep an outcome outside it."""
    _assert_vocabulary(vocabulary, excluded)
    declared = (set(record["vocabulary"]), set(record["excluded"]))
    assert declared == (set(vocabulary), set(excluded)), (
        f"plan vocabulary record: declares vocabulary {sorted(declared[0])} and excluded {sorted(declared[1])}, but "
        f"its reader expects {sorted(vocabulary)} and {sorted(excluded)}; a record is read in its reader's vocabulary")
    for key, cell in record["cells"].items():
        for part in ("observed", "distribution"):
            outside = set(cell[part]) - set(vocabulary)
            assert not outside, (f"plan vocabulary record: cell {key} {part} keeps {sorted(outside)}, outside the "
                                 f"vocabulary {sorted(vocabulary)}; an excluded outcome is counted, never kept")


# --- negative results -----------------------------------------------------------------------------------------

def negative_result(claim: str, *, method: str, evidence: Mapping[str, object], holds: bool | None,
                    source: str) -> dict[str, object]:
    """One negative result, written as a RECORD and not as a bare numeric field (way_of_working: write the
    negative into the data). `claim` states the negative the design carries, `holds` is whether this
    measurement leaves it standing (None where the population decides nothing at this n), and `evidence` is
    the counts and p-values it was read from. A refuted or undecided negative is staged with the same record
    and its own verdict: it is never dropped."""
    assert claim and method and source, "negative_result: a negative needs its claim, its method and its source"
    assert evidence, f"negative_result: {claim!r} carries no evidence; an unmeasured negative is not a result"
    verdict = NEGATIVE_UNDECIDED if holds is None else NEGATIVE_HOLDS if holds else NEGATIVE_REFUTED
    return {"negative_claim": claim, "method": method, "evidence": dict(evidence),
            "verdict": verdict, "source": source}
