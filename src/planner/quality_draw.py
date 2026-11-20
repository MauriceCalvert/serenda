"""Drawing a chord's QUALITY (S18, #0290).

The planner used to emit root motion and no quality: every degree took its one diatonic
triad, so the engine played 8 chord types where Bach plays 18 on the same roots. Two
draws replace that.

**Q1a, once per piece** -- `draw_piece_profile`. A vector over the qualities, blended from
k >= 3 movements' own profiles with the maximum weight bounded (R4e). NOT the pooled
marginal: every quality is overdispersed across movements (measurements S8.9 -- `major`
runs .049 to .320, a 6.5x range, at X2/df 11.94), so a single shared table hands every
piece the corpus average, which is the pooled-mean failure R4a and R5 both name.

**Q1b, once per chord** -- `draw_quality`. The pooled `(degree, mode)` row TILTED by the
piece profile. The split is what keeps both facts: the conditional SHAPE is the grammar
and is shared (degree 5 is dominant-flavoured in every prelude), while the overall COLOUR
is the piece's own (one prelude is full of diminished chords, another has almost none).

Q2 and Q3 are vetoes applied to that row before the draw, not weights inside it, and the
draw is ONE draw from the renormalised remainder -- never draw-and-retry, so there is no
attempt bound to exhaust (L011) and the result is deterministic per seed.
"""
from __future__ import annotations

import random
from fractions import Fraction

from axis_draw.axis_hull import simplex_weights
from common.constants_harmonic_grammar import (
    DOMINANT_VETOED_QUALITIES, MIN_SEVENTH_SPAN, UNEMITTABLE_QUALITIES,
)
from common.constants_planner_axes import (
    HULL_BLEND_K, SEED_AXIS_QUALITY_PROFILE_SALT,
)
from axis_draw.axis_streams import axis_rng
from planner.harmonic_planner_proto import Proto
from planner.quality_table import MovementProfile, QualityTable
from theory.chord_spelling import SEVENTH_QUALITIES
from theory.locally_complete import locally_complete_qualities

# The R4e bound, matching axis_hull's: uniform simplex weights over k = 3 give an expected
# maximum weight of about 0.61, which is a point on a face NEAR A VERTEX -- i.e. very
# nearly one movement's own fingerprint. Bounding the maximum is what makes "inside the
# hull" mean away from the vertices.
_PROFILE_MAX_WEIGHT: float = 0.50
# The L011 guard on the quote-free sample. Exhaustion needs every one of 64 draws of k
# movements to land inside a single work; the loader refuses an artefact with fewer than
# two works, so this guards a corrupt population rather than a path a legal compose takes.
_QUOTE_MAX_ATTEMPTS: int = 64
# Below this the tilted, vetoed row has no mass worth drawing from and the caller is told
# so rather than handed a distribution built from floating-point residue.
_MIN_TOTAL_MASS: float = 1e-12


def _quote_free_profiles(*, rng: random.Random, profiles: tuple[MovementProfile, ...],
                         k: int) -> tuple[MovementProfile, ...]:
    """`k` DISTINCT movements spanning at least two WORKS (S6.7).

    Grouped by work, not by movement: a parameter vector traceable to one movement is a
    quote, while a value shared across the slice is lingua franca. Two movements of one
    work are one witness, exactly as the surface gate collapses a piece and its own
    transcription.
    """
    for _attempt in range(_QUOTE_MAX_ATTEMPTS):
        rows = tuple(rng.sample(profiles, k))
        if len({r.work for r in rows}) >= 2:
            return rows
    counts: dict[str, int] = {}
    for row in profiles:
        counts[row.work] = counts.get(row.work, 0) + 1
    assert False, (
        f"no quote-free sample of k={k} profiles in {_QUOTE_MAX_ATTEMPTS} attempts; work "
        f"histogram {sorted(counts.items(), key=lambda kv: -kv[1])}. The loader refuses a "
        f"single-work artefact, so this population is corrupt")


def draw_piece_profile(*, seed: int, table: QualityTable,
                       k: int = HULL_BLEND_K) -> dict[str, float]:
    """Q1a: THE piece's own quality profile, drawn once and stamped on the plan.

    Drawn once so every chord in a piece is tilted the same way and the piece has ONE
    harmonic colour rather than a fresh one per bar. Its own RNG stream, so the number of
    chords a piece happens to contain cannot re-roll its colour.
    """
    assert k >= HULL_BLEND_K, f"k must be at least {HULL_BLEND_K} (R4e), got {k}"
    rng: random.Random = axis_rng(seed=seed, salt=SEED_AXIS_QUALITY_PROFILE_SALT)
    rows = _quote_free_profiles(rng=rng, profiles=table.profiles, k=k)
    weights = simplex_weights(rng=rng, k=k, max_weight=_PROFILE_MAX_WEIGHT)
    blended: dict[str, float] = {
        quality: sum(weights[j] * rows[j].shares[i] for j in range(k))
        for i, quality in enumerate(table.qualities)
    }
    total: float = sum(blended.values())
    assert total > _MIN_TOTAL_MASS, (
        f"the blended profile has no mass ({total}); a convex blend of distributions is a "
        f"distribution, so the artefact is corrupt")
    return {quality: value / total for quality, value in blended.items()}


def _tilted_weights(*, row: dict[str, float], profile: dict[str, float],
                    table: QualityTable) -> dict[str, float]:
    """Q1b's tilt: the pooled conditional row scaled by `profile[q] / marginal[q]`.

    A piece whose profile matches the corpus marginal is tilted by 1.0 everywhere and
    draws the pooled row unchanged; a piece full of diminished chords scales that column
    up wherever the conditional row admits one at all. The conditional shape survives the
    tilt because it multiplies rather than replaces -- a degree the corpus never colours
    diminished still cannot be, however dark the piece.
    """
    return {
        quality: row[quality] * (profile[quality] / table.marginal[quality])
        for quality in table.qualities
        if table.marginal[quality] > 0.0
    }


def draws_quality(*, proto: Proto, force: bool) -> bool:
    """Whether a slot DRAWS its quality (S18): the diatonic branch alone. A forced dominant (*force*,
    `harmonic_planner_resolve._should_force_dominant`) and a secondary dominant keep the B2 major triad and a
    Picardy tonic its raised third -- authored, never drawn -- so Q3, which governs the draw, never governs a
    pair of them (`quality_invariants.check_no_repeated_quality`)."""
    return proto.secondary_target is None and not force and not proto.picardy_third and not proto.pedal_triad


def draw_quality(*, degree: str, mode: str, previous: str | None, function: str,
                 profile: dict[str, float], table: QualityTable,
                 rng: random.Random, span: Fraction, forbid: frozenset[str] = frozenset(),
                 avoid: frozenset[str] = frozenset()) -> str:
    """The quality for one chord (S18.3). One draw, no retry, no attempt bound.

    Order: take the pooled row for `(degree, mode)`; tilt it by the piece profile (Q1b);
    zero every quality OUTSIDE the locally-complete palette for `(mode, degree)`; zero
    every quality vetoed by Q2 when `function` is dominant; zero the unemittable; zero
    `previous` (Q3); renormalise; draw.

    The locally-complete veto is the sibling of Q2 (quality_layering.md Phase A). The draw
    is neighbour-blind, so it may only choose qualities that impose no dependency on a slot
    it cannot reach: the diatonic triad and its diatonic seventh. Everything it removes --
    modal mixture (a minor tonic in a major key) and the secondary dominants -- is a
    dependency chord the planner owns and places up front, where the neighbours can be
    arranged. It is lossless for correctness: every quality it deletes is one the draw was
    never entitled to decide.

    Q3 is about the PREVIOUS CHORD ALONE and needs no run-length counter: forbidding a run
    of two forbids a run of five by construction, since a run of five is reached only by
    passing through a run of two. The measurement (S8.7) is bimodal -- runs of 2-4
    suppressed to about half of chance, runs of 5+ nearly twice chance -- and only the
    suppression is specified. A long sustain is a prolongation or a pedal, which has a
    musical reason we have not measured; emitting one without that reason is noise wearing
    the shape of a pattern (operator ruling 2026-08-06).

    `span` is the chord's own length in the note stream (whole-note units). A seventh is a
    "the chord has time to unfold" event -- a voice needs a free onset beyond the triad to
    sound it -- so a chord at or under `MIN_SEVENTH_SPAN` vetoes every seventh-bearing
    quality and draws a triad. The gate reads the SPAN, never the bar or the metre: the same
    notes barred 6/8 or 2/4 are the same notes, so rebarring cannot change the quality drawn
    (operator ruling 2026-08-24). A triad is always locally complete, so a triad always survives.

    `forbid` is Q3 looking FORWARD as well as back. Some slots are authored rather than
    drawn -- the forced and secondary dominants are a major triad by the B2 contract --
    and a drawn `major` immediately before one produces a repeat this draw could not
    otherwise see coming. The caller passes what the NEXT slot will play, so Q3 holds
    across the whole emitted grid rather than only across the slots that drew. Measured:
    without it, prelude seed 1000 emits four `major -> major` pairs, every one of them a
    drawn major followed by the authored dominant.
    """
    assert function, "a chord's function must be named for the Q2 veto to be decidable"
    assert degree.isdigit() and 1 <= int(degree) <= 7, (
        f"draw_quality expects a DIATONIC degree 1-7, got {degree!r}. Only the diatonic "
        f"branch of _resolve_chord draws (the applied and forced dominants are authored), "
        f"so a chromatic-degree row is never a draw target -- fix the caller")
    weights: dict[str, float] = _tilted_weights(
        row=table.row(mode=mode, degree=degree), profile=profile, table=table)
    # The HARD vetoes -- correctness, never yielded. The locally-complete restriction is
    # one of them: veto every emittable quality NOT in the palette for this slot (the
    # draw is neighbour-blind and may only choose a quality that imposes no dependency).
    # Subtracting the complement keeps it in the same `hard_vetoed` set the dead-end assert
    # reports on. Unemittability and Q2 (no minor-flavoured dominant) are the others.
    #
    # The palette stays `locally_complete_qualities`. A quality that is locally complete only
    # through an ALTERED scale form (harmonic minor raises 7, melodic raises 6) is NOT vetoed
    # here -- it is legal, and it is the ROOT that was wrong: `_drawn_chord` now roots such a
    # quality on the altered degree, which is where its stack actually sits (#0360). Vetoing
    # them instead was tried and is wrong twice over: it deletes `vii` from minor, and it
    # leaves degrees 6 and 7 with `major` as their only short-span option, so an adjacent
    # VI->VII cannot satisfy Q3 at all.
    hard_vetoed: set[str] = set(UNEMITTABLE_QUALITIES) | (
        set(table.qualities) - locally_complete_qualities(mode=mode, degree=int(degree)))
    if function == "dominant":
        hard_vetoed |= DOMINANT_VETOED_QUALITIES
    if span <= MIN_SEVENTH_SPAN:
        # Too brief in the note stream to sound a seventh (`MIN_SEVENTH_SPAN`): veto every
        # seventh-bearing quality, so the draw falls to the plain triad the figuration can always
        # state. The triad of every degree is locally complete, so a triad always survives.
        hard_vetoed |= SEVENTH_QUALITIES
    hard_live: dict[str, float] = {
        quality: weight for quality, weight in weights.items()
        if quality not in hard_vetoed and weight > 0.0
    }
    assert sum(hard_live.values()) > _MIN_TOTAL_MASS, (
        f"no quality survives the HARD vetoes for degree {degree} in {mode} "
        f"(function {function}): the row is "
        f"{ {q: round(w, 4) for q, w in weights.items()} } and the hard vetoes are "
        f"{sorted(hard_vetoed)}. That is a genuine dead end -- a degree whose whole "
        f"locally-complete palette is unemittable or Q2-vetoed -- and it is a fault in "
        f"the table or the veto, never something to paper over with a default")
    # Q3 is the SOFT no-repeat preference and YIELDS when the hard palette leaves nothing
    # else (quality_layering.md Phase A ruling): forbidding `previous` (back) and `forbid`
    # (the next authored slot, forward) can consume a two-member locally-complete palette
    # whole -- most often IV or I squeezed between a major7 and the authored major dominant.
    # Rather than dead-end, drop the Q3 vetoes when they would empty the row; the surviving
    # repeat is LC-FORCED, exactly as the applied-dominant pair is forced by the B2 contract,
    # and `quality_invariants._is_lc_forced` exempts it from the Q3 checker.
    q3_vetoed: set[str] = set(forbid)
    if previous is not None:
        q3_vetoed.add(previous)
    live: dict[str, float] = {
        quality: weight for quality, weight in hard_live.items()
        if quality not in q3_vetoed
    } or hard_live
    # `avoid` is the SOFTEST layer (toccata.md S6l.11, the raised sixth): it yields before Q3 does, so it can never
    # turn Q3's no-repeat into an LC-unforced repeat.
    live = {quality: weight for quality, weight in live.items() if quality not in avoid} or live
    total: float = sum(live.values())
    # One draw from the renormalised remainder. Iteration order is the artefact's
    # `qualities` order via _tilted_weights, so the walk is deterministic per seed.
    target: float = rng.random() * total
    cumulative: float = 0.0
    for quality, weight in live.items():
        cumulative += weight
        if target < cumulative:
            return quality
    return next(reversed(live))           # the float-residue tail; the last live quality
