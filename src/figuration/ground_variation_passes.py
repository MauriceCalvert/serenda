"""The variation/ground render passes -- the per-bar register bases, the fixed
ground-bass positions, the provisional arch aim anchors, and the melody/bass
note passes that build one cycle's raw voices.

These were the body of ground_renderer.render_variation, carved into cohesive
per-pass functions (M008). Each is a pure function of the values render_variation
computes once (the bars, the register targets, the pos->midi mapper, this
cycle's rhythm); none mutates a caller local -- every pass RETURNS its voice's
raw notes, and render_variation assembles them. The passes call the shared
figuration-family primitives (register skeleton, gait walk, arch, chord tone)
and the ground's own bass-discipline helpers (ground_bass_walk) unchanged.
"""

from fractions import Fraction

from common.constants import (
    FIGURATION_LOWER_TARGET_MIDI,
    GAIT_MELODY_TARGET_MIDI,
    GROUND_MELODY_ARCH_PEAK_STEPS,
    GROUND_MELODY_PEAK_FRACTION,
    PIECE_MAX_SPACING_SEMITONES,
)
from common.domain import HarmonicGrid, HarmonicSlot, Instrument
from figuration.gait_renderer import (
    _MELODY_MAX_OFFSET,
    _arch_offset,
    _nearest_chord_tone,
    _walk_melody_pitches,
)
from figuration._skeleton import PosMidi, voice_base_pos
from figuration.ground_bass_walk import (
    _bass_surprise_bars,
    _bass_walk_tone,
    _ground_anchor,
    _seam_safe_close,
)
from theory.grid_harmony import slot_at
from theory.metre import is_strong_beat_onset


def _bar_bases(
    bar: int,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mel_inst: Instrument,
    bass_inst: Instrument,
    pos_midi: PosMidi,
) -> tuple[HarmonicSlot, int, int]:
    """The bar's slot and the melody/bass register base positions
    (octave * 7 + root degree - 1). The bass takes its low register target;
    the melody hovers near its own target but is CAPPED so its reachable
    top stays within the spacing ceiling above the bar's bass (the fixed
    ground cannot rise to meet a high melody, so the melody is what keeps
    the two-voice spacing legal -- PIECE_MAX_SPACING_SEMITONES, D-spacing)."""
    bar_start: Fraction = (bar - 1) * bar_length
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
    bass_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key,
        target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
        inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
    )
    # The fixed ground cannot rise to meet a high melody, so the MELODY's
    # octave is capped to hold the two-voice spacing: its instrument-high is
    # lowered to the spacing ceiling above this bar's bass. The cap is the
    # caller's (this renderer's) decision; voice_base_pos just honours it.
    mel_ceiling: int = min(
        mel_inst.sounding_high,
        pos_midi(bass_base) + PIECE_MAX_SPACING_SEMITONES,
    )
    mel_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key,
        target_midi=GAIT_MELODY_TARGET_MIDI, max_offset=_MELODY_MAX_OFFSET,
        inst_low=mel_inst.sounding_low, inst_high=mel_ceiling,
    )
    return (slot, mel_base, bass_base)


def _ground_bass_positions(
    bars: list[int],
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mel_inst: Instrument,
    bass_inst: Instrument,
    pos_midi: PosMidi,
) -> tuple[list[int], list[int]]:
    """The fixed ground bass: the chord root of each bar, low register. A pure
    function of the ground degree + key, so it is identical every cycle. Returns
    the per-bar (positions, midis)."""
    bass_positions: list[int] = []
    bass_midis: list[int] = []
    for bar in bars:
        _slot, _mb, bass_base = _bar_bases(
            bar=bar, bar_length=bar_length, harmonic_grid=harmonic_grid,
            frame_key=frame_key, mel_inst=mel_inst, bass_inst=bass_inst,
            pos_midi=pos_midi,
        )
        bass_positions.append(bass_base)
        bass_midis.append(pos_midi(bass_base))
    return (bass_positions, bass_midis)


def _aim_anchors(
    bars: list[int],
    n: int,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mel_inst: Instrument,
    bass_inst: Instrument,
    pos_midi: PosMidi,
    peak_fraction: Fraction = GROUND_MELODY_PEAK_FRACTION,
    peak_steps: int = GROUND_MELODY_ARCH_PEAK_STEPS,
) -> list[int]:
    """Provisional per-bar anchors (the arch chord tone nearest the target),
    used only as AIMING points for the stepwise walk. The bar actually opens
    on a parallel-safe anchor chosen in the melody pass; this provisional set
    lets the walk aim at the next bar's arch height without a forward
    dependency. *peak_fraction* / *peak_steps* shape the arch (where it peaks and
    how high it climbs); the defaults are the fixed ground arch, a seed-drawn pair
    (seed_must_vary_everything) makes the variation melody trace a different arc."""
    aim: list[int] = []
    for i, bar in enumerate(bars):
        _slot, mel_base, _bb = _bar_bases(
            bar=bar, bar_length=bar_length, harmonic_grid=harmonic_grid,
            frame_key=frame_key, mel_inst=mel_inst, bass_inst=bass_inst,
            pos_midi=pos_midi,
        )
        aim.append(_nearest_chord_tone(
            base_pos=mel_base, target_pos=mel_base + _arch_offset(
                i=i, n=n, peak_fraction=peak_fraction, peak_steps=peak_steps,
            ),
            pos_midi=pos_midi,
        ))
    return aim


def _melody_pass(
    bars: list[int],
    n: int,
    bar_length: Fraction,
    metre: tuple[int, int],
    durs: list[Fraction],
    aim: list[int],
    bass_midis: list[int],
    prev_seam: tuple[int, int] | None,
    is_final_cycle: bool,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    mel_inst: Instrument,
    bass_inst: Instrument,
    pos_midi: PosMidi,
    peak_fraction: Fraction = GROUND_MELODY_PEAK_FRACTION,
    peak_steps: int = GROUND_MELODY_ARCH_PEAK_STEPS,
) -> list[tuple[Fraction, Fraction, int, int]]:
    """Open each bar on a seam-safe anchor, then walk at this cycle's density.
    The melody is computed FIRST so the occasional bass surprise can be checked
    against the actual sounding line. On the FINAL cycle (the one abutting the
    cadence) the closing note is held off a bare perfect above the bass so the
    body->cadence seam stays parallel-clean (_seam_safe_close). Returns the
    melody voice's raw notes (onset, duration, natural-midi, degree)."""
    mel_raw: list[tuple[Fraction, Fraction, int, int]] = []
    seam_bass_midi: int | None = prev_seam[0] if prev_seam is not None else None
    prev_mel_midi: int | None = prev_seam[1] if prev_seam is not None else None
    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
        _slot, mel_base, _bb = _bar_bases(
            bar=bar, bar_length=bar_length, harmonic_grid=harmonic_grid,
            frame_key=frame_key, mel_inst=mel_inst, bass_inst=bass_inst,
            pos_midi=pos_midi,
        )
        anchor: int = _ground_anchor(
            base_pos=mel_base, target_pos=mel_base + _arch_offset(
                i=i, n=n, peak_fraction=peak_fraction, peak_steps=peak_steps,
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
        if is_final_cycle and i == n - 1:
            prev_pos: int | None = (
                mel_positions[-2] if len(mel_positions) > 1 else None
            )
            mel_positions[-1] = _seam_safe_close(
                final_pos=mel_positions[-1], bass_midi=bass_midis[i],
                base_pos=mel_base, prev_pos=prev_pos,
                inst_low=mel_inst.sounding_low, inst_high=mel_inst.sounding_high,
                pos_midi=pos_midi,
            )
        for onset, dur, mp in zip(onsets, durs, mel_positions):
            mel_raw.append((onset, dur, pos_midi(mp), (mp % 7) + 1))
        prev_mel_midi = pos_midi(mel_positions[-1])
    return mel_raw


def _bass_pass(
    bars: list[int],
    n: int,
    bar_length: Fraction,
    strong_offsets: list[Fraction],
    cycle_index: int,
    n_cycles: int,
    mel_raw: list[tuple[Fraction, Fraction, int, int]],
    bass_positions: list[int],
    bass_midis: list[int],
    bass_inst: Instrument,
    pos_midi: PosMidi,
) -> list[tuple[Fraction, Fraction, int, int]]:
    """The fixed ground, struck once and held the full bar -- with an occasional
    checked 'walk' on a later cycle (the surprise that adds life). The downbeat
    is always the ground root, so the harmony and the recurrence stay intact;
    the walk only fills the bar's second half. Returns the bass voice's raw
    notes."""
    # The melody pitch sounding at any offset (natural midi, pre-spelling) -- the
    # context the bass-walk check reads.
    flat_mel: list[tuple[Fraction, int]] = sorted(
        (o, m) for o, _d, m, _g in mel_raw
    )

    def mel_at(when: Fraction) -> int:
        cur: int = flat_mel[0][1]
        for onset, midi in flat_mel:
            if onset > when:
                break
            cur = midi
        return cur

    bass_raw: list[tuple[Fraction, Fraction, int, int]] = []
    surprise: frozenset[int] = _bass_surprise_bars(
        cycle_index=cycle_index, n_cycles=n_cycles, cycle_len=n,
    )
    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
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
            bass_raw.append(
                (bar_start, bar_end - bar_start, root_midi, root_deg),
            )
            continue
        split: Fraction = bar_start + strong_offsets[1]
        walk_pos, walk_midi = walk
        bass_raw.append((bar_start, split - bar_start, root_midi, root_deg))
        bass_raw.append(
            (split, bar_end - split, walk_midi, (walk_pos % 7) + 1),
        )
    return bass_raw
