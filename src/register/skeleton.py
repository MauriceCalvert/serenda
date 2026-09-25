"""The shared per-bar base-position skeleton for the span renderers (#0089, A007).

A span renderer opens its per-bar setup the same way: it builds a ``pos -> midi`` mapper for a
diatonic key, and it resolves each voice's per-bar register base from the bar's chord root (degree
in the frame) and a register target. #0089 lifted those steps out of the three figuration-family
renderers of the day -- figuration_renderer (arpeggio / chromatic), gait_renderer and
ground_renderer -- of which only the gait survives (figuration_renderer was excised at T10,
ground_renderer with the variation Form). Today the gait span renderers, the VM realizer
(realize_span, realize_context, spun_cell, spun_gesture), the canon bass, the periodic tonic pedal
and the register planner (figure_register_trajectory, register_script_costs) import them.

This module owns the per-bar register primitives they share:

``root_degree_in_frame(slot, frame_key)``
    The slot chord's root as a 1-based degree of *frame_key*'s natural scale.

``octave_seats(...)``
    Every octave that seats a voice's chord root with its figure span on the
    instrument -- the complete choice set, which the planner walks to author a
    per-bar register trajectory (#0229) and the seat argmins over.

``_voice_octave(...)``
    The octave placing a voice's chord root nearest a register target while
    keeping its figure span on the instrument.

``key_pos_midi(key)``
    The ``pos -> midi`` closure over ``diatonic_pos_to_midi`` for one diatonic
    key. gait built this as a local ``key_pos_midi``; the excised figuration and
    ground renderers inlined the same one-key form. One definition now.

``key_midi_pos(key)``
    Its mirror, the ``midi -> pos`` closure over the exact inverse
    ``theory.harmony_scale.diatonic_pos_of_midi``: a natural pitch's diatonic
    position in the key, or None where the pitch is no degree of it (never the
    nearest one, L025). The N-voice companion thread re-expresses a voice's close
    in the next span's key through it (``realizer.companion_state``, prelude_voices.md
    S10 S1.5a). Both mappers read the key's scale through one private selection
    (``_key_scale``), which ``octave_seats`` reads too.

``voice_base_pos(...)``
    One voice's per-bar diatonic base position ``octave * 7 + (root - 1)``: the
    composition of the two primitives above. Its callers differ ONLY in the
    arguments they pass -- the gait keys each bar off ``slot.local_key``; the
    excised figuration renderer drove both voices off ``from_key`` with UPPER/LOWER
    targets, and ground capped the melody's instrument-high. Those real
    differences stay at the call sites; the identical composition lives here.

These are the lowest-level register building blocks, so they live here (the
skeleton) and the renderers import them; the skeleton itself depends only on the
harmony/planner primitives, never back on a renderer (no import cycle). The
helpers speak the span renderers' base-position representation, so they live in
the register package rather than common/.
"""

from typing import Callable

from common.domain import HarmonicSlot
from theory.grid_harmony import degree_of_pc
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from theory.harmony_scale import diatonic_pos_of_midi

# A pos -> midi mapper for one diatonic key: takes a diatonic position
# (octave * 7 + degree - 1) and returns its MIDI pitch.
PosMidi = Callable[[int], int]
# Its mirror, a midi -> pos mapper for one diatonic key: a natural pitch's diatonic
# position, or None where the pitch is no degree of the key (never snapped, L025).
MidiPos = Callable[[int], int | None]


def _key_scale(key: str) -> tuple[int, tuple[int, ...]]:
    """*key*'s root pitch class and natural scale: the one key -> scale selection every
    mapper here reads (`key_pos_midi`, `key_midi_pos`, `octave_seats`)."""
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def root_degree_in_frame(slot: HarmonicSlot, frame_key: str) -> int:
    """The slot chord's root as a 1-based degree of *frame_key*'s natural
    scale. A raised root (a cross-frame secondary dominant) maps to the
    degree one semitone below it, as chord_degrees_in_frame does (one definition:
    `theory.grid_harmony.degree_of_pc`)."""
    return degree_of_pc(pc=slot.root_pc, key=frame_key)


def octave_seats(
    root_degree: int,
    frame_key: str,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> tuple[tuple[int, int], ...]:
    """Every ``(octave, root MIDI)`` that keeps the whole figure
    (root .. root+*max_offset*) on the instrument -- the seat's COMPLETE choice set,
    in ascending octave order.

    The choice set is the thing L025 says belongs to the caller. ``_find_octave``
    below takes the member nearest a target, which is a per-bar argmin to a constant
    and therefore an accident of the chord root's pitch class; the PLANNER
    (``planner.figure_register_trajectory``) instead walks this set once per bar and
    states the winner as an exact target, so the octave is authored rather than
    emergent (#0229). Both read the same set, so the plan and the seat can never
    disagree about what was available (A007)."""
    root_pc, scale = _key_scale(key=frame_key)
    out: list[tuple[int, int]] = []
    for o in range(0, 9):
        base_pos: int = o * 7 + (root_degree - 1)
        root_midi: int = diatonic_pos_to_midi(
            pos=base_pos, root_pc=root_pc, scale=scale,
        )
        top_midi: int = diatonic_pos_to_midi(
            pos=base_pos + max_offset, root_pc=root_pc, scale=scale,
        )
        if root_midi >= inst_low and top_midi <= inst_high:
            out.append((o, root_midi))
    return tuple(out)


def _find_octave(
    root_degree: int,
    frame_key: str,
    target_midi: int,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> int | None:
    """The octave (0..8) placing this bar's chord root nearest *target_midi*
    while keeping the whole figure (root .. root+max_offset) on the instrument,
    or None if no octave fits. The shared search the THROWING seat
    (``_voice_octave``) and the NON-throwing seatability gate (``voice_base_fits``)
    both consume, so a draw-time seat check can never disagree with the render
    seat it predicts (A007). Ties keep the LOWER octave, as the linear scan did."""
    seats: tuple[tuple[int, int], ...] = octave_seats(
        root_degree, frame_key, max_offset, inst_low, inst_high,
    )
    if not seats:
        return None
    return min(seats, key=lambda s: (abs(s[1] - target_midi), s[0]))[0]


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
    with the harmony. Asserts if no octave is born in compass -- the
    born-in-compass contract of the spun texture; the draw gates a cell whose
    reach cannot seat BEFORE render reaches here (#0163)."""
    octave: int | None = _find_octave(
        root_degree, frame_key, target_midi, max_offset, inst_low, inst_high,
    )
    assert octave is not None, (
        f"no octave places the figuration root (degree {root_degree} of "
        f"{frame_key!r}, span +{max_offset}) inside instrument range "
        f"[{inst_low}, {inst_high}]"
    )
    return octave


def key_pos_midi(key: str) -> PosMidi:
    """The ``pos -> midi`` mapper for *key*'s diatonic scale: a closure that
    sends a diatonic position to its MIDI pitch via ``diatonic_pos_to_midi``.

    Pure: the returned closure captures only the parsed root pitch-class and
    scale, never mutable state."""
    root_pc, scale = _key_scale(key=key)
    return lambda pos: diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)


def key_midi_pos(key: str) -> MidiPos:
    """The ``midi -> pos`` mapper for *key*'s diatonic scale, the mirror of
    ``key_pos_midi``: a closure over the exact inverse ``diatonic_pos_of_midi``,
    so ``key_pos_midi(key)(key_midi_pos(key)(m)) == m`` for every natural pitch *m*
    of the key, and a pitch that is no degree of it maps to None -- never to the
    nearest degree (L025). Pure, as its mirror."""
    root_pc, scale = _key_scale(key=key)
    return lambda midi: diatonic_pos_of_midi(midi=midi, root_pc=root_pc, scale=scale)


def pedal_midi(
    key: str, degree: int, target_midi: int, inst_low: int, inst_high: int,
) -> int:
    """The MIDI of *key*'s scale *degree* placed in the octave nearest *target_midi*
    within [*inst_low*, *inst_high*] -- a single FIXED pedal pitch, the drone bass.

    Like voice_base_pos pinned to a KEY degree (not the per-bar chord root), then
    resolved straight to a concrete pitch: the whole span then sounds ONE held pitch
    under the moving figure above. degree 1 is the tonic drone (the gait musette / the
    prelude's closing tonic pedal); degree 5 is the DOMINANT pedal -- the WTC prelude's
    GATHER phase, where the bass gathers onto a held dominant as the tension arrival
    (WTC 846 prelude family, authored; source dossier retired in the canonical.db rebuild, #0269, register-descent pedal-gathering). Both are
    diatonic in the piece's keys, so they spell without a break wherever the grid moves."""
    assert 1 <= degree <= 7, f"pedal degree {degree} outside [1, 7]"
    octave: int = _voice_octave(
        root_degree=degree, frame_key=key, target_midi=target_midi,
        max_offset=0, inst_low=inst_low, inst_high=inst_high,
    )
    return key_pos_midi(key=key)(octave * 7 + (degree - 1))


def tonic_pedal_midi(
    key: str, target_midi: int, inst_low: int, inst_high: int,
) -> int:
    """The tonic-drone pitch (degree 1): pedal_midi pinned to the KEY tonic. The gait
    musette's bagpipe drone and the pedal idiom's default drone."""
    return pedal_midi(key=key, degree=1, target_midi=target_midi,
                      inst_low=inst_low, inst_high=inst_high)


def voice_base_pos(
    slot: HarmonicSlot,
    frame_key: str,
    target_midi: int,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> int:
    """One voice's per-bar diatonic base position ``octave * 7 + (root - 1)``.

    Resolve the bar's chord root as a degree of *frame_key*'s natural scale,
    pick the octave placing that root nearest *target_midi* while keeping the
    figure span (root .. root + *max_offset*) inside [*inst_low*, *inst_high*],
    and combine them. *inst_high* is the caller's: a renderer that must cap the
    voice (ground, to hold the two-voice spacing) passes a lowered ceiling, so
    the cap stays the caller's decision and this helper stays a pure
    composition of the two register primitives."""
    root_degree: int = root_degree_in_frame(slot=slot, frame_key=frame_key)
    octave: int = _voice_octave(
        root_degree=root_degree, frame_key=frame_key, target_midi=target_midi,
        max_offset=max_offset, inst_low=inst_low, inst_high=inst_high,
    )
    return octave * 7 + (root_degree - 1)


def voice_base_fits(
    slot: HarmonicSlot,
    frame_key: str,
    max_offset: int,
    inst_low: int,
    inst_high: int,
) -> bool:
    """True iff an octave seats this bar's chord root with the figure span
    (root .. root + *max_offset*) inside [*inst_low*, *inst_high*] -- the
    NON-throwing twin of ``voice_base_pos``. Existence is target-independent (the
    target only chooses WHICH fitting octave), so the register target is not a
    parameter here. The draw-time seat gate (#0163) asks this for every bar of
    every spun span, so a cell whose reach cannot be born in compass is rejected
    at the draw instead of aborting ``_voice_octave`` at render."""
    root_degree: int = root_degree_in_frame(slot=slot, frame_key=frame_key)
    return _find_octave(
        root_degree, frame_key, inst_low, max_offset, inst_low, inst_high,
    ) is not None
