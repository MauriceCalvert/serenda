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
    PairedSkeleton,
    Scoring,
)
from common import voice_layout
from common.voice_layout import VoiceLayout
from episode.episode_planner_gaps import _key_at_bar
from episode.episode_planner_octaves import _compute_octaves
from episode.episode_planner_register import _compute_register
from episode.episode_planner_schedule import (
    _compute_fragmentation_schedule,
    _compute_total_planned,
    _statement_span,
)
from episode.episode_planner_material import lead_for_gap, skeleton_for
from episode.episode_planner_skeleton import voice_exchange_viable
from episode.episode_planner_transposition import transposition_for
from episode.rhythm_transform import TransformSpec, select_transform

logger: logging.Logger = logging.getLogger(__name__)


def _build_transform_schedule(
    skeleton: PairedSkeleton,
    frag_schedule: tuple[int, ...],
    n_reps: int,
    scope: str,
    episode_tension: float,
    transforms: list[TransformSpec],
) -> tuple[str, ...]:
    """Per-repetition leader transform names: each admissible transform once, then a new round.

    The ledger, not a memory of the last name only -- "never the previous" over a static weight
    ranking IS a 2-cycle, and a 2-cycle across a long gap is a literal repeat
    (`rhythm_transform_select.select_transform` rule 2). `select_transform` returns a name already
    in *used* only when the admissible set is exhausted, which is the round's end."""
    transform_names: list[str] = []
    used: set[str] = set()
    for r in range(n_reps):
        t = select_transform(
            repetition_index=r,
            total_repetitions=n_reps,
            base_durations=skeleton.upper_durations[:frag_schedule[r]],
            scope=scope,
            used_transforms=frozenset(used),
            transforms=transforms,
            tension=episode_tension,
        )
        if t.name in used:
            used.clear()
        transform_names.append(t.name)
        used.add(t.name)
    return tuple(transform_names)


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
    gap_start: int,
    gap_bars: int,
) -> tuple[int, tuple[int, ...], tuple[str, ...], bool]:
    """Whole statements tiling the gap, plus whether a directed free tail is needed.

    n_reps is the number of whole statement-spans that fit (floor, >= 1), so a
    statement is never truncated below the joint-solver's 2-knot floor (the
    sliver-rep crash) -- the sub-span left over is the free tail's, not a padded
    last rep. A modulating sequence is additionally drift-capped: past the cap the
    free tail also takes over (a long one would dive off the instrument). The free
    tail is DIRECTED voice-leading (#0024), never the static grid-pad the
    illegal-stretch assert forbids. When the statements cover the gap exactly / over-
    run it (no tail), the final statement is forced FULL so it reaches or overruns
    the boundary and is R016-truncated (a clip), never grid-padded. Returns
    (n_reps, frag_schedule, transform_schedule, drift_capped)."""
    n_reps: int = max(1, int(available / statement_span))
    if trans_interval != 0:
        n_reps = min(n_reps, EPISODE_DRIFT_CAP_DIATONIC // abs(trans_interval) + 1)
    frag_schedule: tuple[int, ...] = _compute_fragmentation_schedule(
        skeleton=skeleton, repetition_count=n_reps, scope=scope,
        tension=episode_tension,
    )
    transform_schedule: tuple[str, ...] = _build_transform_schedule(
        skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
        scope=scope, episode_tension=episode_tension, transforms=transforms,
    )
    total_planned: Fraction = _compute_total_planned(
        skeleton=skeleton, frag_schedule=frag_schedule,
        transform_schedule=transform_schedule, metre=metre,
    )
    drift_capped: bool = total_planned < available
    if drift_capped:
        logger.info(
            "episode at bar %d: %d-bar gap leaves a remainder past %d whole "
            "statements; the directed free tail fills it",
            gap_start, gap_bars, n_reps,
        )
    elif frag_schedule:
        full_notes: int = len(skeleton.upper_degrees)
        frag_schedule = (*frag_schedule[:-1], full_notes)
        transform_schedule = _build_transform_schedule(
            skeleton=skeleton, frag_schedule=frag_schedule, n_reps=n_reps,
            scope=scope, episode_tension=episode_tension, transforms=transforms,
        )
    return n_reps, frag_schedule, transform_schedule, drift_capped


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
      * a genre with no device schedule keeps the generic ambitus-chosen exchange, on panels only.

    No episode is ever both, because a link is never a panel."""
    if (schedule is not None and schedule.implied_polyphony
            and device == LINK_DEVICE and gap_bars >= COMPOUND_LINK_MIN_BARS):
        return None, None, True
    if device in EXCHANGE_DEVICES and ledger is not None and panel_ordinal is not None:
        owed: int | None = ledger.exchange_for_panel(panel_ordinal=panel_ordinal)
        if owed is not None:
            return owed, n_reps // 2, False
    exchange: int | None = (
        n_reps // 2
        if device in PANEL_DEVICES and n_reps >= 3
        and voice_exchange_viable(skeleton=skeleton, register=register)
        else None
    )
    return None, exchange, False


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
    `schedule` carries the duetto's device knobs (bicinium_genre.md Device B/E); None for every
    other genre."""
    if gap_bars <= 0:
        return None

    # 1. Determine keys
    from_key: str = _key_at_bar(key_journey=key_journey, bar=gap_start)
    to_key: str = _key_at_bar(
        key_journey=key_journey, bar=gap_start + gap_bars - 1,
    )

    # 2. Select skeleton -- by what this gap DOES: the two seams it touches (the statement it
    # answers and the statement it delivers) and, failing both, the walked device. Never its index.
    layout: VoiceLayout = voice_layout.dense(voice_count=voice_count)
    skeleton: PairedSkeleton = skeleton_for(
        device=device, skeletons=skeletons, previous_entry=previous_entry,
        next_entry=next_entry, layout=layout,
    )

    # 3. Transposition interval
    trans_interval: int = transposition_for(
        from_key=from_key, to_key=to_key, bars=gap_bars,
    )

    # 4. Repetition count -- GROW real statements to cover the whole gap; never
    # floor-and-stretch (the former contract that produced the noodling).
    available: Fraction = gap_bars * bl
    statement_span: Fraction = _statement_span(skeleton=skeleton, metre=pair.metre)

    # Episode tension (v1.1 item 3): the arc value at the gap's first bar drives
    # fragmentation acceleration and rhythm-transform density. Computed before the
    # fill so the grow loop reads it.
    tension_idx: int = min(max(gap_start - 1, 0), len(arc.tension_curve) - 1)
    episode_tension: float = arc.tension_curve[tension_idx]

    # 5-6. Fill: whole statements tile the gap; a directed free tail takes any
    # remainder (never a static pad, never a sliver last rep). See _fill_schedule.
    n_reps, frag_schedule, transform_schedule, drift_capped = _fill_schedule(
        skeleton=skeleton, available=available, statement_span=statement_span,
        trans_interval=trans_interval, scope=scope, episode_tension=episode_tension,
        transforms=transforms, metre=pair.metre, gap_start=gap_start,
        gap_bars=gap_bars,
    )

    # 7. Lead of the skeleton's outer pair: the HAND-OFF -- whichever outer voice did not lead
    # the entry this episode answers. For two voices that is {1, 0}; for a three-voice consort
    # {2, 0} (the middle voice is layered, not a skeleton line -- three_voice_texture.md T1b).
    # Both are the layout's OUTER seats, named rather than re-derived as `voice_count - 1`
    # (#0156); the lead may be the LOW voice, so it is never collapsed to the top. The retired
    # `gap_idx % 2` alternation rotated on a position in the gap list, which is exactly the clock
    # L028 forbids -- and a listener cannot hear a gap index.
    lead_voice: int = lead_for_gap(previous_entry=previous_entry, layout=layout)

    # 8. Register and octaves
    register: dict[int, tuple[int, int]] = _compute_register(
        arc=arc, scoring=scoring, total_bars=total_bars,
        voice_count=voice_count, bar=gap_start,
    )
    octaves: dict[int, list[int]] = _compute_octaves(
        skeleton=skeleton, key=from_key, register=register,
        voice_count=voice_count, lead_voice=lead_voice,
    )

    # Follower schedule: mirrors the leader. Kept deliberately (operator ruling 2026-09-15): revisit
    # only if an ear complaint names the episodes, and then measure Bach's follower transforms first.
    follower_schedule: tuple[str, ...] = transform_schedule

    exchange_interval, exchange, compound_episode = _exchange_and_compound(
        schedule=schedule, ledger=ledger, device=device, panel_ordinal=panel_ordinal,
        gap_bars=gap_bars, n_reps=n_reps, skeleton=skeleton, register=register,
    )

    opening_oct: dict[int, int] = {
        v: octaves[v][0] for v in octaves
    }

    return EpisodeSpec(
        start_bar=gap_start,
        bars=gap_bars,
        from_key=from_key,
        to_key=to_key,
        lead_voice=lead_voice,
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
        # Device D (bicinium_genre.md S3.3a): the pseudo-third-voice swell rides the 10th-exchange
        # episode -- double counterpoint at the tenth is what licenses the added third-in-thirds
        # (Fux). Gated to interval==10 (the 12th gives a different, non-3rd doubling) and to the
        # duetto's own knob, so it never fires for another genre or another interval.
        pseudo_third_voice=(
            schedule is not None
            and schedule.pseudo_third_voice
            and exchange_interval == 10
        ),
        implied_polyphony=compound_episode,
        device=device,
        # Drift-capped episodes end in a directed free tail that
        # settles near the final statement's own anchor (the next
        # span re-anchors independently).
        target_pitch_level=(0, 0) if drift_capped else None,
    )
