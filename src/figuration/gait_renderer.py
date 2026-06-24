"""The periodic gait surface — the minuet's tune + accompaniment (M2 Probe 2b).

A singable MELODY (upper voice) over a light supporting bass (lower voice),
in triple time, replacing the prelude's figure-over-bass. This is what turns
a binary form into a minuet: Probe 1 proved the form alone does not read as a
genre (periodic_probe.md), so the genre's identity is built here, on the
surface.

The melody is a *motif-rhythm walk that arches across each phrase*: one
recurring rhythmic cell (the motif — what makes it a tune, not a figure),
placed bar by bar, attacking every strong beat (the dance pulse); its pitch a
stepwise line that takes a chord tone on the strong beats, passes between
them, climbs to a peak near the phrase middle and settles toward the cadence.

The bass is a light dance accompaniment: a chord tone on each strong beat,
chosen CONSONANT below the melody sounding there (so strong beats never clash)
and parallel-clean against it (D013) — the figuration renderer's "bass adapts
to the lead" idea, here with consonance added so the exposed two-part texture
stays clean. It supports; it does not chatter.

Determinism (A005): every pitch is a function of the grid + constants; the
motif rhythm is COMPUTED from the partition engine (rhythm_enum), not drawn
from a predefined table (the #0073 lesson). Reuse over reinvention (A002/A007):
octave placement, chromatic spelling and the parallel test are the figuration
renderer's, called here unchanged.
"""

import logging
from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    GAIT_MELODY_MIN_DURATION,
    GAIT_MELODY_TARGET_MIDI,
    GAIT_MOTIF_COUNT_RANGE,
    GAIT_PEAK_STEPS_CHOICES,
    GAIT_RHYTHM_PLANS,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_MAX_SPACING_SEMITONES,
    PIECE_PERFECT_SEMITONE_CLASSES,
)
from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from figuration.figuration_renderer import (
    _root_degree_in_frame,
    _voice_octave,
    _walk_parallel,
)
from planner.harmonic_planner import slot_at, spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from subject_generator.metre import is_strong_beat_onset
from subject_generator.rhythm_enum import enumerate_rhythm_patterns
from tracer import get_tracer

logger: logging.Logger = logging.getLogger(__name__)

# The melody's reachable span above its register base (the highest arch peak any
# variant can climb to, plus the highest arch step), so _voice_octave keeps the
# whole tune on the keyboard whichever peak height the seed draws.
_MELODY_MAX_OFFSET: int = max(GAIT_PEAK_STEPS_CHOICES) + 4
# Chord-tone diatonic offsets above a bar's root base: root, third, fifth, octave.
_CHORD_OFFSETS: tuple[int, ...] = (0, 2, 4, 7)
# The bass takes only the triad members (no octave-doubling search needed).
_BASS_CHORD_OFFSETS: tuple[int, ...] = (0, 2, 4)
# A tune steps; it does not lurch. The melodic walk never leaps more than this
# many diatonic steps between adjacent notes (a sixth) — singable by construction.
_MELODY_MAX_LEAP: int = 5
# Consonant intervals above the bass (mod 12): octave/unison, minor/major third,
# fifth, minor/major sixth. A fourth (5), a second (1/2), the tritone (6) and a
# seventh (10/11) are dissonant against the bass and refused on strong beats.
# This IS the checker's notion of consonance (#0088, A007/L017): one canonical
# definition in common/constants.py, re-exported here under the renderer-local
# name the gait/ground bass guards read. ground_renderer imports this name.
_CONSONANT_ABOVE_BASS: frozenset[int] = PIECE_CONSONANT_SEMITONE_CLASSES


def _strong_beat_offsets(bar_length: Fraction, metre: tuple[int, int]) -> list[Fraction]:
    """The in-bar offsets of the strong beats (e.g. beats 1 and 3 of a 3/4 bar)."""
    beat_unit: Fraction = Fraction(1, metre[1])
    offs: list[Fraction] = []
    t: Fraction = Fraction(0)
    while t < bar_length:
        if is_strong_beat_onset(onset=t, metre=metre):
            offs.append(t)
        t += beat_unit
    return offs


def _attacks_all_strong_beats(
    pattern: list[Fraction], strong_offsets: list[Fraction],
) -> bool:
    """True if the pattern's onsets include every strong beat — so a chord tone
    is freshly struck on each (no passing tone sustains across a strong beat to
    clash with the bass, R015/D013)."""
    onsets: set[Fraction] = set()
    t: Fraction = Fraction(0)
    for dur in pattern:
        onsets.add(t)
        t += dur
    return all(o in onsets for o in strong_offsets)


def _statement_candidates(
    bar_length: Fraction, metre: tuple[int, int],
) -> list[list[Fraction]]:
    """The statement rhythmic cells (one per phrase bar), COMPUTED from the
    partition engine (not a table — #0073) and ranked by rhythmic variety (most
    asymmetric first, D006). Every candidate ATTACKS every strong beat (the dance
    pulse; a fresh chord tone on each, so no passing tone sustains across a strong
    beat to clash with the bass)."""
    strong: list[Fraction] = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=GAIT_MOTIF_COUNT_RANGE,
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert cands, "no gait motif rhythm attacks every strong beat"
    return sorted(cands, key=lambda p: (-len(set(p)), -p[0], len(p), p))


def _cadence_candidates(
    bar_length: Fraction, metre: tuple[int, int],
) -> list[list[Fraction]]:
    """The settled cadence-bar cells (the bar that hands off to the cadence
    stamp), ranked by how long they rest on the final note. Each attacks every
    strong beat."""
    strong: list[Fraction] = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=(2, GAIT_MOTIF_COUNT_RANGE[0]),
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert cands, "no gait cadence-bar rhythm attacks every strong beat"
    return sorted(cands, key=lambda p: (-p[-1], len(p), p))


def _gait_motif(
    bar_length: Fraction,
    metre: tuple[int, int],
    motif_rank: int = 0,
    cadence_rank: int = 0,
) -> tuple[list[Fraction], list[Fraction]]:
    """The primary statement cell and the cadence cell, each selected from its
    ranked candidates modulo the candidate count. rank 0 is the canonical
    (most-varied / most-settled) cell; a seed-drawn rank picks another legal cell.
    Every choice still attacks every strong beat."""
    stmt: list[list[Fraction]] = _statement_candidates(bar_length, metre)
    cad: list[list[Fraction]] = _cadence_candidates(bar_length, metre)
    return stmt[motif_rank % len(stmt)], cad[cadence_rank % len(cad)]


def _phrase_rhythm(
    bar_length: Fraction,
    metre: tuple[int, int],
    variant: "GaitVariant",
    n_bars: int,
) -> list[list[Fraction]]:
    """The per-bar rhythm of a phrase: not one cell repeated, but a PRIMARY and a
    contrasting SECONDARY statement cell arranged across the bars by the variant's
    seed-drawn rhythm plan (e.g. AABA, ABAB), the last bar always the settled
    cadence cell. This is the rhythmic-architecture variety: the phrase has
    bar-to-bar rhythmic shape, not a single repeated motif — while every bar
    still attacks every strong beat (both cells do), so the bass consonance
    guarantee is untouched. A degenerate plan (or secondary == primary) collapses
    to the single-motif phrase, which stays legal."""
    stmt: list[list[Fraction]] = _statement_candidates(bar_length, metre)
    primary: list[Fraction] = stmt[variant.motif_rank % len(stmt)]
    secondary: list[Fraction] = stmt[variant.secondary_rank % len(stmt)]
    plan: tuple[int, ...] = GAIT_RHYTHM_PLANS[
        variant.rhythm_plan_rank % len(GAIT_RHYTHM_PLANS)
    ]
    cadence_cell: list[Fraction] = _cadence_candidates(bar_length, metre)[
        variant.cadence_rank % len(_cadence_candidates(bar_length, metre))
    ]
    rows: list[list[Fraction]] = []
    for i in range(n_bars):
        if i == n_bars - 1:
            rows.append(cadence_cell)
            continue
        rows.append(secondary if plan[i % len(plan)] else primary)
    return rows


def _arch_offset(i: int, n: int, peak_fraction: Fraction, peak_steps: int) -> int:
    """The phrase arch: diatonic steps the bar-*i* (of *n*) melodic anchor sits
    above the register base — rising to *peak_steps* near *peak_fraction* of the
    phrase, falling back toward the cadence. A tune rises and returns; it does
    not wander. The peak's height and placement are the seed-drawn variant's, so
    the melodic contour varies by seed."""
    if n <= 1:
        return 0
    peak: int = round((n - 1) * peak_fraction)
    if i <= peak:
        frac: Fraction = Fraction(i, peak) if peak > 0 else Fraction(0)
    else:
        frac = Fraction(n - 1 - i, n - 1 - peak)
    return round(peak_steps * frac)


def _nearest_chord_tone(base_pos: int, target_pos: int, pos_midi) -> int:
    """The chord tone (root/3rd/5th/octave, any octave) whose pitch is nearest
    *target_pos*'s pitch — the bar's melodic anchor."""
    cands: set[int] = {
        base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-1, 0, 1)
    }
    target_m: int = pos_midi(target_pos)
    return min(cands, key=lambda p: abs(pos_midi(p) - target_m))


def _first_singable(
    cands: list[int],
    prev: int,
    inst_low: int,
    inst_high: int,
    allow_repeat: bool,
    pos_midi,
) -> int | None:
    """First candidate on the instrument, within a sixth of *prev* (singable),
    and (unless *allow_repeat*) not a re-strike of *prev* (non-stalling)."""
    for c in cands:
        m: int = pos_midi(c)
        if m < inst_low or m > inst_high:
            continue
        if abs(c - prev) > _MELODY_MAX_LEAP:
            continue
        if not allow_repeat and c == prev:
            continue
        return c
    return None


def _walk_melody_pitches(
    onsets: list[Fraction],
    is_strong: list[bool],
    anchor_pos: int,
    next_anchor_midi: int,
    chord_base_pos: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """The tune's pitch for each onset: the bar opens on its anchor chord tone;
    other STRONG onsets take the chord tone nearest a point between here and the
    next anchor; WEAK onsets step toward the next anchor (a passing/neighbour
    tone). Stepwise and non-stalling, leaps capped at a sixth — singable. The
    bass (laid after) is what keeps the vertical consonant and parallel-clean.

    `pos_midi` and `chord_base_pos` are THIS bar's (diatonic to its grid slot's
    local key); `next_anchor_midi` is the next bar's anchor already resolved to a
    MIDI pitch in ITS key, so the aim survives a key change at the bar seam (a
    cadence's dominant prep re-keys the span's final bar — a position cannot be
    interpreted across two keys, but a target pitch can)."""
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = next_anchor_midi
    for k in range(1, n):
        prev: int = positions[-1]
        prev_m: int = pos_midi(prev)
        if is_strong[k]:
            mid_target: float = (prev_m + nxt_m) / 2
            cands: list[int] = sorted(
                {chord_base_pos + o + 7 * oc
                 for o in _CHORD_OFFSETS for oc in (-1, 0, 1)},
                key=lambda p: abs(pos_midi(p) - mid_target),
            )
        else:
            step_target: float = prev_m + (nxt_m - prev_m) / (n - k)
            cands = sorted(
                {prev - 2, prev - 1, prev + 1, prev + 2},
                key=lambda p: abs(pos_midi(p) - step_target),
            )
        chosen: int | None = _first_singable(
            cands=cands, prev=prev, inst_low=inst_low, inst_high=inst_high,
            allow_repeat=False, pos_midi=pos_midi,
        )
        if chosen is None:
            chosen = _first_singable(
                cands=cands, prev=prev, inst_low=inst_low, inst_high=inst_high,
                allow_repeat=True, pos_midi=pos_midi,
            )
        positions.append(chosen if chosen is not None else prev)
    return positions


def _gait_bass_pos(
    prev_pos: int | None,
    prev_bass_midi: int | None,
    prev_mel_midi: int | None,
    mel_midi: int,
    bass_base_pos: int,
    inst_low: int,
    inst_high: int,
    seam_mel_midi: int | None,
    pos_midi,
) -> int:
    """A chord tone (root/3rd/5th, any octave) sounding below *mel_midi*,
    CONSONANT under it (no fourth/tritone/second), within the spacing window,
    forming no parallel perfect with the melody's move (D013), the root
    preferred and the line kept stepwise from the previous bass note.

    At a span seam *seam_mel_midi* names the melody pitch that SOUNDS at the seam
    against this (sustained) bass — the span's first melody note at its open, its
    last at its close (which may be a weak note under the held last bass, not the
    note on this bass's own onset). The bass is then forced imperfect under that
    seam note (no octave/fifth), so neither span seam can complete a parallel
    perfect into the abutting cadence stamp. None off the seam. Falls back to the
    nearest consonant tone if the stepwise/parallel preferences cannot all be
    met."""
    target: int = prev_bass_midi if prev_bass_midi is not None else FIGURATION_LOWER_TARGET_MIDI
    legal: list[tuple[int, int, int]] = []  # (pos, midi, interval_class)
    for o in _BASS_CHORD_OFFSETS:
        for oc in range(-3, 3):
            pos: int = bass_base_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= mel_midi:
                continue
            iv: int = (mel_midi - m) % 12
            if iv not in _CONSONANT_ABOVE_BASS:
                continue
            if seam_mel_midi is not None:
                # Imperfect AND consonant under the pitch sounding at the seam,
                # so the seam vertical cannot be one end of a parallel perfect.
                if m >= seam_mel_midi:
                    continue
                seam_iv: int = (seam_mel_midi - m) % 12
                if seam_iv in PIECE_PERFECT_SEMITONE_CLASSES or seam_iv not in _CONSONANT_ABOVE_BASS:
                    continue
            if (
                prev_pos is not None and prev_bass_midi is not None
                and prev_mel_midi is not None
                and _walk_parallel(prev_bass_midi, prev_mel_midi, m, mel_midi)
            ):
                continue
            legal.append((pos, m, o))
    assert legal or prev_pos is not None, (
        f"no consonant bass tone fits below melody {mel_midi} in "
        f"[{inst_low}, {inst_high}]"
    )
    if not legal:
        # Last resort: nearest consonant tone, ignoring the parallel/imperfect
        # preferences (the checker will log the rare residue rather than crash).
        for o in _BASS_CHORD_OFFSETS:
            for oc in range(-3, 3):
                pos = bass_base_pos + o + 7 * oc
                m = pos_midi(pos)
                if inst_low <= m < mel_midi and (mel_midi - m) % 12 in _CONSONANT_ABOVE_BASS:
                    legal.append((pos, m, o))
        assert legal, f"no consonant bass tone below melody {mel_midi} at all"
    # Prefer the root, then the nearest to the previous bass (stepwise), then
    # an imperfect interval (richer than a bare octave/fifth).
    return min(
        legal,
        key=lambda t: (
            0 if t[2] == 0 else 1,
            abs(t[1] - target),
            0 if (mel_midi - t[1]) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES else 1,
        ),
    )[0]


def render_gait(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """Render one gait span (a phrase run of non-cadence bars) to Notes: a
    singable melody over a light, consonant bass. See the module docstring."""
    mel_voice: int = spec.lead_voice
    bass_voice: int = 1 - mel_voice
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[bass_voice]
    variant: GaitVariant | None = spec.gait_variant
    assert variant is not None, (
        "render_gait needs a GaitVariant on the spec; the periodic model draws "
        "it in build_sections (A005). A None variant means a non-periodic span "
        "reached the gait renderer."
    )

    def key_pos_midi(local_key: str):
        """A pos->midi mapper for *local_key*'s diatonic scale."""
        rpc, md = parse_key(key=local_key)
        sc: tuple[int, ...] = MAJOR_SCALE_ST if md == "major" else MINOR_SCALE_ST
        return lambda pos: diatonic_pos_to_midi(pos=pos, root_pc=rpc, scale=sc)

    strong_offsets: list[Fraction] = _strong_beat_offsets(
        bar_length=bar_length, metre=metre,
    )
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)
    # The phrase's per-bar rhythm: primary/secondary cells arranged by the
    # variant's rhythm plan, last bar the cadence cell (rhythmic-architecture
    # variety). One cell per bar; every cell attacks every strong beat.
    phrase: list[list[Fraction]] = _phrase_rhythm(
        bar_length=bar_length, metre=metre, variant=variant, n_bars=n,
    )

    # Per-bar harmonic frame: each bar is diatonic to ITS grid slot's local key,
    # NOT the span's nominal from_key. A cadence's dominant prep re-keys the
    # span's final bar(s) (the grid tonicises the dominant a bar before the
    # stamp); the melody and bass must follow the grid there, or they sound the
    # span key's degree where the grid wants the tonicised key's (e.g. F-natural
    # under a tonicised G dominant, flagged unwarranted_chromatic). D013/D008:
    # the grid is the harmonic authority and the generator honours it at source.
    bar_pm: list = []
    mel_base: list[int] = []
    bass_base: list[int] = []
    for bar in bars:
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        local_key: str = slot.local_key
        root_degree: int = _root_degree_in_frame(slot=slot, frame_key=local_key)
        mel_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=local_key,
            target_midi=GAIT_MELODY_TARGET_MIDI, max_offset=_MELODY_MAX_OFFSET,
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
        )
        bass_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=local_key,
            target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
        )
        bar_pm.append(key_pos_midi(local_key))
        mel_base.append(mel_oct * 7 + (root_degree - 1))
        bass_base.append(bass_oct * 7 + (root_degree - 1))

    # Per-bar melodic anchor (chord tone on the phrase arch), as both a position
    # (in its bar's key) and a resolved MIDI pitch, so the next bar's walk can
    # aim at it across a key seam.
    anchor_pos: list[int] = []
    anchor_midi: list[int] = []
    for i in range(n):
        ap: int = _nearest_chord_tone(
            base_pos=mel_base[i],
            target_pos=mel_base[i] + _arch_offset(
                i=i, n=n,
                peak_fraction=variant.peak_fraction,
                peak_steps=variant.peak_steps,
            ),
            pos_midi=bar_pm[i],
        )
        anchor_pos.append(ap)
        anchor_midi.append(bar_pm[i](ap))

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: [], bass_voice: [],
    }
    prev_bass_pos: int | None = None
    prev_bass_midi: int | None = None

    def mel_just_before(when: Fraction) -> int | None:
        """The melody pitch sounding just before *when* — the last note that
        attacks strictly earlier. This is the melody at the previous common-offset
        vertical against the held previous bass: the parallel check must use IT,
        not the melody at the previous bass's own onset, because a weak melody
        note can move under the sustained bass between two bass attacks (the case
        a strong-beat-only guard misses once bars carry different rhythmic cells)."""
        last: int | None = None
        for o, _d, midi, _g in raw[mel_voice]:
            if o < when:
                last = midi
            else:
                break
        return last

    for i, bar in enumerate(bars):
        bar_start = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        pos_midi = bar_pm[i]

        # --- Melody: this bar's cell from the phrase rhythm plan. ---
        durs: list[Fraction] = phrase[i]
        onsets: list[Fraction] = []
        t: Fraction = bar_start
        for d in durs:
            onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_strong_beat_onset(onset=o, metre=metre) for o in onsets
        ]
        next_anchor_m: int = anchor_midi[i + 1] if i + 1 < n else anchor_midi[i]
        mel_positions: list[int] = _walk_melody_pitches(
            onsets=onsets, is_strong=is_strong, anchor_pos=anchor_pos[i],
            next_anchor_midi=next_anchor_m, chord_base_pos=mel_base[i],
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
            pos_midi=pos_midi,
        )
        for onset, dur, mp in zip(onsets, durs, mel_positions):
            raw[mel_voice].append((onset, dur, pos_midi(mp), (mp % 7) + 1))
        mel_bar: list[tuple[Fraction, Fraction, int, int]] = raw[mel_voice][-len(durs):]

        def mel_at(when: Fraction, _mb=mel_bar) -> int:
            cur: int = _mb[0][2]
            for onset, _d, midi, _g in _mb:
                if onset > when:
                    break
                cur = midi
            return cur

        # --- Bass: a chord tone on each strong beat, consonant below the melody
        # there, stepwise and parallel-clean. Held to the next strong beat. ---
        bass_onsets: list[Fraction] = [bar_start + o for o in strong_offsets]
        for j, onset in enumerate(bass_onsets):
            end: Fraction = (
                bass_onsets[j + 1] if j + 1 < len(bass_onsets) else bar_end
            )
            mel_now: int = mel_at(onset)
            # Force the bass imperfect at BOTH span seams so neither can complete
            # a parallel perfect into the abutting cadence stamp: the span's first
            # vertical (the cadence->span seam, against the first melody note) and
            # its last (the span->cadence seam, against the LAST melody note —
            # which sounds over this held last bass and may be a weak note past
            # this beat's onset, the case a strong-beat-only guard misses).
            # Mirrors the cross-rep PairBoundary; #0058's seam-veto idea at source.
            seam_mel: int | None = None
            if i == 0 and j == 0:
                seam_mel = mel_now
            elif i == n - 1 and j == len(bass_onsets) - 1:
                seam_mel = mel_bar[-1][2]
            bpos: int = _gait_bass_pos(
                prev_pos=prev_bass_pos, prev_bass_midi=prev_bass_midi,
                prev_mel_midi=mel_just_before(onset), mel_midi=mel_now,
                bass_base_pos=bass_base[i],
                inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
                seam_mel_midi=seam_mel,
                pos_midi=pos_midi,
            )
            raw[bass_voice].append(
                (onset, end - onset, pos_midi(bpos), (bpos % 7) + 1),
            )
            prev_bass_pos = bpos
            prev_bass_midi = pos_midi(bpos)

    get_tracer().trace_decision(
        f"L2g Gait bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: melody (v{mel_voice}) over light bass (v{bass_voice}) "
        f"[variant motif={variant.motif_rank} cad={variant.cadence_rank} "
        f"peak={variant.peak_fraction}@{variant.peak_steps}]"
    )

    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = sorted(
        raw.items(),
    )
    for _v, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, m, _g in items], [o for o, _d, _m, _g in items])
            for _v, items in ordered
        ],
        grid=harmonic_grid,
    )
    notes: list[Note] = []
    for (voice, items), pitches in zip(ordered, spelled):
        for (onset, dur, _nat, degree), pitch in zip(items, pitches):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur, voice=voice,
                degree=degree,
            ))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
