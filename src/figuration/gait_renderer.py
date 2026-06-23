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
    GAIT_MELODY_ARCH_PEAK_STEPS,
    GAIT_MELODY_MIN_DURATION,
    GAIT_MELODY_PEAK_FRACTION,
    GAIT_MELODY_TARGET_MIDI,
    GAIT_MOTIF_COUNT_RANGE,
    PIECE_MAX_SPACING_SEMITONES,
)
from common.domain import (
    FigurationSpec,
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

# The melody's reachable span above its register base (the peak chord tone plus
# the highest arch step), so _voice_octave keeps the whole tune on the keyboard.
_MELODY_MAX_OFFSET: int = GAIT_MELODY_ARCH_PEAK_STEPS + 4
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
_CONSONANT_ABOVE_BASS: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})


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


def _gait_motif(
    bar_length: Fraction, metre: tuple[int, int],
) -> tuple[list[Fraction], list[Fraction]]:
    """The two recurring rhythmic cells of the tune, COMPUTED from the partition
    engine (not a table — #0073): a *statement* cell (every phrase bar) and a
    settled *cadence* cell (the bar that hands off to the cadence stamp). Both
    must ATTACK every strong beat (the dance pulse; a fresh chord tone on each).
    Among those, the statement is the most rhythmically varied (an asymmetric
    motif, D006); the cadence cell rests longest on its final note."""
    strong: list[Fraction] = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    statement_cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=GAIT_MOTIF_COUNT_RANGE,
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert statement_cands, "no gait motif rhythm attacks every strong beat"
    statement: list[Fraction] = sorted(
        statement_cands,
        key=lambda p: (-len(set(p)), -p[0], len(p), p),
    )[0]
    cadence_cands: list[list[Fraction]] = [
        p for p in enumerate_rhythm_patterns(
            zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
            zone="fortspinnung", bl=bar_length,
            note_count_range=(2, GAIT_MOTIF_COUNT_RANGE[0]),
            min_duration=GAIT_MELODY_MIN_DURATION,
            max_orderings=None, filter_duration_runs=True,
        )
        if _attacks_all_strong_beats(p, strong)
    ]
    assert cadence_cands, "no gait cadence-bar rhythm attacks every strong beat"
    cadence: list[Fraction] = sorted(
        cadence_cands,
        key=lambda p: (-p[-1], len(p), p),
    )[0]
    return statement, cadence


def _arch_offset(i: int, n: int) -> int:
    """The phrase arch: diatonic steps the bar-*i* (of *n*) melodic anchor sits
    above the register base — rising to GAIT_MELODY_ARCH_PEAK_STEPS near the
    phrase's peak fraction, falling back toward the cadence. A tune rises and
    returns; it does not wander."""
    if n <= 1:
        return 0
    peak: int = round((n - 1) * GAIT_MELODY_PEAK_FRACTION)
    if i <= peak:
        frac: Fraction = Fraction(i, peak) if peak > 0 else Fraction(0)
    else:
        frac = Fraction(n - 1 - i, n - 1 - peak)
    return round(GAIT_MELODY_ARCH_PEAK_STEPS * frac)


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
    next_anchor_pos: int,
    chord_base_pos: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> list[int]:
    """The tune's pitch for each onset: the bar opens on its anchor chord tone;
    other STRONG onsets take the chord tone nearest a point between here and the
    next anchor; WEAK onsets step toward the next anchor (a passing/neighbour
    tone). Stepwise and non-stalling, leaps capped at a sixth — singable. The
    bass (laid after) is what keeps the vertical consonant and parallel-clean."""
    positions: list[int] = [anchor_pos]
    n: int = len(onsets)
    nxt_m: int = pos_midi(next_anchor_pos)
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
    want_imperfect: bool,
    pos_midi,
) -> int:
    """A chord tone (root/3rd/5th, any octave) sounding below *mel_midi*,
    CONSONANT under it (no fourth/tritone/second), within the spacing window,
    forming no parallel perfect with the melody's move (D013), the root
    preferred and the line kept stepwise from the previous bass note. On a span
    open *want_imperfect* additionally bars an octave/fifth so the cadence->span
    seam cannot be a parallel perfect. Falls back to the nearest consonant tone
    if the stepwise/parallel preferences cannot all be met."""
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
            if want_imperfect and iv in (0, 7):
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
            0 if (mel_midi - t[1]) % 12 not in (0, 7) else 1,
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
    frame_key: str = spec.from_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[bass_voice]

    def pos_midi(pos: int) -> int:
        return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)

    statement, cadence_cell = _gait_motif(bar_length=bar_length, metre=metre)
    strong_offsets: list[Fraction] = _strong_beat_offsets(
        bar_length=bar_length, metre=metre,
    )
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)

    def bases(bar: int) -> tuple[HarmonicSlot, int, int]:
        """The bar's slot and the melody/bass register base positions
        (octave * 7 + root degree - 1), each octave near its register target."""
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        root_degree: int = _root_degree_in_frame(slot=slot, frame_key=frame_key)
        mel_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=GAIT_MELODY_TARGET_MIDI, max_offset=_MELODY_MAX_OFFSET,
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
        )
        bass_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
        )
        return (
            slot,
            mel_oct * 7 + (root_degree - 1),
            bass_oct * 7 + (root_degree - 1),
        )

    # Per-bar melodic anchor (chord tone on the phrase arch), precomputed so
    # each bar's walk can aim at the next bar's anchor.
    anchors: list[int] = []
    for i, bar in enumerate(bars):
        _slot, mel_base_pos, _bb = bases(bar)
        anchors.append(
            _nearest_chord_tone(
                base_pos=mel_base_pos,
                target_pos=mel_base_pos + _arch_offset(i=i, n=n),
                pos_midi=pos_midi,
            )
        )

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: [], bass_voice: [],
    }
    prev_bass_pos: int | None = None
    prev_bass_midi: int | None = None
    prev_mel_midi: int | None = None

    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        _slot, mel_base_pos, bass_base_pos = bases(bar)

        # --- Melody: the motif (cadence cell on the span's last bar). ---
        durs: list[Fraction] = cadence_cell if i == n - 1 else statement
        onsets: list[Fraction] = []
        t: Fraction = bar_start
        for d in durs:
            onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_strong_beat_onset(onset=o, metre=metre) for o in onsets
        ]
        next_anchor: int = anchors[i + 1] if i + 1 < n else anchors[i]
        mel_positions: list[int] = _walk_melody_pitches(
            onsets=onsets, is_strong=is_strong, anchor_pos=anchors[i],
            next_anchor_pos=next_anchor, chord_base_pos=mel_base_pos,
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
            bpos: int = _gait_bass_pos(
                prev_pos=prev_bass_pos, prev_bass_midi=prev_bass_midi,
                prev_mel_midi=prev_mel_midi, mel_midi=mel_now,
                bass_base_pos=bass_base_pos,
                inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
                want_imperfect=(i == 0 and j == 0),
                pos_midi=pos_midi,
            )
            raw[bass_voice].append(
                (onset, end - onset, pos_midi(bpos), (bpos % 7) + 1),
            )
            prev_bass_pos = bpos
            prev_bass_midi = pos_midi(bpos)
            prev_mel_midi = mel_now

    get_tracer().trace_decision(
        f"L2g Gait bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: melody (v{mel_voice}) over light bass (v{bass_voice})"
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
