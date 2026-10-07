"""Fragmentation schedule and duration accounting for episode repetitions.

Chooses how many skeleton notes each repetition uses and the beat-aligned
span one statement occupies, and which transforms a schedule may name -- the
ones the path that realises the repetition SOUNDS. Split out of episode_planner
for M008 size. The renderer reads `carrier_texture` from here, so the planner
and the renderer consult one statement of which repetitions a certified carrier
takes.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton, Scoring
from episode.rhythm_transform import TransformSpec, apply_transform
from theory.statement_span import statement_span


# ---------------------------------------------------------------------------
# Fragmentation schedule
# ---------------------------------------------------------------------------


def _min_upper_for_lower_two(skeleton: PairedSkeleton) -> int:
    """Minimum upper note count whose time span covers >= 2 lower notes.

    Without this, aggressive fragmentation can produce a time span
    shorter than the lower voice's first note, leaving the solver with
    a single-note lower voice and no melodic motion (knot stasis).
    """
    lower_onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for d in skeleton.lower_durations:
        lower_onsets.append(pos)
        pos += d

    # We need the upper span to reach at least the onset of the 2nd lower note
    if len(lower_onsets) < 2:
        return len(skeleton.upper_degrees)

    target: Fraction = lower_onsets[1]
    cumulative: Fraction = Fraction(0)
    for i, dur in enumerate(skeleton.upper_durations):
        cumulative += dur
        if cumulative > target:
            return i + 1
    return len(skeleton.upper_degrees)


FRAGMENTATION_TENSION_THRESHOLD: float = 0.6


def _compute_fragmentation_schedule(
    skeleton: PairedSkeleton,
    repetition_count: int,
    scope: str,
    tension: float = 0.0,
) -> tuple[int, ...]:
    """Return one integer per repetition: skeleton notes to use.

    - First repetition: full skeleton.
    - Middle repetitions: full skeleton.
    - Last 1-2 repetitions (n_reps >= 3): fragmented to max(2, len // 2),
      but never below the minimum that gives the lower voice >= 2 notes.
    - n_reps >= 4, scope "extended": penultimate stays full (for augmentation).
    - Tension acceleration (v1.1 item 3b): at tension >=
      FRAGMENTATION_TENSION_THRESHOLD every repetition after the first
      is fragmented -- shorter cells, more frequent restarts, rising
      urgency toward the climax.
    """
    full: int = len(skeleton.upper_degrees)
    min_for_lower: int = _min_upper_for_lower_two(skeleton=skeleton)
    fragmented: int = max(2, full // 2, min_for_lower)

    if repetition_count <= 0:
        return ()

    if repetition_count == 1:
        return (full,)

    if tension >= FRAGMENTATION_TENSION_THRESHOLD and repetition_count >= 2:
        return (full,) + (fragmented,) * (repetition_count - 1)

    if repetition_count == 2:
        return (full, full)

    # n_reps >= 3
    schedule: list[int] = [full] * repetition_count

    # Last rep is always fragmented
    schedule[-1] = fragmented

    # n_reps >= 4: penultimate also fragmented, unless extended scope
    if repetition_count >= 4 and scope != "extended":
        schedule[-2] = fragmented

    return tuple(schedule)


# ---------------------------------------------------------------------------
# Duration accounting
# ---------------------------------------------------------------------------


def _statement_span(
    skeleton: PairedSkeleton,
    metre: tuple[int, int],
) -> Fraction:
    """Skeleton duration rounded up to the next beat (`theory.statement_span`, the one rule the
    device attestation reads too).

    Every repetition occupies this metrically regular span so that
    repetition boundaries fall on beats, not between them.
    """
    return statement_span(total_duration=skeleton.total_duration, metre=metre)


def carrier_texture(*, scoring: Scoring) -> bool:
    """True for a TWO-VOICE texture, where every non-prep repetition is tried on a certified
    carrier FIRST (`render_repetition._render_repetition`) and the transform path is only what
    it falls through to. The one statement of that rule: the renderer gates its carriers on it
    and the planner gates its transforms on it (`admitted_transforms`).

    Why two voices -- the case finding 0314 addresses: one running scale-subject voice cannot
    state a half-bar-moving triad, so the carrier arpeggiates the chord while the support runs
    the subject (division of labour). This covers a MODULATING episode too (Am->C and the like):
    its descending half-bar chords are the very case that most needs the third stated, and the
    sequenced-support fonte (a re-rooted subject fragment stepping down the chain) is the
    idiomatic descending-sequence line. The carrier spells every slot in ONE frame key, so a
    modulating episode only arpeggiates a slot whose WHOLE chord is frame-diatonic
    (`_all_slots_diatonic(whole_chord=True)`); a to-key chord the from key cannot spell
    (Dm->C's G-B-D) falls through rather than fabricate a chromatic. A texture of more parts is
    not this path's: the certified carrier is a two-line formula, and nothing layers a middle
    voice beside it (that layering was deleted in 2026-06). The gate counts the scoring's THEMATIC parts (its
    formation's `eligible`, the parts an episode sounds; it was trio_continuo's two leads over a continuo, a stage
    deleted 2026-10-07, docs/Tier3_Design/trio_continuo.md S3) until T1 re-keys it on the episode's planned sounding parts
    (nvoice_parts.md S10.6 item 125); a hand-built scoring with no formation counts its parts."""
    thematic: int = len(scoring.assignments) if scoring.formation is None else len(scoring.formation.eligible)
    return thematic == 2


def admitted_transforms(
    *, transforms: list[TransformSpec], scoring: Scoring,
) -> list[TransformSpec]:
    """The transforms an episode's schedule may name: only those the path that realises its
    repetitions SOUNDS.

    A certified carrier seats a certified pair and advances ONE span whatever the schedule
    names, so a transform scheduled on a carried repetition is never heard. For every transform
    but augment that costs nothing -- it advances one span either way. An augment is charged TWO
    by `_max_planned`, because the transform path doubles under it, while in a carrier texture
    the carrier takes the repetition in one: across the 40-piece invention/duetto batch on W1's
    layout (2026-09-23) augment sounded on 9 of 2097 repetitions. The unconsumed span did not
    vanish, it became the episode's free run-on, and a run-on of a bar or more between two
    knots tiles a flat line and loops a three-degree cell (`literal_repeat`; the mechanism #0413
    measured). So a carrier texture admits no augment: every repetition then advances one span
    whichever path takes it, and `_max_planned` is exact there.

    A dominant-PREP repetition skips the carriers and WOULD sound an augment, but which
    repetitions are prep is decided by the harmonic grid, and the grid is planned FROM the
    episodes (`plan_harmonic_grid` reads them), so no plan can tell a prep repetition from a
    carried one. The prep-device episode never reaches the augment gate anyway -- it is held to
    two statements and `select_transform` admits augment only from four. Outside a carrier
    texture the transform path realises every repetition a certified exchange does not take,
    so augment is admitted as before (`_max_planned` names that exchange residue)."""
    if not carrier_texture(scoring=scoring):
        return transforms
    return [t for t in transforms if t.type != "augment"]


def _max_planned(
    skeleton: PairedSkeleton,
    transform_schedule: tuple[str, ...],
    metre: tuple[int, int],
) -> Fraction:
    """What these repetitions consume of the gap: one statement span each, two under an augment.

    A transform-realised repetition advances the cumulative offset one statement span, or two
    under an augment (`render_repetition_store._finalise_repetition`); a certified carrier
    advances ONE whatever its transform. The schedule names only what its path sounds
    (`admitted_transforms`), so in a carrier texture -- where the carrier takes the repetition --
    there is no augment to charge and this sum is EXACT: it is what the carrier path advances.
    Outside a carrier texture an augment is realised by the transform path and charged two. The
    one residue is a thicker texture's certified exchange (`exchange_at`), which may carry an
    augment-scheduled repetition in one span; there it remains an upper bound, and no shipped
    genre reaches it (augment needs `scope: extended`, which only the two-voice duetto has).

    Its ONE use is to size the count so the statements neither OVERRUN the gap (#0499: a
    repetition opening at or past the episode's end with no span to render in) nor leave it an
    over-charge to swallow. Over-charging is NOT free: whatever it withholds from the
    statements becomes the directed free run-on (operator ruling on #0499), and a run-on of a
    bar or more loops. It decides the COUNT and nothing else -- it does not decide whether
    there is a tail, and it does not force the final statement full."""
    span: Fraction = _statement_span(skeleton=skeleton, metre=metre)
    return sum(
        (span * 2 if name.startswith("augment") else span for name in transform_schedule),
        Fraction(0),
    )


def statement_rhythm(
    *,
    skeleton: PairedSkeleton,
    n_notes: int,
    transform: TransformSpec,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """What one repetition of *n_notes* skeleton notes under *transform* actually SOUNDS as:
    the realised rhythm grid, at onsets from zero so two repetitions are comparable.

    A transform NAME is not a rhythm. Every diminish declines to subdivide a note already
    shorter than its `min_input_duration` (1/8 or 1/4 in `rhythm_transforms.yaml`), so on a
    fragment that is all sixteenths EVERY diminish is the identity and four differently-named
    transforms give one grid (#0413). This is the ledger's unit, and the count's."""
    return apply_transform(
        base_durations=skeleton.upper_durations[:n_notes], transform=transform,
    ).positions
