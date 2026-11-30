"""Build one EpisodeSpec for a single gap.

Holds the per-gap planning body factored out of plan_episodes: key
resolution, skeleton selection, transposition, repetition count with drift
cap, fragmentation and transform schedules, register/octaves, and the
EpisodeSpec assembly.  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

import logging
from fractions import Fraction

from common.constants import COMPOUND_LINK_MIN_BARS, EPISODE_DRIFT_CAP_DIATONIC
from common.constants_duration import RUN_ON_MIN
from common.domain import (
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    EXCHANGE_DEVICES,
    ExhibitionLedger,
    GeneratedSubjectPair,
    LINK_DEVICE,
    PANEL_DEVICES,
    PREP_DEVICE,
    PairedSkeleton,
    Scoring,
)
from common.domain_formation import Formation
from episode.episode_pseudo_third import pseudo_third_admitted
from episode.episode_planner_gaps import _key_at_bar
from episode.episode_planner_octaves import _compute_octaves
from episode.episode_planner_register import _compute_register
from episode.episode_planner_schedule import (
    _compute_fragmentation_schedule,
    _max_planned,
    _statement_span,
    admitted_transforms,
    statement_rhythm,
)
from episode.episode_planner_material import planned_pair, skeleton_for
from episode.episode_planner_skeleton import voice_exchange_viable
from episode.episode_planner_transposition import transposition_for
from episode.rhythm_transform import TransformSpec, select_transform

logger: logging.Logger = logging.getLogger(__name__)

# How many statements a dominant-PREPARATION episode spins before the run-on takes over.
# THE HOLD OWNS THE WHOLE STRETCH (operator ruling on #0465): a build-up is ONE gesture, so
# restating the head four times over a bass that does not move is the fragment-by-fragment
# treatment the ruling condemns, wearing the other hand. Two is the bound the rest of the
# system already uses for an unchanged shape -- the checker calls the third copy an error
# (`literal_repeat`, repetition_scan._MIN_LOOP_COPIES = 3) and the operator ruled the same
# for contour on 2026-08-14: "a shape may repeat once transposed, but the third bar must
# change". What follows is not silence: the run-on over a prep span is the held pedal with a
# SOLO figure line over it (`render_free_tail_voices._free_tail_pedal_voices`), which is what
# Bach's upper voice does over a pedal -- 5.5 notes to the bar over BWV 774 b29's two-bar
# hold (`tools/research/probe_dominant_pedal.py`).
_PREP_STATEMENTS: int = 2

# CUTTING THE COUNT when consecutive statements would sound identical was IMPLEMENTED,
# SWEPT and REFUTED (#0413, 2026-09-21). Where the material cannot vary -- a fragment whose
# notes are already at or below every diminish's `min_input_duration`, at transposition
# zero -- every statement is the same notes by arithmetic, and no schedule can help. Cutting
# the count to two and letting the run-on take back the room does NOT remove the loop: it
# MOVES it, because the run-on is directed at the last statement's own anchor and over a
# bar or more it has nowhere to go, so it oscillates a three-note cell instead. Measured on
# the duetto in C: seeds 1002, 1003 and 1004 went from 0 errors to 3, 2 and 2, every one a
# `literal_repeat` in the tail. Do not re-propose it without first giving the run-on
# somewhere to aim. The same mechanism is what an augment charged two spans on a repetition
# the certified carrier advanced in one did, silently -- which is why a carrier texture
# schedules no augment (`episode_planner_schedule.admitted_transforms`).

def _fresh_transform(
    *,
    skeleton: PairedSkeleton,
    n_notes: int,
    r: int,
    n_reps: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
    used: set[str],
    spun: set[tuple[tuple[Fraction, Fraction], ...]],
) -> TransformSpec:
    """The transform for repetition *r*, skipping any whose realised rhythm this round has
    already spun. Skipping is by NAME because that is the only handle `select_transform`
    takes; what is skipped FOR is the rhythm. When the admissible set is exhausted it
    returns a transform already used, which is the caller's signal that the round has
    ended -- exactly as before, and the loop therefore terminates."""
    seen: set[str] = set(used)
    while True:
        t: TransformSpec = select_transform(
            repetition_index=r,
            total_repetitions=n_reps,
            base_durations=skeleton.upper_durations[:n_notes],
            scope=scope,
            used_transforms=frozenset(seen),
            transforms=transforms,
            tension=episode_tension,
        )
        if t.name in seen:
            return t
        if statement_rhythm(
            skeleton=skeleton, n_notes=n_notes, transform=t) not in spun:
            return t
        seen.add(t.name)


def _build_transform_schedule(
    skeleton: PairedSkeleton,
    frag_schedule: tuple[int, ...],
    n_reps: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
) -> tuple[str, ...]:
    """Per-repetition leader transform names: each admissible RHYTHM once, then a new round.

    The ledger, not a memory of the last name only -- "never the previous" over a static weight
    ranking IS a 2-cycle, and a 2-cycle across a long gap is a literal repeat
    (`rhythm_transform_select.select_transform` rule 2).

    And the ledger is over what the repetition SOUNDS as, not over what the transform is
    called (#0413). A name-only ledger reports variety that is not there: on a fragment whose
    notes are already at or below every diminish's `min_input_duration` the whole admissible
    set collapses to one grid, and the schedule then spells four names over four identical
    bars. The round ends when the admissible set is exhausted -- either because every name has
    been used or because every remaining one would re-spin a rhythm already heard."""
    transform_names: list[str] = []
    used: set[str] = set()
    spun: set[tuple[tuple[Fraction, Fraction], ...]] = set()
    for r in range(n_reps):
        t: TransformSpec = _fresh_transform(
            skeleton=skeleton, n_notes=frag_schedule[r], r=r, n_reps=n_reps,
            scope=scope, episode_tension=episode_tension, transforms=transforms,
            used=used, spun=spun,
        )
        rhythm = statement_rhythm(
            skeleton=skeleton, n_notes=frag_schedule[r], transform=t)
        if t.name in used or rhythm in spun:
            used.clear()
            spun.clear()
        transform_names.append(t.name)
        used.add(t.name)
        spun.add(rhythm)
    return tuple(transform_names)


def _schedules(
    *,
    skeleton: PairedSkeleton,
    n_reps: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
) -> tuple[tuple[int, ...], tuple[str, ...]]:
    """The (fragmentation, transform) schedules for a candidate repetition count.

    The two are computed together everywhere because the transform schedule reads the
    fragmentation one (each repetition's transform is chosen against the durations THAT
    repetition spins), so a count that changes invalidates both."""
    frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
        skeleton=skeleton, repetition_count=n_reps, scope=scope,
        tension=episode_tension,
    )
    return frag_schedule, _build_transform_schedule(
        skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
        scope=scope, episode_tension=episode_tension, transforms=transforms,
    )


def _run_on_fits(remainder: Fraction) -> bool:
    """Whether the run-on the statements leave is soundable: none at all, or a directed path of at
    least `RUN_ON_MIN` (common.constants_duration). Negative is an overrun (#0499)."""
    return remainder == 0 or remainder >= RUN_ON_MIN


def _fill_schedule(
    *,
    skeleton: PairedSkeleton,
    available: Fraction,
    statement_span: Fraction,
    trans_interval: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
    metre: tuple[int, int],
    device: str,
    gap_start: int,
    gap_bars: int,
) -> tuple[int, tuple[int, ...], tuple[str, ...]]:
    """Whole statements tiling the gap. A directed free tail ALWAYS follows them.

    n_reps is the number of whole statement-spans that fit (floor, >= 1), so a
    statement is never truncated below the joint-solver's 2-knot floor (the
    sliver-rep crash) -- the sub-span left over is the free tail's, not a padded
    last rep. A modulating sequence is additionally drift-capped, past which a long
    sequence would dive off the instrument. The free tail is DIRECTED voice-leading
    (#0024), never a static grid-pad. A dominant-PREPARATION episode is additionally bounded
    to `_PREP_STATEMENTS`, so the build-up states its material and then hands the rest of the
    stretch to the run-on over the held pedal rather than restating it bar after bar.

    THE MIDDLE SECTION ALWAYS ENDS WITH A FREE RUN-ON (operator ruling on #0499): the
    tail soaks up whatever the repeats leave over, so what the plan owes and what the
    render consumed no longer have to agree to the last quarter-note. Which path realises
    a repetition is a render-time decision -- a certified carrier seats a certified pair
    and advances one span whatever its transform, while the generic path advances two
    under an augment. Solving the count against a FORECAST of that decision was
    implemented and swept, and it halved the duetto's yield (24 produced / 16 refused ->
    12 / 28, every new refusal an underfill), because the forecast drops statements the
    renderer would have fitted.

    So the forecast is gone from the two things it used to decide: whether there is a
    tail at all, and -- when the statements were forecast to cover the gap exactly --
    forcing the final statement FULL so it reached the boundary and was R016-clipped. A
    forced-full last statement is the thing the ruling replaces with the run-on. Letting
    the RENDERER own the count instead was refused: the plan, the trace and the device
    attestation would then all report a repetition count the music does not carry, and an
    attestation naming devices that do not sound is the defect #0500 exists to end.

    What removes the guess is the SCHEDULE, not a forecast: the caller passes only the
    transforms the realising path sounds (`admitted_transforms`), so a carrier texture --
    where the carrier takes the repetition -- schedules no augment, and every repetition
    advances one span whichever path takes it. `_max_planned` sizes the count against
    that advance, so the statements can never OVERRUN the gap (a repetition opening at or
    past the episode's end with no span to render in, the other sign of #0499), and in a
    carrier texture it is EXACT, so the run-on is the sub-span remainder the floor leaves --
    save where the drift cap or `_PREP_STATEMENTS` holds the count below that floor, which
    is a deliberate hand-over to the run-on, not a charge. Over-charging is NOT free: the charge the render never draws lands in the run-on, and
    a run-on of a bar or more between two knots loops a three-degree cell (the #0413
    mechanism above) -- an augment charged two spans on a repetition the carrier advanced
    in one grew exactly those run-ons, and W1's longer links grew them further. Nor may the
    run-on be a SLIVER: it is a directed path of at least two of the generator's finest notes
    (`RUN_ON_MIN`), so a remainder shorter than that hands one statement back to it (invention
    C/1019: a #0500 overhang of 7/16 left five half-bar statements a sixteenth-long run-on, which
    the tiler diminished into 5/128s) -- while more than one statement remains: a gap holding a
    single statement keeps it, and a sliver there goes unguarded (none in 41 duetti measured
    2026-09-28, which held one single-statement episode). Returns (n_reps, frag_schedule,
    transform_schedule)."""
    n_reps: int = max(1, int(available / statement_span))
    if device == PREP_DEVICE:
        n_reps = min(n_reps, _PREP_STATEMENTS)
    if trans_interval != 0:
        n_reps = min(n_reps, EPISODE_DRIFT_CAP_DIATONIC // abs(trans_interval) + 1)
    frag_schedule, transform_schedule = _schedules(
        skeleton=skeleton, n_reps=n_reps, scope=scope,
        episode_tension=episode_tension, transforms=transforms,
    )
    while n_reps > 1 and not _run_on_fits(available - _max_planned(
        skeleton=skeleton, transform_schedule=transform_schedule, metre=metre,
    )):
        n_reps -= 1
        frag_schedule, transform_schedule = _schedules(
            skeleton=skeleton, n_reps=n_reps, scope=scope,
            episode_tension=episode_tension, transforms=transforms,
        )
    logger.info(
        "episode at bar %d: %d-bar gap holds %d whole statements; the directed free "
        "tail takes whatever they leave over",
        gap_start, gap_bars, n_reps,
    )
    return n_reps, frag_schedule, transform_schedule


def _exchange_and_compound(
    *,
    schedule: DeviceSchedule | None,
    ledger: ExhibitionLedger | None,
    device: str,
    panel_ordinal: int | None,
    gap_bars: int,
    n_reps: int,
    skeleton: PairedSkeleton,
    register: dict[int, tuple[int, int]],
    formation: Formation,
    pair: tuple[int, int],
) -> tuple[int | None, int | None, bool]:
    """(exchange_interval, exchange_at, compound_episode) for one gap, chosen by its DEVICE.

    The odd/even interleave this replaces (ear-approved 2026-08-24, ruled out 2026-09-18) gave the
    compound texture to odd gaps and an exchange to even ones, and cycled 8/10/12 across them -- so
    a combination could sound twice and the texture alternated on nothing audible. Now:

      * a voice EXCHANGE rides a two-voice MOVING panel (`EXCHANGE_DEVICES`: a sequence or a
        modulation -- a pedal holds its bass and a solo sounds one voice, so neither can exchange),
        at the interval the exhibition ledger assigns to that panel's ordinal. Beyond the certified
        list the panel is a plain sequence. The certified interval is FORCED (the ambitus
        `voice_exchange_viable` gate is dropped: the certified lift, not a register swap, makes it
        clean);
      * the COMPOUND carrier (Device E) takes a LINK gap of at least COMPOUND_LINK_MIN_BARS -- the
        relief between two trades, where the two-band texture has room to read as two voices;
      * a genre with no device schedule keeps the generic ambitus-chosen exchange, on panels only: the
        planned *pair* (lead, follower) must fit its bands swapped, ordered by *formation*.

    No episode is ever both, because a link is never a panel."""
    if (schedule is not None and schedule.implied_polyphony
            and device == LINK_DEVICE and gap_bars >= COMPOUND_LINK_MIN_BARS):
        return None, None, True
    if device in EXCHANGE_DEVICES and ledger is not None and panel_ordinal is not None:
        owed: int | None = ledger.exchange_for_panel(panel_ordinal=panel_ordinal)
        if owed is not None:
            # At the octave the changed leader is the entire device. Reserve
            # an extra trade before the shortened, seam-constrained tail.
            return owed, max(1, (n_reps - 1) // 2) if owed == 8 else n_reps // 2, False
    exchange: int | None = (
        n_reps // 2
        if device in PANEL_DEVICES and n_reps >= 3
        and voice_exchange_viable(skeleton=skeleton, register=register, formation=formation,
                                  lead=pair[0], follower=pair[1])
        else None
    )
    return None, exchange, False


def _entry_overhang_into(
    *,
    previous_entry: EntrySpec | None,
    gap_start: int,
) -> Fraction:
    """How far a preceding DELAYED entry's material reaches into `gap_start` (#0500).

    An entry claims whole bars but a delayed one SOUNDS past them: its follower opened `delay`
    in and still owed the whole subject, and its leader is carrying cs1's tail under it. That
    surplus lands in the first bar of whatever comes next, so this episode may not be entered
    until it stops. Only an entry that ends exactly where this gap begins can overhang into it;
    anything else is separated by at least one other span and reaches nothing here."""
    if previous_entry is None:
        return Fraction(0)
    if previous_entry.bar + previous_entry.entry_bars != gap_start:
        return Fraction(0)
    return previous_entry.overhang


def _plan_one_episode(
    gap_idx: int,
    gap_start: int,
    gap_bars: int,
    key_journey: list[tuple[int, str]],
    skeletons: dict[str, PairedSkeleton],
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    scope: str,
    bl: Fraction,
    transforms: list[TransformSpec],
    device: str,
    previous_entry: EntrySpec | None,
    next_entry: EntrySpec | None,
    panel_ordinal: int | None = None,
    ledger: ExhibitionLedger | None = None,
    schedule: DeviceSchedule | None = None,
) -> EpisodeSpec | None:
    """Plan one gap into an EpisodeSpec, or None for a zero-bar gap.

    `device` is the walked block this gap realises (`DevelopmentPlan.device_at_gap`): it chooses
    the skeleton source, and with `panel_ordinal` and the exhibition `ledger` it chooses the voice
    exchange. `previous_entry` is the statement this episode answers -- its lead voice hands off,
    its treatment carries material continuity -- and `next_entry` the statement it DELIVERS; the
    two SEAMS together choose the skeleton (`episode_planner_material.preference_for`).
    `schedule` carries the duetto's device knobs (duetto_genre.md Device B/E); None for every
    other genre."""
    if gap_bars <= 0:
        return None
    assert scoring.formation is not None, (
        f"episode at bar {gap_start}: the episode names its lead and follower from the scoring's FORMATION "
        f"(common.imitative_parts), and this scoring carries none; score it with "
        f"driver_scoring.scoring_from_formation (a test: tests/formed_scoring.formed)")

    # The gap's own bars, LESS whatever a preceding DELAYED entry still sounds into the first
    # of them (#0500): the episode owns the bars but may not open until the overhanging
    # follower and its leader's continuation have stopped. Zero off the delayed path.
    start_offset: Fraction = _entry_overhang_into(previous_entry=previous_entry, gap_start=gap_start)
    available: Fraction = gap_bars * bl - start_offset
    # The gap is born HERE, so its emptiness is refused here -- not two modules downstream, where
    # the renderer's OVERRUN assert used to be the first to notice and blamed #0499's count/path
    # disagreement for an episode that never had a span at all. Only a slid entry can overhang a
    # whole gap: a #0526 slide chain grows by every delay it carries, and a contiguous pile once
    # handed its terminal episode more residue than the episode was long (duetto D/37 --subject
    # prize_C_42_09: a seven-bar pile's delays summed to 5/2 against a 2-bar gap). The pile now
    # breaks into waves (`planner.pile_waves`), so this is the backstop, not the mechanism.
    assert available > 0, (
        f"episode at bar {gap_start} has NO ROOM: its {gap_bars}-bar gap spans {gap_bars * bl}, but "
        f"the {previous_entry.treatment} entry at bar {previous_entry.bar} (entered "
        f"{previous_entry.start_offset} late, delay {previous_entry.delay}) still sounds {start_offset} "
        f"into it, so its material also runs {-available} into the stamp at bar {gap_start + gap_bars}."
        f" The residue is a #0526 slide chain's, which `stretto_tail.slide_chain_admissible` admits "
        f"by BAR arithmetic; its TIME is bounded where the chain is laid out -- the far-point pile's "
        f"waves (`planner.pile_waves`) keep every overhang inside one claim -- so a chain reaching "
        f"here was not laid out by them. Fix the layout; do not clip the overhang here, which cuts "
        f"the stretto follower (#0526's own defect).")

    # 1. Determine keys
    from_key: str = _key_at_bar(key_journey=key_journey, bar=gap_start)
    to_key: str = _key_at_bar(
        key_journey=key_journey, bar=gap_start + gap_bars - 1,
    )

    # 2. Select skeleton -- by what this gap DOES: the two seams it touches (the statement it
    # answers and the statement it delivers) and, failing both, the walked device. Never its index.
    skeleton: PairedSkeleton = skeleton_for(
        device=device, skeletons=skeletons, previous_entry=previous_entry,
        next_entry=next_entry,
    )

    # 3. Transposition interval
    trans_interval: int = transposition_for(
        from_key=from_key, to_key=to_key, bars=gap_bars,
    )

    # 4. Repetition count -- GROW real statements to cover the whole gap; never
    # floor-and-stretch (the former contract that produced the noodling).
    statement_span: Fraction = _statement_span(skeleton=skeleton, metre=pair.metre)

    # Episode tension (v1.1 item 3): the arc value at the gap's first bar drives
    # fragmentation acceleration and rhythm-transform density. Computed before the
    # fill so the grow loop reads it.
    tension_idx: int = min(max(gap_start - 1, 0), len(arc.tension_curve) - 1)
    episode_tension: float = arc.tension_curve[tension_idx]

    # 5-6. Fill: whole statements tile the gap; a directed free tail ALWAYS follows and
    # takes any remainder (never a static pad, never a sliver last rep). See _fill_schedule.
    # The schedule names only transforms the realising path SOUNDS (`admitted_transforms`):
    # a carrier texture's repetitions are carried in one span, so it schedules no augment.
    n_reps, frag_schedule, transform_schedule = _fill_schedule(
        skeleton=skeleton, available=available, statement_span=statement_span,
        trans_interval=trans_interval, scope=scope, episode_tension=episode_tension,
        transforms=admitted_transforms(transforms=transforms, scoring=scoring),
        metre=pair.metre, device=device, gap_start=gap_start, gap_bars=gap_bars,
    )

    # 7. The skeleton's two parts, by the imitative Form's part rules (common.imitative_parts,
    # nvoice_parts.md S10.6 item 122): the LEAD is the HAND-OFF -- the part that did not lead the
    # entry this episode answers (the foundation, unless the foundation led it, then the first
    # part) -- and the FOLLOWER is the lead's companion, planned once here as
    # `EpisodeSpec.follower_voice` for every later reader. The lead may be the foundation, so it is
    # never collapsed to the top. The retired `gap_idx % 2` alternation rotated on a position in the
    # gap list, which is exactly the clock L028 forbids -- and a listener cannot hear a gap index.
    lead_voice, follower_voice = planned_pair(formation=scoring.formation, previous_entry=previous_entry)

    # 8. Register and octaves
    register: dict[int, tuple[int, int]] = _compute_register(
        arc=arc, scoring=scoring, total_bars=total_bars,
        voice_count=voice_count, bar=gap_start,
    )
    octaves: dict[int, list[int]] = _compute_octaves(
        skeleton=skeleton, key=from_key, register=register,
        follower=follower_voice, lead_voice=lead_voice,
    )

    # Follower schedule: mirrors the leader. Kept deliberately (operator ruling 2026-09-15): revisit
    # only if an ear complaint names the episodes, and then measure Bach's follower transforms first.
    follower_schedule: tuple[str, ...] = transform_schedule

    exchange_interval, exchange, compound_episode = _exchange_and_compound(
        schedule=schedule, ledger=ledger, device=device, panel_ordinal=panel_ordinal,
        gap_bars=gap_bars, n_reps=n_reps, skeleton=skeleton, register=register,
        formation=scoring.formation, pair=(lead_voice, follower_voice),
    )

    opening_oct: dict[int, int] = {
        v: octaves[v][0] for v in octaves
    }

    return EpisodeSpec(
        start_bar=gap_start,
        bars=gap_bars,
        start_offset=start_offset,
        from_key=from_key,
        to_key=to_key,
        lead_voice=lead_voice,
        follower_voice=follower_voice,
        skeleton=skeleton,
        transposition_interval=trans_interval,
        repetition_count=n_reps,
        fragmentation_schedule=frag_schedule,
        transform_schedule=transform_schedule,
        follower_transform_schedule=follower_schedule,
        register=register,
        opening_octave=opening_oct,
        exchange_at=exchange,
        exchange_interval=exchange_interval,
        # Device D (duetto_genre.md S3.3a): `pseudo_third_admitted`.
        pseudo_third_voice=pseudo_third_admitted(
            wanted=schedule is not None and schedule.pseudo_third_voice, exchange_interval=exchange_interval,
            scoring=scoring, voices=(lead_voice, follower_voice)),
        implied_polyphony=compound_episode,
        device=device,
        # EVERY episode ends in a directed free tail. It is the run-on the operator ruled
        # for on #0499: it soaks up whatever the repetitions leave over, and it is empty
        # when they happen to cover the gap exactly. WHERE it settles is no longer this
        # value: since #0435 the tail is directed at the pitch each voice OPENS ON in the
        # next stamp, which the renderer reads from the sounded notes (`ctx.departure`,
        # `render_free_tail_prep._arrival_endpoint`) because the stamps are rendered ahead
        # of the episodes. (0, 0) -- the final statement's own anchor, with the next span
        # re-anchoring independently -- is what remains for a voice the next stamp does not
        # sound, and for a gap with no next stamp at all (the two halves of a journey
        # split). The planner cannot decide the rest: a seat is a pitch, not a pitch level,
        # and the frame it must be read in is the last repetition's, which only the render
        # knows.
        target_pitch_level=(0, 0),
    )
