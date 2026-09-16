r"""Measure the temperament of a rendered FLAC against the MIDI it played (findings #0366, #0409).

    .venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>

Exit 0 when EVERY VOICE of the audio is in reaper.yaml's declared temperament, 1 when any is
not. It is a gate rather than a report because this failure makes no sound of its own: an
equal-tempered render plays perfectly well, and one did, unnoticed, for six weeks. Measure
against the .human.mid the FLAC was rendered from, so the onsets match the audio.

The verdict is per VOICE and the mix is printed for context only: read on the mix alone this
gate passed a consort whose flute and left hand sounded in equal temperament, because the one
tempered voice carried the average (#0409).
"""
import argparse
import sys
from pathlib import Path

import mido
import soundfile as sf

from common.constants import PITCH_CLASS_NAMES
from mix.reaper_host import load_reaper_host
from publisher.temperament import load_temperament
from publisher.temperament_measure import (
    TemperamentReading, measure_render, sounding_notes, voice_notes,
)


def _report(title: str, reading: TemperamentReading, offsets: tuple[float, ...]) -> None:
    print(f"\n--- {title} ---")
    print(f"A4 = {reading.a4_hz:.2f} Hz   ({reading.notes_measured} notes measured)")
    print(f"{'pc':4} {'measured':>9} {'declared':>9}")
    for pc, cents in reading.deviation_cents.items():
        print(f"{PITCH_CLASS_NAMES[pc]:4} {cents:+9.2f} {offsets[pc]:+9.2f}")
    print(f"RMS vs equal temperament    : {reading.rms_vs_equal:6.2f} cents")
    print(f"RMS vs declared temperament : {reading.rms_vs_temperament:6.2f} cents")
    print(f"the two hypotheses sit apart: {reading.separation_cents:6.2f} cents")
    print(f"VERDICT: {reading.verdict}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--flac", type=Path, required=True, help="the rendered recording")
    parser.add_argument("--mid", type=Path, required=True, help="the MIDI it was rendered from")
    parser.add_argument("--reaper-config", type=Path, default=None,
                        help="reaper.yaml to read the declared temperament from")
    parser.add_argument("--voice", type=int, default=None,
                        help="read only this 1-based voice, for a STEM rendered with "
                             "reaper_render.py --voice N (default: the mix and every voice)")
    args = parser.parse_args()
    host = load_reaper_host(args.reaper_config) if args.reaper_config else load_reaper_host()
    temperament = load_temperament(scale=host.tuning.scale_path(), tonic=host.tuning.tonic,
                                   bend_range_cents=host.tuning.bend_range_cents)
    signal, rate = sf.read(str(args.flac), always_2d=True)
    mono = signal.mean(axis=1)
    mid: mido.MidiFile = mido.MidiFile(str(args.mid))
    if args.voice is None:
        _report("the mix (context only: an average hides an untempered voice)",
                measure_render(signal=mono, rate=rate, notes=sounding_notes(mid),
                               temperament=temperament, label="the mix"),
                temperament.offsets_cents)
    voices: list[list[tuple[float, int]]] = voice_notes(mid)
    assert args.voice is None or 1 <= args.voice <= len(voices), (
        f"--voice {args.voice} is out of range; this MIDI has {len(voices)} sounding voices"
    )
    numbers: list[int] = ([args.voice] if args.voice is not None
                          else list(range(1, len(voices) + 1)))
    readings: list[TemperamentReading] = [
        measure_render(signal=mono, rate=rate, notes=voices[n - 1], temperament=temperament,
                       label=f"voice {n}")
        for n in numbers]
    for number, reading in zip(numbers, readings):
        _report(f"voice {number}", reading, temperament.offsets_cents)
    return 0 if all(r.is_decisive and r.is_tempered for r in readings) else 1


if __name__ == "__main__":
    sys.exit(main())
