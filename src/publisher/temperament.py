"""The temperament a render is played in, realised as a per-note pitch bend (finding #0366).

Sforzando's own Scala microtuning never reaches the audio. Five renders were measured by FFT
against the MIDI they played, with a synthetic Werckmeister signal as the control that proves
the measurement can tell the difference, and every one was EQUAL temperament -- including a
GUI render with the scale freshly SET. Sforzando's `globalTuning` reference pitch, by contrast,
DOES apply. So the host keeps the pitch standard (A4 = 415, set in each fx_source) and this
module supplies only the temperament's SHAPE, as a pitch-wheel event before each note.

Anchored on A, exactly as the retired FFT-verified MTS chain was (tools/tuning_scl.py, deleted
at fc765ea1): the pitch standard is defined on A4, so A carries no bend and keeps the host's
reference pitch while every other pitch class moves by its tempered deviation.

One wheel serves a whole MIDI channel, so the bend is exact while that channel sounds one note
at a time -- the invariant the voices already carry (humanisation/performable.py). Concurrent
notes needing DIFFERENT bends cannot both be tuned on one channel; that is refused, never
approximated (L021). The design names both collisions and their complete answer, per-note
channels: docs/Tier3_Design/performance_render_model.md S9.3.
"""
import re
from dataclasses import dataclass
from pathlib import Path

import mido

from common.constants import KEY_PC
from publisher.scala import parse_scala

_PITCH_CLASSES: int = 12
_ET_STEP_CENTS: float = 100.0
_ANCHOR_PC: int = KEY_PC["A"]   # the pitch standard is defined on A4
_WHEEL_HALF_SPAN: int = 8192    # a 14-bit wheel: mido pitch runs -8192 .. 8191
# The SFZ opcodes that change how far a wheel bends. Absent, the SFZ default span applies.
_BEND_OPCODE: re.Pattern[str] = re.compile(r"\b(bend_up|bend_down)\s*=\s*(-?\d+(?:\.\d+)?)")
_INCLUDE: re.Pattern[str] = re.compile(r'#include\s+"([^"]+)"')


@dataclass(frozen=True)
class Temperament:
    """Per-pitch-class deviation from equal temperament in cents (index 0 = C), anchored so A
    is 0, together with the span the patches' pitch wheel bends over."""
    offsets_cents: tuple[float, ...]
    bend_range_cents: float

    def __post_init__(self) -> None:
        assert len(self.offsets_cents) == _PITCH_CLASSES, (
            f"a temperament needs one offset per pitch class (12), got {len(self.offsets_cents)}"
        )
        assert self.bend_range_cents > 0, (
            f"the pitch-wheel span must be positive cents, got {self.bend_range_cents}"
        )
        assert all(abs(c) < self.bend_range_cents for c in self.offsets_cents), (
            f"a tempered offset {max(self.offsets_cents, key=abs):+.3f} cents does not fit a "
            f"wheel spanning +/-{self.bend_range_cents} cents"
        )

    def bend(self, note: int) -> int:
        """The mido pitch-wheel value that sounds MIDI *note* in this temperament."""
        cents: float = self.offsets_cents[note % _PITCH_CLASSES]
        value: int = round(cents / self.bend_range_cents * _WHEEL_HALF_SPAN)
        assert -_WHEEL_HALF_SPAN <= value < _WHEEL_HALF_SPAN, f"bend {value} is off the wheel"
        return value


def load_temperament(*, scale: Path, tonic: str, bend_range_cents: float) -> Temperament:
    """The Scala *scale* laid on *tonic*, as A-anchored deviations from equal temperament."""
    degrees: list[float] = parse_scala(scale)
    assert len(degrees) == _PITCH_CLASSES, (
        f"{scale}: a keyboard temperament needs 12 degrees to the octave, got {len(degrees)}"
    )
    assert tonic in KEY_PC, (
        f"reaper.yaml tuning tonic {tonic!r} is not a pitch name; use one of {sorted(KEY_PC)}"
    )
    deviation: list[float] = [0.0] * _PITCH_CLASSES
    for step, cents in enumerate((0.0, *degrees[:-1])):
        deviation[(KEY_PC[tonic] + step) % _PITCH_CLASSES] = cents - _ET_STEP_CENTS * step
    anchor: float = deviation[_ANCHOR_PC]
    return Temperament(offsets_cents=tuple(d - anchor for d in deviation),
                       bend_range_cents=bend_range_cents)


def temper_track(track: mido.MidiTrack, temperament: Temperament) -> mido.MidiTrack:
    """A copy of one voice's *track* with the temperament's bend placed before each note that
    needs a different bend than its channel holds. Timing is exact: the bend takes the note's
    delta and the note follows at delta 0, so both land on the same tick, bend first."""
    assert not any(m.type == "pitchwheel" for m in track), (
        "this voice already carries pitch-wheel data, which a temperament bend would overwrite "
        "(the vibrato collision, performance_render_model.md S9.3) -- refusing to retune it"
    )
    out: mido.MidiTrack = mido.MidiTrack()
    wheel: dict[int, int] = {}                  # channel -> the bend it currently holds
    sounding: dict[int, dict[int, int]] = {}    # channel -> {note: the bend it needs}
    tick: int = 0
    for msg in track:
        tick += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            need: int = temperament.bend(msg.note)
            held: dict[int, int] = sounding.setdefault(msg.channel, {})
            clash: list[int] = [n for n, b in held.items() if b != need]
            assert not clash, (
                f"tick {tick}, channel {msg.channel}: note {msg.note} starts while {clash} still "
                f"sound, and they need different temperament bends. One pitch wheel serves the "
                f"whole channel, so these cannot both be in tune. The complete answer is "
                f"per-note channels (performance_render_model.md S9.3); until then this voice "
                f"cannot be rendered in temperament."
            )
            held[msg.note] = need
            if wheel.get(msg.channel) != need:
                out.append(mido.Message("pitchwheel", channel=msg.channel, pitch=need,
                                        time=msg.time))
                out.append(msg.copy(time=0))
                wheel[msg.channel] = need
                continue
        elif msg.type in ("note_on", "note_off"):   # a velocity-0 note_on is a note_off
            sounding.get(msg.channel, {}).pop(msg.note, None)
        out.append(msg)
    return out


def temper_midi(mid: mido.MidiFile, temperament: Temperament) -> mido.MidiFile:
    """*mid* with every sounding track tempered; the tempo / meta track passes unchanged."""
    out: mido.MidiFile = mido.MidiFile(type=mid.type, ticks_per_beat=mid.ticks_per_beat)
    for track in mid.tracks:
        sounds: bool = any(m.type == "note_on" for m in track)
        out.tracks.append(temper_track(track, temperament) if sounds else track)
    return out


def patch_files(sfz: Path) -> list[Path]:
    """*sfz* and every file it includes, transitively, each include resolved from *sfz*'s own
    directory as the SFZ format specifies: the whole text a patch loads -- what the wheel-span
    check reads, and what a temperament certificate hashes (#0412)."""
    found: list[Path] = []
    pending: list[Path] = [sfz]
    while pending:
        path: Path = pending.pop()
        assert path.is_file(), f"SFZ patch not found: {path} -- the render would load no sound"
        if path in found:
            continue
        found.append(path)
        text: str = path.read_text(encoding="utf-8", errors="replace")
        pending += [(sfz.parent / include).resolve() for include in _INCLUDE.findall(text)]
    return found


def assert_patch_bends(*, sfz: Path, temperament: Temperament) -> None:
    """Refuse a patch whose pitch wheel spans anything other than what the temperament assumes.

    The bend VALUE is computed from the declared span, so a patch that bends further would
    scale every tempered offset silently -- the same class of invisible mis-tuning as #0366."""
    found: list[tuple[str, float]] = [
        (k, float(v)) for path in patch_files(sfz)
        for k, v in _BEND_OPCODE.findall(path.read_text(encoding="utf-8", errors="replace"))]
    span: float = temperament.bend_range_cents
    wrong: list[tuple[str, float]] = [
        (k, v) for k, v in found if v != (span if k == "bend_up" else -span)]
    assert not wrong, (
        f"{sfz.name}: declares {sorted(set(wrong))}, but reaper.yaml tuning bend_range_cents is "
        f"{span:g} -- every temperament bend would sound the wrong size. Set bend_range_cents "
        f"to this patch's span, or use a patch with the SFZ default."
    )
