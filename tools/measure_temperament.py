r"""Measure the temperament of a rendered FLAC against the MIDI it played (finding #0366).

    .venv\Scripts\python.exe tools\measure_temperament.py --flac <x.flac> --mid <x.human.mid>

Exit 0 when the audio is in reaper.yaml's declared temperament, 1 when it is not. It is a gate
rather than a report because this failure makes no sound of its own: an equal-tempered render
plays perfectly well, and one did, unnoticed, for six weeks. Measure against the .human.mid the
FLAC was rendered from, so the onsets match the audio.
"""
import argparse
import sys
from pathlib import Path

import mido
import soundfile as sf

from common.keysignature import KEY_PC
from mix.reaper_host import load_reaper_host
from publisher.temperament import load_temperament
from publisher.temperament_measure import TemperamentReading, measure_render

# Sharp spelling for the report (internal accidental default), derived from the one pc table.
_NAMES: dict[int, str] = {pc: name for name, pc in KEY_PC.items() if "b" not in name}


def _notes(mid_path: Path) -> list[tuple[float, int]]:
    """(onset seconds, MIDI note) for every sounding note; mido applies the tempo map."""
    onsets: list[tuple[float, int]] = []
    seconds: float = 0.0
    for msg in mido.MidiFile(str(mid_path)):
        seconds += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            onsets.append((seconds, msg.note))
    return onsets


def _report(reading: TemperamentReading, offsets: tuple[float, ...]) -> None:
    print(f"A4 = {reading.a4_hz:.2f} Hz   ({reading.notes_measured} notes measured)")
    print(f"{'pc':4} {'measured':>9} {'declared':>9}")
    for pc, cents in reading.deviation_cents.items():
        print(f"{_NAMES[pc]:4} {cents:+9.2f} {offsets[pc]:+9.2f}")
    print(f"RMS vs equal temperament    : {reading.rms_vs_equal:6.2f} cents")
    print(f"RMS vs declared temperament : {reading.rms_vs_temperament:6.2f} cents")
    print(f"VERDICT: {'IN TEMPERAMENT' if reading.is_tempered else 'EQUAL TEMPERAMENT'}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--flac", type=Path, required=True, help="the rendered recording")
    parser.add_argument("--mid", type=Path, required=True, help="the MIDI it was rendered from")
    parser.add_argument("--reaper-config", type=Path, default=None,
                        help="reaper.yaml to read the declared temperament from")
    args = parser.parse_args()
    host = load_reaper_host(args.reaper_config) if args.reaper_config else load_reaper_host()
    temperament = load_temperament(scale=host.tuning.scale_path(), tonic=host.tuning.tonic,
                                   bend_range_cents=host.tuning.bend_range_cents)
    signal, rate = sf.read(str(args.flac), always_2d=True)
    reading: TemperamentReading = measure_render(
        signal=signal.mean(axis=1), rate=rate, notes=_notes(args.mid), temperament=temperament)
    _report(reading, temperament.offsets_cents)
    return 0 if reading.is_tempered else 1


if __name__ == "__main__":
    sys.exit(main())
