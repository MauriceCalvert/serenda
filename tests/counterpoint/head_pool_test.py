# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Score-and-keep-a-pool head selection (design S11.6): bounded, shape-distinct,
km-template-bound rhythms, stratified across note counts."""

from theory.rhythm_km_templates import km_template_catalogue
from theory.sg_constants import KOPFMOTIV_MIN_POOL

from counterpoint.duration_window import default_window
from counterpoint.head_pool import head_pool
from counterpoint.head_rhythms import head_rhythms


def check_pool_is_bounded_and_shapes_distinct() -> None:
    pool = head_pool(window=default_window(), start_degree=1)
    assert 1 <= len(pool) <= KOPFMOTIV_MIN_POOL
    shapes = {h.pitch_levels for h in pool}
    assert len(shapes) == len(pool), "every pooled head must carry a distinct shape"
    assert all(h.degrees[0] == 1 for h in pool), "heads must open on the start degree"


def check_rhythms_come_from_the_catalogue_and_window() -> None:
    window = default_window()
    legal = frozenset(window.legal_durations)
    catalogue = {
        tuple(pat) for patterns in km_template_catalogue().values() for pat in patterns
    }
    pool = head_pool(window=window, start_degree=1)
    for head in pool:
        assert head.durations in catalogue, (
            f"head rhythm {head.durations} is not a km template -- the 4^n free "
            f"product must stay dead"
        )
        assert all(d in legal for d in head.durations)


def check_pool_is_stratified_across_note_counts() -> None:
    # The band-normalised score alone would fill the pool with the longest heads
    # (their richness ceiling is highest); the round-robin stratification keeps
    # every catalogue-served note count represented.
    window = default_window()
    counts_available = set(head_rhythms(window))
    pool = head_pool(window=window, start_degree=1)
    counts_in_pool = {len(h.degrees) for h in pool}
    assert counts_in_pool == counts_available, (
        f"pool covers note counts {sorted(counts_in_pool)}; the catalogue serves "
        f"{sorted(counts_available)} -- one length monopolised the pool"
    )


def check_pool_offers_both_directions() -> None:
    # The score is direction-symmetric but the invertibility corridor is not
    # (S11.11): the pool must OFFER rising and falling heads per note count, or the
    # certified survivors skew all-descending.
    pool = head_pool(window=default_window(), start_degree=1)
    by_count: dict[int, set[int]] = {}
    for h in pool:
        net = h.pitch_levels[-1] - h.pitch_levels[0]
        by_count.setdefault(len(h.degrees), set()).add((net > 0) - (net < 0))
    for n, signs in by_count.items():
        assert {1, -1} <= signs, (
            f"{n}-note heads offer net directions {signs}; both risers and fallers "
            f"must be in the pool"
        )


def check_pool_rhythms_spread_across_the_catalogue() -> None:
    # Rhythm is not yet a scored axis; the pool must still not collapse onto one
    # rhythm per length (the cycle spreads it across the mined catalogue).
    window = default_window()
    pool = head_pool(window=window, start_degree=1)
    by_count: dict[int, set] = {}
    for h in pool:
        by_count.setdefault(len(h.degrees), set()).add(h.durations)
    rhythms = head_rhythms(window)
    for n, used in by_count.items():
        expected = min(len(rhythms[n]), sum(1 for h in pool if len(h.degrees) == n))
        assert len(used) == expected, (
            f"{n}-note heads use {len(used)} rhythm(s); the cycle should spread "
            f"them over {expected}"
        )
