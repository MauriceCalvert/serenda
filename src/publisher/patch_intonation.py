"""The intonation probe of a generated patch: every region played ALONE, through the render, and
read against the pitch its key is declared to sound.

A region's ``tune=`` is only as good as the pitch it cancels, and the pitch that matters is the
one the render SOUNDS: a note of the music hears the first fraction of a second of its take,
from its region's start, not the body a sample's pitch is usually read over. Nothing else sees
it. A temperament certificate plays each note of the tuned patch against its twin through the
library's own, so each region's own ``tune=`` cancels by design, and it plays one layer
(``data/tuning/certificates/_readme.md``); a piece's reading blends layers, overlaps notes and
covers only the keys the piece visits.

So each region is sounded ALONE, through a probe copy of the patch (``solo_patch_text``) that
differs from it in one thing: every region's crossfade on the dynamic CC is replaced by a hard
window of the one CC value it is probed at, so a probe note sounds exactly one region -- its
sample, start, envelope, volume and tune untouched, through the same sampler, host, reference
pitch and temperament as every render. Played through the patch itself, an inner dynamic band
never sounds alone (the bands hand over within one CC step of full power), and a region read
beside 4% of a neighbour's crossfade power read the neighbour's pitch whenever that take's
fundamental was the stronger: a peak reading takes the peak, not an average, and moving the
probe one CC step swung a reading by up to 40 cents (measured 2026-09-29). Each region is
probed at the lowest CC value of its crossfade peak; before the note, its articulation's switch
is armed a tick early (at `KEYSWITCH_VELOCITY`, as the performance arms it) and the CC set.

Each note is then read against the pitch its key is declared to sound
(``publisher.patch_intonation_reading``).
"""
from dataclasses import dataclass

import mido

from common.constants import KEYSWITCH_VELOCITY
from publisher.sfz_blocks import sfz_blocks, sfz_text
from publisher.sfz_regions import sfz_key

_PPQ: int = 480
_TEMPO_US: int = 500_000          # 120 bpm: a beat is half a second
_SECONDS_PER_TICK: float = _TEMPO_US / 1e6 / _PPQ
_NOTE_TICKS: int = 240            # a quarter second: a short stroke of the music
_SPACING_TICKS: int = 960         # a second apart, so each release (0.4 s) is gone
_VELOCITY: int = 80
_CC_VALUES: int = 128


@dataclass(frozen=True)
class ProbeRegion:
    """One region as the probe sounds it: its sample, key, switch (None where the patch has
    none) and own tune, and the dynamic CC it is sounded at with its crossfade power there."""
    sample: str
    key: int
    switch: int | None
    tune: float
    cc: int
    power: float


def _rise(value: int, band: tuple[int, int]) -> float:
    low, high = band
    return 1.0 if value >= high else 0.0 if value <= low else (value - low) / (high - low)


def region_power(region: dict[str, str], cc: int, value: int) -> float:
    """The share of its full power *region* sounds at *value* of controller *cc*, crossfaded
    on a power curve (the patch's ``xf_cccurve=power``: a fade's power runs linear in the CC)."""
    power: float = _rise(value, (int(region.get(f"xfin_locc{cc}", "0")),
                                 int(region.get(f"xfin_hicc{cc}", "0"))))
    if f"xfout_locc{cc}" in region:
        power *= 1.0 - _rise(value, (int(region[f"xfout_locc{cc}"]),
                                     int(region[f"xfout_hicc{cc}"])))
    return power


def probe_regions(regions: list[dict[str, str]], cc: int) -> list[ProbeRegion]:
    """Every region of a patch (``publisher.sfz_regions``), in file order, as the probe sounds it:
    at the lowest of the CC values where its crossfade power is greatest."""
    out: list[ProbeRegion] = []
    for region in regions:
        key: int = sfz_key(region["pitch_keycenter"])
        assert sfz_key(region["lokey"]) == key == sfz_key(region["hikey"]), (
            f"{region['sample']} spans keys: the probe plays one key per region")
        powers: list[float] = [region_power(region, cc, v) for v in range(_CC_VALUES)]
        best: list[int] = [v for v, p in enumerate(powers) if p == max(powers)]
        out.append(ProbeRegion(sample=region["sample"], key=key,
                               tune=float(region.get("tune", "0")),
                               switch=int(region["sw_last"]) if "sw_last" in region else None,
                               cc=best[0], power=max(powers)))
    return out


def solo_patch_text(text: str, probes: list[ProbeRegion], cc: int, generated_note: str) -> str:
    """*text* (one opcode a line, ``publisher.sfz_blocks``) with every region answering ALONE at
    its probe's value of controller *cc*: its crossfade on *cc* replaced by a window of that one
    value. No two regions a note can reach may share a value, or a note would sound both."""
    stacks: set[tuple[int, int | None, int]] = {(p.key, p.switch, p.cc) for p in probes}
    assert len(stacks) == len(probes), "two regions of one key and switch share a probe value"
    blocks: list[list[str]] = sfz_blocks(text)
    regions: list[list[str]] = [block for block in blocks if block[0] == "<region>"]
    assert len(regions) == len(probes), f"{len(regions)} regions, {len(probes)} probes"
    fades: tuple[str, ...] = tuple(f"{name}cc{cc}=" for name in (
        "xfin_lo", "xfin_hi", "xfout_lo", "xfout_hi"))
    for block, probe in zip(regions, probes):
        block[:] = [*(line for line in block if not line.startswith(fades)),
                    f"locc{cc}={probe.cc}", f"hicc{cc}={probe.cc}"]
    return sfz_text(generated_note, blocks)


def probe_midi(probes: list[ProbeRegion], *, passes: int,
               cc: int) -> tuple[mido.MidiFile, list[float]]:
    """The probe as a one-voice MIDI file on channel 1, and every note's onset in seconds:
    region by region, *passes* notes each."""
    assert passes >= 1, f"{passes} passes: every region must sound at least once"
    events: list[tuple[int, mido.Message]] = []
    onsets: list[float] = []
    for index, probe in enumerate(p for p in probes for _ in range(passes)):
        tick: int = (index + 1) * _SPACING_TICKS
        arm: list[tuple[int, mido.Message]] = [] if probe.switch is None else [
            (tick - 1, mido.Message("note_on", note=probe.switch, velocity=KEYSWITCH_VELOCITY)),
            (tick, mido.Message("note_off", note=probe.switch))]
        events += [*arm, (tick - 1, mido.Message("control_change", control=cc, value=probe.cc)),
                   (tick, mido.Message("note_on", note=probe.key, velocity=_VELOCITY)),
                   (tick + _NOTE_TICKS, mido.Message("note_off", note=probe.key))]
        onsets.append(tick * _SECONDS_PER_TICK)
    events.sort(key=lambda event: event[0])
    track: mido.MidiTrack = mido.MidiTrack(
        message.copy(time=tick - before) for (before, _), (tick, message)
        in zip([(0, None), *events], events))
    mid: mido.MidiFile = mido.MidiFile(type=1, ticks_per_beat=_PPQ)
    mid.tracks += [mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US, time=0)]),
                   track]
    return mid, onsets
