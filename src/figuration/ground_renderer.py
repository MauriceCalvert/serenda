"""The variation/ground surface — the chaconne's ground + variations (M3).

genre_pluralism.md §4/§9: the variation/ground model is the most engine-native
of the five — a ground IS exactly what Sérenda's harmonic grid already is, a
fixed harmonic substrate the surface is written over. This renderer realises
one cycle of that substrate:

  - The BASS states the GROUND: the chord root of each ground bar, one note,
    held the full bar, in a low fixed register. It is a pure function of the
    ground degree + key, so it is bit-identical every cycle — the recurring
    substrate the ear latches onto (a passacaglia's ground bass).
  - The MELODY is the VARIATION: a freshly composed singable line whose note
    budget per bar rises with the cycle index (the chaconne's terraced
    animation — sparse statement to running surface). Its pitches are chord
    tones on the strong beats (consonant over the held root) with stepwise
    passing tones between, arching across the cycle.

Recurrence is of the substrate, not of notes (GP-4): every cycle is freshly
composed, so this is composition, not an A004 repeat. Determinism (A005): the
density is COMPUTED from the cycle index (D005), not tabled; every pitch is a
function of the grid + constants. Reuse over reinvention (A002/A007): the
melodic walk, the phrase arch, octave placement, the parallel test and
chromatic spelling are the gait/figuration renderers', called here unchanged —
only the bass discipline (fixed ground, not adaptive) and the per-cycle density
are new.
"""

import logging
from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    GAIT_MELODY_TARGET_MIDI,
    GROUND_DEGREES,
    GROUND_MELODY_ARCH_PEAK_STEPS,
    GROUND_MELODY_MIN_DURATION,
    GROUND_MELODY_PEAK_FRACTION,
    GROUND_VARIATION_DENSITY_RANGE,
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
from figuration.gait_renderer import (
    _BASS_CHORD_OFFSETS,
    _CHORD_OFFSETS,
    _CONSONANT_ABOVE_BASS,
    _MELODY_MAX_OFFSET,
    _arch_offset,
    _attacks_all_strong_beats,
    _nearest_chord_tone,
    _strong_beat_offsets,
    _walk_melody_pitches,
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


def density_for_cycle(cycle_index: int, n_cycles: int) -> int:
    """The upper voice's note budget per bar for cycle *cycle_index* of
    *n_cycles* — a linear climb across GROUND_VARIATION_DENSITY_RANGE (the
    chaconne's cumulative animation, COMPUTED from position, not tabled; D005).
    The first cycle states the ground sparsely; the last drives a running
    surface into the final cadence."""
    assert n_cycles >= 1, f"n_cycles must be >= 1, got {n_cycles}"
    assert 0 <= cycle_index < n_cycles, (
        f"cycle_index {cycle_index} outside [0, {n_cycles})"
    )
    lo, hi = GROUND_VARIATION_DENSITY_RANGE
    if n_cycles == 1:
        return lo
    return lo + round((hi - lo) * cycle_index / (n_cycles - 1))


def _variation_rhythm(
    bar_length: Fraction, metre: tuple[int, int], count: int,
    strong_offsets: list[Fraction],
) -> list[Fraction]:
    """A per-bar rhythm of about *count* notes that ATTACKS every strong beat
    (so a fresh chord tone sounds on each, keeping the vertical over the held
    ground bass consonant — the gait discipline). COMPUTED from the partition
    engine (#0073), never tabled. The densest count that still attacks every
    strong beat wins; among those, the most rhythmically varied (D006). Steps
    down toward the minimum if a count admits no strong-attacking pattern, so
    every cycle yields a legal bar by construction."""
    floor: int = GROUND_VARIATION_DENSITY_RANGE[0]
    for c in range(count, floor - 1, -1):
        cands: list[list[Fraction]] = [
            p for p in enumerate_rhythm_patterns(
                zone_duration=bar_length, metre=metre, zone_onset=Fraction(0),
                zone="fortspinnung", bl=bar_length,
                note_count_range=(c, c),
                min_duration=GROUND_MELODY_MIN_DURATION,
                max_orderings=None, filter_duration_runs=True,
            )
            if _attacks_all_strong_beats(p, strong_offsets)
        ]
        if cands:
            return sorted(
                cands, key=lambda p: (-len(set(p)), -p[0], len(p), p),
            )[0]
    raise AssertionError(
        f"no ground variation rhythm of {floor}..{count} notes attacks every "
        f"strong beat {strong_offsets} of a {metre} bar"
    )


def _ground_anchor(
    base_pos: int,
    target_pos: int,
    prev_bass_midi: int | None,
    prev_mel_midi: int | None,
    this_bass_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> int:
    """The bar's opening melodic anchor: the chord tone nearest the phrase-arch
    target that sounds ABOVE the fixed ground bass and completes no parallel
    perfect across the bar seam (the previous bar's LAST melody note moving into
    this anchor while the ground bass steps prev_bass -> this_bass, D013). The
    ground is sacred — it must recur bit-identically — so where a parallel
    looms the MELODY yields, not the bass: the inverse of the gait, whose bass
    adapts to the melody. Within a bar the bass is held, so no parallel can
    arise there; only the bar boundary, where the ground moves, needs guarding."""
    cands: list[int] = sorted(
        {base_pos + o + 7 * oc for o in _CHORD_OFFSETS for oc in (-1, 0, 1)},
        key=lambda p: abs(pos_midi(p) - pos_midi(target_pos)),
    )
    above: list[int] = [
        c for c in cands
        if inst_low <= pos_midi(c) <= inst_high and pos_midi(c) > this_bass_midi
    ]
    pool: list[int] = above if above else cands
    if prev_bass_midi is not None and prev_mel_midi is not None:
        for c in pool:
            if not _walk_parallel(
                prev_bass_midi, prev_mel_midi, this_bass_midi, pos_midi(c),
            ):
                return c
    return pool[0]


def _bass_surprise_bars(
    cycle_index: int, n_cycles: int, cycle_len: int,
) -> frozenset[int]:
    """The (0-based) bars of this cycle whose ground bass takes an occasional
    'walk' — the seasoning that livens a passacaglia's otherwise static tread
    (operator steer, 2026-06-23). Sparse and COMPUTED (D005/A005), not every
    cycle: the first two cycles state the plain ground so the ear learns it,
    then every other FULL cycle decorates ONE bar, rotating which root-move it
    walks so the surprise itself varies. The short closing cycle (handed to the
    cadence) and the final bar of any cycle (a cross-cycle seam) are left plain."""
    if cycle_len < len(GROUND_DEGREES):
        return frozenset()
    if cycle_index < 2 or cycle_index % 2 != 0:
        return frozenset()
    return frozenset({(cycle_index // 2) % (cycle_len - 1)})


def _bass_walk_tone(
    bar_start: Fraction,
    bar_length: Fraction,
    strong_offsets: list[Fraction],
    root_pos: int,
    root_midi: int,
    next_root_midi: int,
    mel_at,
    inst_low: int,
    inst_high: int,
    pos_midi,
) -> tuple[int, int] | None:
    """A chord tone struck on the bar's SECOND strong beat that walks the ground
    toward the next bar's root — the occasional bass surprise. It must be a real
    move (not the held root again), sound below and consonant under the melody
    there, and complete no parallel perfect on either side of the beat (into it
    from the downbeat, and out of it to the next root — D013). Returns
    (position, midi) or None, in which case the bar keeps its plain held root —
    so the surprise can never introduce a fault (it is prevention at source,
    D008, with a clean fallback)."""
    beat3: Fraction = bar_start + strong_offsets[1]
    mel1: int = mel_at(bar_start)
    mel3: int = mel_at(beat3)
    mel_next: int = mel_at(bar_start + bar_length)
    legal: list[tuple[int, int]] = []
    for o in _BASS_CHORD_OFFSETS:
        for oc in range(-2, 3):
            pos: int = root_pos + o + 7 * oc
            m: int = pos_midi(pos)
            if m < inst_low or m > inst_high or m >= mel3 or m == root_midi:
                continue
            if (mel3 - m) % 12 not in _CONSONANT_ABOVE_BASS:
                continue
            if _walk_parallel(root_midi, mel1, m, mel3):
                continue
            if _walk_parallel(m, mel3, next_root_midi, mel_next):
                continue
            legal.append((pos, m))
    if not legal:
        return None
    # Prefer the tone that walks NEAREST the next root (a connecting step), then
    # the lower one (a bass leans down toward its goal).
    return min(legal, key=lambda t: (abs(t[1] - next_root_midi), t[1]))


def render_variation(
    spec: FigurationSpec,
    cycle_index: int,
    n_cycles: int,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: tuple[int, int] | None = None,
) -> list[Note]:
    """Render one cycle of the ground (a FigurationSpec spanning the ground's
    bars) to Notes: the fixed ground bass under a variation melody whose density
    follows the cycle index. See the module docstring.

    *prev_seam* is the previous cycle's closing (bass_midi, melody_midi); it
    lets the first bar's anchor stay parallel-clean across the cycle boundary,
    which matters where the dominant-prep override moves the ground under that
    seam (the final cycle's lead-in to the cadence)."""
    mel_voice: int = spec.lead_voice
    bass_voice: int = 1 - mel_voice
    frame_key: str = spec.from_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    mel_inst = scoring.assignments[mel_voice]
    bass_inst = scoring.assignments[bass_voice]

    def pos_midi(pos: int) -> int:
        return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)

    strong_offsets: list[Fraction] = _strong_beat_offsets(
        bar_length=bar_length, metre=metre,
    )
    durs: list[Fraction] = _variation_rhythm(
        bar_length=bar_length, metre=metre,
        count=density_for_cycle(cycle_index=cycle_index, n_cycles=n_cycles),
        strong_offsets=strong_offsets,
    )
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)

    def bases(bar: int) -> tuple[HarmonicSlot, int, int]:
        """The bar's slot and the melody/bass register base positions
        (octave * 7 + root degree - 1). The bass takes its low register target;
        the melody hovers near its own target but is CAPPED so its reachable
        top stays within the spacing ceiling above the bar's bass (the fixed
        ground cannot rise to meet a high melody, so the melody is what keeps
        the two-voice spacing legal — PIECE_MAX_SPACING_SEMITONES, D-spacing)."""
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        root_degree: int = _root_degree_in_frame(slot=slot, frame_key=frame_key)
        bass_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
            inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
        )
        bass_base: int = bass_oct * 7 + (root_degree - 1)
        mel_ceiling: int = min(
            mel_inst.sounding_high,
            pos_midi(bass_base) + PIECE_MAX_SPACING_SEMITONES,
        )
        mel_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=GAIT_MELODY_TARGET_MIDI, max_offset=_MELODY_MAX_OFFSET,
            inst_low=mel_inst.sounding_low, inst_high=mel_ceiling,
        )
        return (slot, mel_oct * 7 + (root_degree - 1), bass_base)

    # The fixed ground bass: the chord root of each bar, low register. A pure
    # function of the ground degree + key, so it is identical every cycle.
    bass_positions: list[int] = []
    bass_midis: list[int] = []
    for bar in bars:
        _slot, _mb, bass_base = bases(bar)
        bass_positions.append(bass_base)
        bass_midis.append(pos_midi(bass_base))

    # Provisional per-bar anchors (the arch chord tone nearest the target),
    # used only as AIMING points for the stepwise walk. The bar actually opens
    # on a parallel-safe anchor chosen below; this provisional set lets the
    # walk aim at the next bar's arch height without a forward dependency.
    aim: list[int] = []
    for i, bar in enumerate(bars):
        _slot, mel_base, _bb = bases(bar)
        aim.append(_nearest_chord_tone(
            base_pos=mel_base, target_pos=mel_base + _arch_offset(
                i=i, n=n, peak_fraction=GROUND_MELODY_PEAK_FRACTION,
                peak_steps=GROUND_MELODY_ARCH_PEAK_STEPS,
            ),
            pos_midi=pos_midi,
        ))

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: [], bass_voice: [],
    }

    # --- Melody pass: open each bar on a seam-safe anchor, then walk at this
    # cycle's density. The melody is computed FIRST so the occasional bass
    # surprise below can be checked against the actual sounding line. ---
    seam_bass_midi: int | None = prev_seam[0] if prev_seam is not None else None
    prev_mel_midi: int | None = prev_seam[1] if prev_seam is not None else None
    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
        _slot, mel_base, _bb = bases(bar)
        anchor: int = _ground_anchor(
            base_pos=mel_base, target_pos=mel_base + _arch_offset(
                i=i, n=n, peak_fraction=GROUND_MELODY_PEAK_FRACTION,
                peak_steps=GROUND_MELODY_ARCH_PEAK_STEPS,
            ),
            prev_bass_midi=(bass_midis[i - 1] if i > 0 else seam_bass_midi),
            prev_mel_midi=prev_mel_midi,
            this_bass_midi=bass_midis[i],
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
            pos_midi=pos_midi,
        )
        onsets: list[Fraction] = []
        t: Fraction = bar_start
        for d in durs:
            onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_strong_beat_onset(onset=o, metre=metre) for o in onsets
        ]
        next_anchor: int = aim[i + 1] if i + 1 < n else aim[i]
        mel_positions: list[int] = _walk_melody_pitches(
            onsets=onsets, is_strong=is_strong, anchor_pos=anchor,
            next_anchor_midi=pos_midi(next_anchor), chord_base_pos=mel_base,
            inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
            pos_midi=pos_midi,
        )
        for onset, dur, mp in zip(onsets, durs, mel_positions):
            raw[mel_voice].append((onset, dur, pos_midi(mp), (mp % 7) + 1))
        prev_mel_midi = pos_midi(mel_positions[-1])

    # The melody pitch sounding at any offset (natural midi, pre-spelling) — the
    # context the bass-walk check reads.
    flat_mel: list[tuple[Fraction, int]] = sorted(
        (o, m) for o, _d, m, _g in raw[mel_voice]
    )

    def mel_at(when: Fraction) -> int:
        cur: int = flat_mel[0][1]
        for onset, midi in flat_mel:
            if onset > when:
                break
            cur = midi
        return cur

    # --- Bass pass: the fixed ground, struck once and held the full bar — with
    # an occasional checked 'walk' on a later cycle (the surprise that adds
    # life). The downbeat is always the ground root, so the harmony and the
    # recurrence stay intact; the walk only fills the bar's second half. ---
    surprise: frozenset[int] = _bass_surprise_bars(
        cycle_index=cycle_index, n_cycles=n_cycles, cycle_len=n,
    )
    for i, bar in enumerate(bars):
        bar_start = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        root_midi: int = bass_midis[i]
        root_pos: int = bass_positions[i]
        root_deg: int = (root_pos % 7) + 1
        walk: tuple[int, int] | None = None
        if i in surprise and i + 1 < n:
            walk = _bass_walk_tone(
                bar_start=bar_start, bar_length=bar_length,
                strong_offsets=strong_offsets, root_pos=root_pos,
                root_midi=root_midi, next_root_midi=bass_midis[i + 1],
                mel_at=mel_at, inst_low=bass_inst.sounding_low,
                inst_high=bass_inst.sounding_high, pos_midi=pos_midi,
            )
        if walk is None:
            raw[bass_voice].append(
                (bar_start, bar_end - bar_start, root_midi, root_deg),
            )
            continue
        split: Fraction = bar_start + strong_offsets[1]
        walk_pos, walk_midi = walk
        raw[bass_voice].append((bar_start, split - bar_start, root_midi, root_deg))
        raw[bass_voice].append(
            (split, bar_end - split, walk_midi, (walk_pos % 7) + 1),
        )

    get_tracer().trace_decision(
        f"L2v Variation cycle {cycle_index + 1}/{n_cycles} bars "
        f"{spec.start_bar}-{spec.start_bar + spec.bars - 1} in {frame_key}: "
        f"ground bass (v{bass_voice}) under {len(durs)}-note variation "
        f"(v{mel_voice})"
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
