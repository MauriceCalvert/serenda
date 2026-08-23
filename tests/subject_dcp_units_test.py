"""The DCP sweep builds units for BOTH opening degrees (subject_dcp_run._build_units).

The opening degree is a swept search-domain dimension: every (mode, skeleton) is mined
for both the tonic (1) and the dominant (5) opening. Each unit_arg is
(mode, opening_degree, skeleton); the per-unit brief opens the subject on that degree.
The falsifier: a sweep that emitted only degree-1 units (the old tonic-only behaviour).
"""
from subject_generator.subject_dcp_run import _OPENING_DEGREES, _build_units


def check_seed_sweep_covers_both_opening_degrees() -> None:
    """A plain (non-skeleton) seed sweep emits a unit per (mode, opening_degree, seed)."""
    seeds, unit_args, enumerated = _build_units(
        skeletons=False, mode="major", length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar", seeds_arg=3, seed_base=0, max_units=0,
    )
    assert enumerated is None
    opening_degrees = {od for _, od, _ in unit_args}
    assert opening_degrees == set(_OPENING_DEGREES) == {1, 5}
    # 1 mode x 2 opening degrees x 3 seeds.
    assert len(unit_args) == 6
    assert all(skel is None for _, _, skel in unit_args)


def check_skeleton_sweep_pairs_each_skeleton_with_both_openings() -> None:
    """The --skeletons sweep pairs the (opening-degree-independent) skeleton set with
    each opening degree, so every skeleton is mined for a tonic and a dominant opening."""
    seeds, unit_args, enumerated = _build_units(
        skeletons=True, mode="major", length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar", seeds_arg=0, seed_base=0, max_units=0,
    )
    assert enumerated == len(unit_args)
    by_opening: dict[int, set] = {1: set(), 5: set()}
    for _, od, skel in unit_args:
        by_opening[od].add(skel)
    # The same skeleton set appears under BOTH opening degrees.
    assert by_opening[1] == by_opening[5]
    assert by_opening[1]  # non-empty
    # Skeleton-sweep seeds are unique indices (one rng per unit).
    assert len(set(seeds)) == len(seeds)


def check_both_mode_sweep_covers_the_full_cross_product() -> None:
    """A "both" sweep crosses {major, minor} x {1, 5} x seeds."""
    _, unit_args, _ = _build_units(
        skeletons=False, mode="both", length_bars=2, metre=(4, 4),
        harmonic_rhythm="half_bar", seeds_arg=2, seed_base=0, max_units=0,
    )
    combos = {(m, od) for m, od, _ in unit_args}
    assert combos == {
        ("major", 1), ("major", 5), ("minor", 1), ("minor", 5),
    }
    # 2 modes x 2 openings x 2 seeds.
    assert len(unit_args) == 8
