"""Score-equivalence fixture for the Kopfmotiv viewpoint registry.

Falsifiable (CLAUDE.md validator rule): the registry must reproduce the exact
per-component normalised scores, the weighted total, and the tie-break key the
old hard-coded scorer produced.  The snapshot below is the *old formula*
spelled out literally and independently of the registry; the registry is then
asserted to match it bit-for-bit.

The rejection half (the fixture this validator MUST reject) proves the two
asymmetries are load-bearing, not decoration:

* a profile that swaps the ``sequence`` and ``melodic`` weights produces a
  DIFFERENT total — so the weight-name -> field-name binding is real, not a
  coincidence of equal weights;
* the tie-break key must EXCLUDE ``melodic`` and follow the genre permutation —
  a key that included ``melodic_score`` or used the wrong genre order would
  mis-order a crafted pair.
"""

import dataclasses

from subject_generator.kopfmotiv_viewpoints import (
    FUGUE_PROFILE,
    INVENTION_PROFILE,
    KOPFMOTIV_VIEWPOINTS,
    KopfmotivGenreProfile,
    RawComponents,
    profile_for_genre,
    weighted_total,
)


# The four-level transposition ceiling and the canonical-key count the old
# scorer used as normalisation denominators (objective.CANONICAL_KEYS has 11
# entries; transposable levels are normalised against 5).
_N_INV_KEYS: int = 11
_MELODIC_WEIGHT: float = 1 / 3
_REMAINDER: float = 1 - _MELODIC_WEIGHT

# The old per-genre weight maps, restated literally (the snapshot's source of
# truth — NOT imported from the registry).
_OLD_FUGUE_WEIGHTS: dict[str, float] = {
    "stretto": 0.40 * _REMAINDER,
    "inversion": 0.25 * _REMAINDER,
    "fragmentation": 0.20 * _REMAINDER,
    "sequence": 0.15 * _REMAINDER,
    "melodic": _MELODIC_WEIGHT,
}
_OLD_INVENTION_WEIGHTS: dict[str, float] = {
    "sequence": 0.40 * _REMAINDER,
    "inversion": 0.25 * _REMAINDER,
    "fragmentation": 0.20 * _REMAINDER,
    "stretto": 0.15 * _REMAINDER,
    "melodic": _MELODIC_WEIGHT,
}


def _old_norms(raw: RawComponents) -> dict[str, float]:
    """The old inline normalisation, restated literally."""
    return {
        "stretto": raw.n_clean_stretto_offsets / max(1, raw.n_degrees),
        "inversion": raw.n_clean_inversion_keys / _N_INV_KEYS,
        "fragmentation": float(raw.fragmentation_score),
        "sequence": raw.n_transposable_levels / 5,
        "melodic": raw.melodic_score,
    }


def _old_total(raw: RawComponents, weights: dict[str, float]) -> float:
    """The old inline weighted sum, in the old literal addition order."""
    norms: dict[str, float] = _old_norms(raw)
    return (
        weights["stretto"] * norms["stretto"]
        + weights["inversion"] * norms["inversion"]
        + weights["fragmentation"] * norms["fragmentation"]
        + weights["sequence"] * norms["sequence"]
        + weights["melodic"] * norms["melodic"]
    )


# A handful of candidates spanning the corners (zeroes, partial, saturated).
_SNAPSHOT_RAWS: tuple[RawComponents, ...] = (
    RawComponents(
        n_clean_stretto_offsets=3, n_clean_inversion_keys=7,
        n_transposable_levels=4, fragmentation_score=1, melodic_score=0.625,
        n_degrees=4, n_inversion_keys=_N_INV_KEYS,
    ),
    RawComponents(
        n_clean_stretto_offsets=0, n_clean_inversion_keys=0,
        n_transposable_levels=0, fragmentation_score=0, melodic_score=0.0,
        n_degrees=6, n_inversion_keys=_N_INV_KEYS,
    ),
    RawComponents(
        n_clean_stretto_offsets=5, n_clean_inversion_keys=11,
        n_transposable_levels=2, fragmentation_score=1, melodic_score=1.0,
        n_degrees=5, n_inversion_keys=_N_INV_KEYS,
    ),
    RawComponents(
        n_clean_stretto_offsets=1, n_clean_inversion_keys=3,
        n_transposable_levels=1, fragmentation_score=0, melodic_score=0.428571,
        n_degrees=3, n_inversion_keys=_N_INV_KEYS,
    ),
)


def check_registry_normalisers_match_old_per_component() -> None:
    """Each viewpoint's normaliser reproduces the old per-component value."""
    for raw in _SNAPSHOT_RAWS:
        expected: dict[str, float] = _old_norms(raw)
        for vp in KOPFMOTIV_VIEWPOINTS:
            got: float = vp.normalise(raw)
            assert got == expected[vp.name], (
                f"viewpoint {vp.name!r} normalise={got} != old {expected[vp.name]} "
                f"for raw={raw}"
            )


def check_registry_total_matches_old_weighted_sum() -> None:
    """weighted_total reproduces the old weighted sum bit-for-bit, both genres."""
    cases: tuple[tuple[KopfmotivGenreProfile, dict[str, float]], ...] = (
        (FUGUE_PROFILE, _OLD_FUGUE_WEIGHTS),
        (INVENTION_PROFILE, _OLD_INVENTION_WEIGHTS),
    )
    for profile, old_weights in cases:
        for raw in _SNAPSHOT_RAWS:
            got: float = weighted_total(raw=raw, profile=profile)
            expected: float = _old_total(raw=raw, weights=old_weights)
            assert got == expected, (
                f"weighted_total={got!r} != old {expected!r} for raw={raw}"
            )


def check_profile_weights_match_old_maps() -> None:
    """The registry's genre weights equal the old hard-coded maps exactly."""
    assert FUGUE_PROFILE.weights == _OLD_FUGUE_WEIGHTS, (
        f"fugue weights drifted: {FUGUE_PROFILE.weights}"
    )
    assert INVENTION_PROFILE.weights == _OLD_INVENTION_WEIGHTS, (
        f"invention weights drifted: {INVENTION_PROFILE.weights}"
    )


def check_tie_break_fields_match_old_tuples() -> None:
    """The derived tie-break field order equals the old hard-coded tuples,
    and EXCLUDES the weighted-only melodic axis."""
    assert FUGUE_PROFILE.tie_break_fields() == (
        "n_clean_stretto_offsets",
        "n_clean_inversion_keys",
        "n_transposable_levels",
        "fragmentation_score",
    ), f"fugue tie-break drifted: {FUGUE_PROFILE.tie_break_fields()}"
    assert INVENTION_PROFILE.tie_break_fields() == (
        "n_transposable_levels",
        "n_clean_inversion_keys",
        "n_clean_stretto_offsets",
        "fragmentation_score",
    ), f"invention tie-break drifted: {INVENTION_PROFILE.tie_break_fields()}"
    for fields in (
        FUGUE_PROFILE.tie_break_fields(),
        INVENTION_PROFILE.tie_break_fields(),
    ):
        assert "melodic_score" not in fields, (
            "melodic is weighted-only and must never enter the tie-break key"
        )


def check_sequence_field_binding_is_explicit() -> None:
    """The 'sequence' weight-name binds the 'n_transposable_levels' field —
    the name asymmetry is modelled, not assumed coincident."""
    by_name: dict[str, str] = {vp.name: vp.field for vp in KOPFMOTIV_VIEWPOINTS}
    assert by_name["sequence"] == "n_transposable_levels", (
        f"sequence must bind n_transposable_levels, got {by_name['sequence']!r}"
    )
    assert by_name["melodic"] == "melodic_score"
    # melodic is the one weighted-only viewpoint.
    tie_break_names: frozenset[str] = frozenset(
        vp.name for vp in KOPFMOTIV_VIEWPOINTS if not vp.tie_break
    )
    assert tie_break_names == frozenset({"melodic"}), (
        f"exactly 'melodic' must be weighted-only, got {sorted(tie_break_names)}"
    )


# ---------------------------------------------------------------------------
# Rejection half (the fixtures this validator MUST reject)
# ---------------------------------------------------------------------------


def check_rejects_swapped_sequence_melodic_weights() -> None:
    """A profile that swaps the sequence<->melodic weights must produce a
    DIFFERENT total — proving the weight binding is load-bearing.  If the
    registry ignored the binding (e.g. summed by position), the swap would be
    silent and this assertion would fail to detect it."""
    swapped: dict[str, float] = dict(FUGUE_PROFILE.weights)
    swapped["sequence"], swapped["melodic"] = (
        swapped["melodic"], swapped["sequence"],
    )
    wrong_profile: KopfmotivGenreProfile = KopfmotivGenreProfile(
        weights=swapped,
        tie_break_order=FUGUE_PROFILE.tie_break_order,
    )
    # A raw where the sequence-normalised value differs from the melodic value,
    # so swapping their weights changes the total.
    raw: RawComponents = RawComponents(
        n_clean_stretto_offsets=3, n_clean_inversion_keys=7,
        n_transposable_levels=4, fragmentation_score=1, melodic_score=0.1,
        n_degrees=4, n_inversion_keys=_N_INV_KEYS,
    )
    correct: float = weighted_total(raw=raw, profile=FUGUE_PROFILE)
    wrong: float = weighted_total(raw=raw, profile=wrong_profile)
    assert correct != wrong, (
        "swapping sequence<->melodic weights left the total unchanged — the "
        "weight binding is not load-bearing, the registry is broken"
    )


def check_rejects_melodic_in_tie_break() -> None:
    """A profile whose tie_break_order names the weighted-only 'melodic' axis
    must be rejected at construction (asymmetry b is structural)."""
    bad_order: tuple[str, ...] = ("stretto", "inversion", "sequence", "melodic")
    rejected: bool = False
    try:
        KopfmotivGenreProfile(
            weights=dict(FUGUE_PROFILE.weights),
            tie_break_order=bad_order,
        )
    except AssertionError:
        rejected = True
    assert rejected, (
        "a tie_break_order containing 'melodic' must be rejected — the "
        "weighted-only axis cannot enter the tie-break key"
    )


def check_rejects_incomplete_weight_map() -> None:
    """A profile missing a viewpoint weight must be rejected at construction."""
    incomplete: dict[str, float] = dict(FUGUE_PROFILE.weights)
    del incomplete["fragmentation"]
    rejected: bool = False
    try:
        KopfmotivGenreProfile(
            weights=incomplete,
            tie_break_order=FUGUE_PROFILE.tie_break_order,
        )
    except AssertionError:
        rejected = True
    assert rejected, "an incomplete weight map must be rejected at construction"


def check_profile_for_genre_dispatch() -> None:
    """profile_for_genre returns the right profile and rejects unknown genres."""
    assert profile_for_genre(genre_type="fugue") is FUGUE_PROFILE
    assert profile_for_genre(genre_type="invention") is INVENTION_PROFILE
    rejected: bool = False
    try:
        profile_for_genre(genre_type="sonata")
    except AssertionError:
        rejected = True
    assert rejected, "unknown genre_type must be rejected"


def check_raw_components_is_frozen() -> None:
    """RawComponents is a frozen value type (L022)."""
    raw: RawComponents = _SNAPSHOT_RAWS[0]
    frozen: bool = False
    try:
        raw.n_degrees = 9  # type: ignore[misc]
    except dataclasses.FrozenInstanceError:
        frozen = True
    assert frozen, "RawComponents must be frozen"
