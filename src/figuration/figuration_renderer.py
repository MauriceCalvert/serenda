"""Figuration content generator — the prelude body (figure over bass).

The non-imitative sibling of episode_renderer. Where the episode
renderer sequences a subject-derived PairedSkeleton into co-equal
counterpoint, this realises a single generic broken-chord figure over a
supporting bass directly from the progression-driven harmonic grid
(docs/Tier3_Design/prelude_probe.md §4.5, PD-6). The two fairness fixes
of Probe 1 live here and in harmonic_planner._figuration_bar_proto: the
harmony is a goal-directed progression (not #0061's transposition
sequence) and the texture is figure/accompaniment (not the
invention-episode co-equal pair).

Determinism (A005): every pitch is a direct function of the grid and the
fixed figure constants — no RNG. Chromatic spelling is the same grid-
driven spell_lines the other renderers use, so dominant-prep leading
tones and secondary dominants colour the figure for free.
"""

import logging
from fractions import Fraction

from common.constants import (
    FIGURATION_FIGURE_NOTE_VALUE,
    FIGURATION_FIGURE_OFFSETS,
    FIGURATION_LOWER_TARGET_MIDI,
    FIGURATION_UPPER_TARGET_MIDI,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    Scoring,
)
from planner.harmonic_planner import natural_scale_pcs, slot_at, spell_lines
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from tracer import get_tracer

logger: logging.Logger = logging.getLogger(__name__)


def _root_degree_in_frame(slot: HarmonicSlot, frame_key: str) -> int:
    """The slot chord's root as a 1-based degree of *frame_key*'s natural
    scale. A raised root (a cross-frame secondary dominant) maps to the
    degree one semitone below it, as chord_degrees_in_frame does."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    for d in range(1, 8):
        if pcs[d - 1] == slot.root_pc:
            return d
    for d in range(1, 8):
        if (pcs[d - 1] + 1) % 12 == slot.root_pc:
            return d
    assert False, (
        f"slot root pc {slot.root_pc} maps to no degree in frame {frame_key!r}"
    )


def _voice_octave(
    root_degree: int,
    frame_key: str,
    target_midi: int,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> int:
    """Octave placing this bar's chord root nearest *target_midi* while
    keeping the whole figure (root .. root+max_offset) on the instrument.

    Choosing the octave by distance to a FIXED target gives register
    continuity: a high root degree picks a lower octave than a low one, so
    successive bars' figures hover in the same band rather than leaping
    with the harmony."""
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    best_oct: int | None = None
    best_dist: int | None = None
    for o in range(0, 9):
        base_pos: int = o * 7 + (root_degree - 1)
        root_midi: int = diatonic_pos_to_midi(
            pos=base_pos, root_pc=root_pc, scale=scale,
        )
        top_midi: int = diatonic_pos_to_midi(
            pos=base_pos + max_offset, root_pc=root_pc, scale=scale,
        )
        if root_midi < inst_low or top_midi > inst_high:
            continue
        dist: int = abs(root_midi - target_midi)
        if best_dist is None or dist < best_dist:
            best_dist, best_oct = dist, o
    assert best_oct is not None, (
        f"no octave places the figuration root (degree {root_degree} of "
        f"{frame_key!r}, span +{max_offset}) inside instrument range "
        f"[{inst_low}, {inst_high}]"
    )
    return best_oct


def _bar_figure_positions(
    bar_start: Fraction,
    bar_end: Fraction,
) -> list[Fraction]:
    """Onsets of the broken-chord stream filling one bar: a steady
    FIGURATION_FIGURE_NOTE_VALUE subdivision. The final note is shortened
    if the bar length is not an exact multiple (defensive: odd metres)."""
    onsets: list[Fraction] = []
    t: Fraction = bar_start
    while t < bar_end:
        onsets.append(t)
        t += FIGURATION_FIGURE_NOTE_VALUE
    return onsets


def render_figuration(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """Render one figuration span to Notes (figure over bass).

    Per bar, the slot chord (from the progression grid) is realised as:
    the upper voice arpeggiating chord tones at a fixed subdivision (the
    figure), the lower voice sustaining the chord root (the bass). Pitches
    are natural-scale MIDI in the span's own key, then grid-spelled
    (spell_lines) so dominant leading tones sound. Both voices are sorted
    by onset; the caller threads them with the rest of the piece.

    No-parallel-perfect by construction: the bass is static within each
    bar, so the moving upper voice over it is oblique motion (never
    parallel); the figure opens each bar on the third, so consecutive bar
    downbeats are parallel thirds, never octaves (D013).
    """
    upper_voice: int = spec.lead_voice
    lower_voice: int = 1 - upper_voice
    frame_key: str = spec.from_key
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    upper_inst = scoring.assignments[upper_voice]
    lower_inst = scoring.assignments[lower_voice]
    max_offset: int = max(FIGURATION_FIGURE_OFFSETS)

    # (onset, duration, natural-midi, degree) per voice, before spelling.
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        upper_voice: [], lower_voice: [],
    }

    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        # The whole-bar slot's root anchors the bar's chord; the figure
        # then reads each note's own slot (sub-bar prep splits, if any).
        bar_slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        root_degree: int = _root_degree_in_frame(
            slot=bar_slot, frame_key=frame_key,
        )

        upper_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=FIGURATION_UPPER_TARGET_MIDI, max_offset=max_offset,
            inst_low=upper_inst.sounding_low, inst_high=upper_inst.sounding_high,
        )
        lower_oct: int = _voice_octave(
            root_degree=root_degree, frame_key=frame_key,
            target_midi=FIGURATION_LOWER_TARGET_MIDI, max_offset=0,
            inst_low=lower_inst.sounding_low, inst_high=lower_inst.sounding_high,
        )
        upper_base_pos: int = upper_oct * 7 + (root_degree - 1)
        lower_base_pos: int = lower_oct * 7 + (root_degree - 1)

        # Upper voice: the broken-chord figure.
        onsets: list[Fraction] = _bar_figure_positions(
            bar_start=bar_start, bar_end=bar_end,
        )
        for i, onset in enumerate(onsets):
            dur: Fraction = min(FIGURATION_FIGURE_NOTE_VALUE, bar_end - onset)
            offset: int = FIGURATION_FIGURE_OFFSETS[i % len(FIGURATION_FIGURE_OFFSETS)]
            pos: int = upper_base_pos + offset
            midi: int = diatonic_pos_to_midi(
                pos=pos, root_pc=root_pc, scale=scale,
            )
            degree: int = (pos % 7) + 1
            raw[upper_voice].append((onset, dur, midi, degree))

        # Lower voice: the supporting bass, one held root per bar.
        bass_midi: int = diatonic_pos_to_midi(
            pos=lower_base_pos, root_pc=root_pc, scale=scale,
        )
        raw[lower_voice].append(
            (bar_start, bar_end - bar_start, bass_midi, root_degree),
        )

    get_tracer().trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: broken-chord "
        f"figure (v{upper_voice}) over held bass (v{lower_voice})"
    )

    # Chromatic spelling over both lines together against the grid — the
    # same coordinated pass the other renderers use (one mode per slot).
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
