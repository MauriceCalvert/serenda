"""Duration-multiset orderings by zone character (kopfmotiv / kadenz /
fortspinnung). Split out of the former rhythm_enum.py toward the M008 <=80-SLOC
aim; _order_kopfmotiv's palindrome branch is factored into _palindrome_ordering
so every function stays <=30 statements (behaviour identical)."""

from fractions import Fraction


def _order_kadenz(
    multiset: list[Fraction],
) -> list[Fraction]:
    """Kadenz ordering: durations increase toward the end (broadening)."""
    return sorted(multiset)


def _palindrome_ordering(ascending: list[Fraction]) -> list[Fraction]:
    """Long-short-long ordering of *ascending* durations: even-indexed values go
    to the right, odd-indexed to the left reversed, so the outer notes are the
    longest (a distinctive rhythmic cell)."""
    left: list[Fraction] = []
    right: list[Fraction] = []
    for i, d in enumerate(ascending):
        if i % 2 == 0:
            right.append(d)
        else:
            left.append(d)
    return list(reversed(left)) + right


def _order_kopfmotiv(
    multiset: list[Fraction],
) -> list[list[Fraction]]:
    """Kopfmotiv orderings from a duration multiset.

    Strategies:
    - long_opening: longest note first, rest ascending (original)
    - short_opening: shortest note first, rest descending (upbeat feel)
    - palindrome: long-short-long (distinctive rhythmic cell)
    - uniform: all equal (only if multiset is uniform)
    """
    patterns: list[list[Fraction]] = []
    seen: set[tuple[Fraction, ...]] = set()

    def _add(p: list[Fraction]) -> None:
        key: tuple[Fraction, ...] = tuple(p)
        if key not in seen:
            seen.add(key)
            patterns.append(p)

    # Long-opening: longest note first, rest sorted ascending.
    longest: Fraction = max(multiset)
    remaining: list[Fraction] = list(multiset)
    remaining.remove(longest)
    _add([longest] + sorted(remaining))

    # Short-opening: shortest note first, rest sorted descending.
    shortest: Fraction = min(multiset)
    remaining2: list[Fraction] = list(multiset)
    remaining2.remove(shortest)
    _add([shortest] + sorted(remaining2, reverse=True))

    # Palindrome (long-short-long): outer values at the edges.
    if len(multiset) >= 3:
        _add(_palindrome_ordering(sorted(multiset)))

    # Uniform: all equal -- only if the multiset is actually uniform.
    if len(set(multiset)) == 1:
        _add(list(multiset))

    return patterns


def _next_distinct_permutation(seq: list[Fraction]) -> bool:
    """Advance *seq* in-place to the next distinct permutation (lexicographic).

    Returns True if a next permutation exists, False if *seq* is the last
    (fully descending).  Operates in O(n) time with no extra allocation.
    """
    n: int = len(seq)
    # Find largest i such that seq[i] < seq[i+1].
    i: int = n - 2
    while i >= 0 and seq[i] >= seq[i + 1]:
        i -= 1
    if i < 0:
        return False
    # Find largest j such that seq[i] < seq[j].
    j: int = n - 1
    while seq[j] <= seq[i]:
        j -= 1
    seq[i], seq[j] = seq[j], seq[i]
    # Reverse the suffix starting at seq[i+1].
    seq[i + 1:] = seq[i + 1:][::-1]
    return True


def _order_fortspinnung(
    multiset: list[Fraction],
    zone_onset: Fraction,
    metre: tuple[int, int],
    max_orderings: int | None = None,
) -> list[list[Fraction]]:
    """Fortspinnung orderings: distinct permutations, optionally capped.

    When max_orderings is set, groups permutations by the position of
    their longest note and picks one representative per position.
    This ensures the output contains orderings with the longest note
    at the start, middle, and end -- not always in one place.

    Uses a next-permutation algorithm to iterate distinct permutations
    in O(n) per step, avoiding the factorial blowup of itertools.permutations.
    """
    longest: Fraction = max(multiset)
    # Start from the lexicographically smallest permutation.
    perm: list[Fraction] = sorted(multiset)

    if max_orderings is None:
        # Uncapped: collect all distinct permutations.
        all_perms: list[list[Fraction]] = [list(perm)]
        while _next_distinct_permutation(perm):
            all_perms.append(list(perm))
        return all_perms

    # Capped: directly construct one ordering per target position.
    # Place the longest note at evenly-spaced positions across the zone,
    # fill the rest sorted ascending.  O(max_orderings * n log n).
    n: int = len(multiset)
    rest: list[Fraction] = sorted(multiset)
    rest.remove(longest)
    # Choose target positions spread across [0, n-1].
    if max_orderings >= n:
        targets: list[int] = list(range(n))
    elif max_orderings == 1:
        targets = [0]
    else:
        targets = sorted(set(
            round(i * (n - 1) / (max_orderings - 1))
            for i in range(max_orderings)
        ))
    result: list[list[Fraction]] = []
    for pos in targets:
        ordering: list[Fraction] = list(rest)
        ordering.insert(pos, longest)
        result.append(ordering)
    return result
