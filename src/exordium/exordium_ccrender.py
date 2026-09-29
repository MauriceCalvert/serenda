"""Raw-message emitters for the target-agnostic performance channel: dynamic CC,
keyswitch arming, and the mix-level (CC7) ride. Split out of ``exordium_writer``
(M008 size); ``_build_mid`` and the render-mix tests re-import these unchanged. Every
emitter appends ``(abs_tick, kind, mido.Message)`` triples to a caller-owned ``raw``
list -- the caller sorts and delta-encodes."""
from fractions import Fraction

import mido

from common.constants import (
    DEFAULT_CC_RESOLUTION_PER_WHOLE,
    KEYSWITCH_VELOCITY,
    MIDI_DATA_MAX,
    MIDI_DATA_MIN,
)
from common.note_event import NoteEvent as _Event
from humanisation.curve import ControlCurve
from humanisation.target import RenderTarget
from mix.resolve import LevelRide, MixPlan
from midi.subject_writer import _to_ticks

# CC11 (expression) baseline for a sustained target that carries an expression
# trim: a fixed level near the top so the dynamic CC (e.g. CC1) shapes the bloom
# on top of it, not against it (spec 3.1). Used only by the target-agnostic
# CC/keyswitch path of `_write_mid`; the keyboard byte-identity path never
# reaches it.
_EXPRESSION_TRIM_VALUE: int = 100


def _dynamic_cc_points(
    chan_events: list[_Event],
    curve: ControlCurve,
    resolution: int,
) -> list[tuple[int, int]]:
    """Densify `curve` to (tick, value 0..127) CC points within each note's
    sounding span at `resolution` points per whole-note, de-duplicating
    consecutive identical values so the stream stays breakpoints, not CC spam
    (perf-render spec 3.3). The point at each note's onset comes first, so
    (sorted before the note_on) the voice's level is set as the note attacks."""
    step: Fraction = Fraction(1, resolution)
    points: list[tuple[int, int]] = []
    last_value: int | None = None
    for ev in sorted(chan_events, key=lambda e: e.onset):
        end: Fraction = ev.onset + ev.duration
        first_k: int = ev.onset // step + 1   # first grid index past the onset
        last_k: int = end // step             # last grid index within the span
        grid: list[Fraction] = [ev.onset]
        grid.extend(j * step for j in range(first_k, last_k + 1))
        for whole in grid:
            raw_value: float = curve.sample(whole) * MIDI_DATA_MAX
            value: int = max(MIDI_DATA_MIN, min(MIDI_DATA_MAX, round(raw_value)))
            if value != last_value:
                points.append((_to_ticks(whole), value))
                last_value = value
    return points


def _append_keyswitch(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    onset_tick: int,
    label: str,
    keyswitch: dict[str, int],
) -> None:
    """Arm the note's articulation keyswitch a tick before its onset (spec
    3.2): an out-of-range note_on/note_off pair on the same channel, at
    `KEYSWITCH_VELOCITY` -- the velocity the writer reserves for the arm, its only
    mark in the file (`midi.midi_played` reads it back). `keyswitch` is THIS
    voice's instrument mix's label -> switch-note map (its patch's own keys,
    `exordium_dialect`). Every note of an armed voice carries a label (its record,
    `VoiceCurves.note_at`). A label the map does not name is refused: the mix invariant
    makes every keyswitch map name every label, and a note of an unnamed label would play
    whichever switch latched last."""
    assert label in keyswitch, (
        f"channel {ch}: articulation label {label!r} at tick {onset_tick} has no switch key in "
        f"this voice's map {keyswitch}; a keyswitch mix names every label "
        f"(mix.instrument_mix.InstrumentMix) -- fix the mix's `keyswitch:`")
    ks_note: int = keyswitch[label]
    ks_on: int = max(0, onset_tick - 1)
    raw.append((ks_on, 0, mido.Message(
        "note_on", channel=ch, note=ks_note, velocity=KEYSWITCH_VELOCITY, time=0,
    )))
    raw.append((onset_tick, 0, mido.Message(
        "note_off", channel=ch, note=ks_note, velocity=0, time=0,
    )))


def _append_dynamic_cc(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    chan_events: list[_Event],
    curve: ControlCurve,
    target: RenderTarget,
) -> None:
    """Emit the target's dynamic CC stream from the voice's `dynamic` curve,
    plus a fixed expression trim when the target carries an expression CC
    (perf-render spec 3.1). The note_on velocity is still written by the
    caller; loudness now rides the CC."""
    assert target.dynamic_cc is not None, (
        f"render target {target.name!r}: cc-mode dynamic emission needs a "
        f"dynamic_cc (validation should have caught this)"
    )
    if target.expression_cc is not None and chan_events:
        first_tick: int = _to_ticks(
            min(chan_events, key=lambda e: e.onset).onset)
        raw.append((first_tick, 0, mido.Message(
            "control_change", channel=ch, control=target.expression_cc,
            value=_EXPRESSION_TRIM_VALUE, time=0,
        )))
    for tick, value in _dynamic_cc_points(
        chan_events=chan_events, curve=curve,
        resolution=target.cc_resolution_per_whole,
    ):
        raw.append((tick, 0, mido.Message(
            "control_change", channel=ch, control=target.dynamic_cc,
            value=value, time=0,
        )))


# MIDI CC 7 = channel volume: the mix-LEVEL ride (the duck), orthogonal to the
# dynamic CC (the player's shaping) and multiplied at the engine (render_mix spec
# section 5.2). The REAPER host realises the same ride as an exact track <VOLENV>
# (M4); CC7 is the target-agnostic MIDI realisation.
_LEVEL_CC: int = 7


def _level_cc_points(
    ride: "LevelRide", total: Fraction, resolution: int,
) -> list[tuple[int, int]]:
    """Densify a dB level ride to (tick, CC7 value 0..127) points over [0, total]
    (spec section 5.2): ``value = round(127 * 10**(level_db/20))``, clamped. Sampled
    at the CC grid UNION the ride's own breakpoints (so the ramp corners are exact,
    not missed between grid points), collapsing each run of equal values to its FIRST
    and LAST point so the stream stays breakpoints, not CC spam.

    Keeping the LAST point of a run is what holds a plateau. The REAPER host realises this
    same stream as a track envelope, whose points are joined by linear INTERPOLATION -- so a
    run collapsed to its first point alone makes the level slide continuously to the next
    breakpoint instead of sitting flat until the handoff. Measured 2026-09-18: the lead level
    drifted 1.4 dB across the ten bars before a carrier swap, rather than holding 0 dB and
    stepping at the swap. A MIDI receiver holds the last value it was sent, so the extra point
    is redundant there and wrong nowhere."""
    step: Fraction = Fraction(1, resolution)
    onsets: set[Fraction] = set()
    k: int = 0
    while k * step <= total:
        onsets.add(k * step)
        k += 1
    onsets.update(o for o, _db in ride.points if Fraction(0) <= o <= total)
    sampled: list[tuple[int, int]] = [(_to_ticks(onset), _cc_value(ride, onset))
                                      for onset in sorted(onsets)]
    return [(tick, value) for i, (tick, value) in enumerate(sampled)
            if not (i > 0 and sampled[i - 1][1] == value
                    and i + 1 < len(sampled) and sampled[i + 1][1] == value)]


def _cc_value(ride: "LevelRide", onset: Fraction) -> int:
    """The ride's dB at ``onset`` as a CC7 value: ``round(127 * 10**(dB/20))``, clamped."""
    gain: float = 10.0 ** (ride.sample_db(onset) / 20.0)
    return max(MIDI_DATA_MIN, min(MIDI_DATA_MAX, round(MIDI_DATA_MAX * gain)))


def _append_level_cc(
    raw: list[tuple[int, int, "mido.Message"]],
    ch: int,
    ride: "LevelRide",
    total: Fraction,
    resolution: int,
) -> None:
    """Emit the voice's mix-level ride as a CC7 stream (spec section 5.2). The duck
    OWNS balance here (section 4.4): CC7 is the whole loudness relief, written
    separately from the dynamic CC (which the resolver never touches)."""
    for tick, value in _level_cc_points(ride=ride, total=total, resolution=resolution):
        raw.append((tick, 0, mido.Message(
            "control_change", channel=ch, control=_LEVEL_CC, value=value, time=0,
        )))


def _append_ride(
    *,
    raw: list[tuple[int, int, mido.Message]],
    ch: int,
    mix: "MixPlan | None",
    target: "RenderTarget | None",
    piece_end: Fraction,
) -> None:
    """The mix-level ride (the duck) as CC7, when the resolver built one for this voice (M3).
    Empty at M1/M2 -- no ride -> no CC7 -> byte-identical.

    It is emitted whatever the voice's dialect, INCLUDING none (#0482). Until 2026-09-18 this was
    gated on `target is not None`, and since `reaper_render` builds the REAPER <VOLENV> by stripping CC7
    out of the MIDI it is handed, the whole ride silently vanished from every velocity-path render
    -- harpsichord, organ, clavichord, piano -- which then named no target. A voice with no
    dialect takes the house CC grid, the same value a target defaults to."""
    if mix is None or ch not in mix.level_rides:
        return
    _append_level_cc(
        raw=raw, ch=ch, ride=mix.level_rides[ch], total=piece_end,
        resolution=(DEFAULT_CC_RESOLUTION_PER_WHOLE if target is None
                    else target.cc_resolution_per_whole),
    )
