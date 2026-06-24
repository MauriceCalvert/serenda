"""The Kopfmotiv scoring viewpoint registry — the search/evaluation seam.

A *viewpoint* is one named transform-utility axis of a `KopfmotivCandidate`.
This module is the single ordered registry that both `score_kopfmotiv` (the
weighted total) and `rank_candidates` (the tie-break key) read, so adding or
reweighting an axis is one registry entry, not four edit sites spread across
the produce/score boundary (subject_generator decomposition design, sec. 3.2).

Two asymmetries the candidate exposes are modelled here as first-class, NOT
papered over:

* **weight-name != field-name.** The weight-map key ``"sequence"`` is the same
  axis as the candidate field ``n_transposable_levels``.  A viewpoint binds the
  two explicitly via its ``field`` attribute; nothing else may assume the names
  coincide.

* **weighted-and-tie-break vs weighted-only.** ``melodic`` is WEIGHTED into the
  total but EXCLUDED from the tie-break key (the tie-break is the four
  integer-count axes, genre-permuted, not all five).  Each viewpoint declares
  ``tie_break``; ``rank_candidates`` reads only the tie-break viewpoints, in the
  genre's declared order, so a weighted-only axis can never leak into the key.

The per-genre weighting and the per-genre tie-break order are the two pieces of
genre data; the viewpoint definitions (name, bound field, normaliser, kind) are
genre-invariant and shared.
"""

import dataclasses
from collections.abc import Callable

__all__ = [
    "KOPFMOTIV_VIEWPOINTS",
    "FUGUE_PROFILE",
    "INVENTION_PROFILE",
    "KopfmotivGenreProfile",
    "KopfmotivViewpoint",
    "RawComponents",
    "profile_for_genre",
    "weighted_total",
]


# ---------------------------------------------------------------------------
# Raw, un-normalised component counts (the scorer fills this once per candidate)
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class RawComponents:
    """The raw transform-utility measurements for one candidate.

    Two denominators are context the scorer supplies because they belong to
    objective-owned tables, not to this registry: ``n_degrees`` (the candidate's
    note count — the stretto offsets are normalised against it) and
    ``n_inversion_keys`` (``len(CANONICAL_KEYS)`` — the inversion keys are
    normalised against the canonical-key table objective iterates).  The other
    two denominators are genre-invariant pure maxima carried below.
    """
    n_clean_stretto_offsets: int
    n_clean_inversion_keys: int
    n_transposable_levels: int
    fragmentation_score: int
    melodic_score: float
    n_degrees: int
    n_inversion_keys: int


# Genre-invariant normalisation maxima (the theoretical ceilings the old inline
# scorer used: transposable levels -> the four levels 2..5 mapped onto 5;
# fragmentation -> already 0/1).
TRANSPOSITION_LEVEL_COUNT: int = 5
FRAGMENTATION_MAX: int = 1


def _norm_stretto(raw: RawComponents) -> float:
    return raw.n_clean_stretto_offsets / max(1, raw.n_degrees)


def _norm_inversion(raw: RawComponents) -> float:
    return raw.n_clean_inversion_keys / raw.n_inversion_keys


def _norm_fragmentation(raw: RawComponents) -> float:
    return float(raw.fragmentation_score) / FRAGMENTATION_MAX


def _norm_sequence(raw: RawComponents) -> float:
    return raw.n_transposable_levels / TRANSPOSITION_LEVEL_COUNT


def _norm_melodic(raw: RawComponents) -> float:
    return raw.melodic_score


@dataclasses.dataclass(frozen=True)
class KopfmotivViewpoint:
    """One named transform-utility axis.

    ``name``       weight-map key (the genre weight maps key on this).
    ``field``      the `KopfmotivCandidate` integer field this axis tie-breaks
                   on; for the weighted-only ``melodic`` axis this is the score
                   field and is never read by the tie-break (``tie_break`` is
                   False).  This attribute is where the weight-name != field-name
                   asymmetry is bound explicitly.
    ``normalise``  pure `(RawComponents) -> float` mapping the raw count into
                   [0, 1] before weighting.
    ``tie_break``  True for the four integer-count axes that form the genre tie-
                   break key; False for ``melodic`` (weighted into the total but
                   excluded from the key).
    """
    name: str
    field: str
    normalise: Callable[[RawComponents], float]
    tie_break: bool


# The five viewpoints, declared once.  Order here is the canonical declaration
# order (stretto, inversion, fragmentation, sequence, melodic); the per-genre
# tie-break order is a separate, explicit permutation below — the tie-break
# order is NOT derivable from this order nor from weight magnitude.
KOPFMOTIV_VIEWPOINTS: tuple[KopfmotivViewpoint, ...] = (
    KopfmotivViewpoint(
        name="stretto",
        field="n_clean_stretto_offsets",
        normalise=_norm_stretto,
        tie_break=True,
    ),
    KopfmotivViewpoint(
        name="inversion",
        field="n_clean_inversion_keys",
        normalise=_norm_inversion,
        tie_break=True,
    ),
    KopfmotivViewpoint(
        name="fragmentation",
        field="fragmentation_score",
        normalise=_norm_fragmentation,
        tie_break=True,
    ),
    KopfmotivViewpoint(
        name="sequence",
        field="n_transposable_levels",
        normalise=_norm_sequence,
        tie_break=True,
    ),
    KopfmotivViewpoint(
        name="melodic",
        field="melodic_score",
        normalise=_norm_melodic,
        tie_break=False,
    ),
)

_VIEWPOINT_BY_NAME: dict[str, KopfmotivViewpoint] = {
    vp.name: vp for vp in KOPFMOTIV_VIEWPOINTS
}


@dataclasses.dataclass(frozen=True)
class KopfmotivGenreProfile:
    """Per-genre weighting + tie-break order over the shared viewpoints.

    ``weights``          maps every viewpoint name to its genre weight.
    ``tie_break_order``  the explicit, genre-permuted order of the tie-break
                         viewpoint names (the four integer-count axes).  This is
                         NOT derived from weight magnitude: the fugue order is
                         stretto > inversion > sequence > fragmentation even
                         though fragmentation outweighs sequence — the original
                         tie-break tuples fix this order and it is preserved
                         verbatim.
    """
    weights: dict[str, float]
    tie_break_order: tuple[str, ...]

    def __post_init__(self) -> None:
        names: frozenset[str] = frozenset(vp.name for vp in KOPFMOTIV_VIEWPOINTS)
        assert frozenset(self.weights) == names, (
            "KopfmotivGenreProfile.weights must name every viewpoint exactly "
            f"once; expected {sorted(names)}, got {sorted(self.weights)}"
        )
        tie_break_names: frozenset[str] = frozenset(
            vp.name for vp in KOPFMOTIV_VIEWPOINTS if vp.tie_break
        )
        assert frozenset(self.tie_break_order) == tie_break_names, (
            "KopfmotivGenreProfile.tie_break_order must be exactly the "
            f"tie-break viewpoints {sorted(tie_break_names)}, got "
            f"{sorted(self.tie_break_order)} — the weighted-only 'melodic' axis "
            "must not appear in the tie-break key"
        )

    def tie_break_fields(self) -> tuple[str, ...]:
        """The `KopfmotivCandidate` field names forming this genre's key, in
        order — resolved through each viewpoint's bound `field`."""
        return tuple(
            _VIEWPOINT_BY_NAME[name].field for name in self.tie_break_order
        )


# Melodic quality gets 1/3 of total; the remaining four share 2/3.
MELODIC_WEIGHT: float = 1 / 3
_REMAINDER: float = 1 - MELODIC_WEIGHT

FUGUE_PROFILE: KopfmotivGenreProfile = KopfmotivGenreProfile(
    weights={
        "stretto": 0.40 * _REMAINDER,
        "inversion": 0.25 * _REMAINDER,
        "fragmentation": 0.20 * _REMAINDER,
        "sequence": 0.15 * _REMAINDER,
        "melodic": MELODIC_WEIGHT,
    },
    tie_break_order=("stretto", "inversion", "sequence", "fragmentation"),
)
INVENTION_PROFILE: KopfmotivGenreProfile = KopfmotivGenreProfile(
    weights={
        "sequence": 0.40 * _REMAINDER,
        "inversion": 0.25 * _REMAINDER,
        "fragmentation": 0.20 * _REMAINDER,
        "stretto": 0.15 * _REMAINDER,
        "melodic": MELODIC_WEIGHT,
    },
    tie_break_order=("sequence", "inversion", "stretto", "fragmentation"),
)


def profile_for_genre(genre_type: str) -> KopfmotivGenreProfile:
    """Return the weighting + tie-break profile for ``genre_type``.

    Only "fugue" and "invention" are genre types here (the derivation in
    objective collapses every brief to one of these two)."""
    assert genre_type in ("fugue", "invention"), (
        f"Unknown kopfmotiv genre_type {genre_type!r}; expected 'fugue' or "
        "'invention'"
    )
    return FUGUE_PROFILE if genre_type == "fugue" else INVENTION_PROFILE


def weighted_total(raw: RawComponents, profile: KopfmotivGenreProfile) -> float:
    """Weighted sum of every viewpoint's normalised value under ``profile``.

    The terms are summed in the registry's declaration order (stretto,
    inversion, fragmentation, sequence, melodic) with explicit left-to-right
    chained addition — NOT ``sum()``, whose ``start=0`` seed perturbs the last
    ULP of the result and would break byte-identity with the old inline
    ``a + b + c + d + e``.  The fold begins from the first term, not 0.
    """
    terms: list[float] = [
        profile.weights[vp.name] * vp.normalise(raw)
        for vp in KOPFMOTIV_VIEWPOINTS
    ]
    total: float = terms[0]
    for term in terms[1:]:
        total = total + term
    return total
