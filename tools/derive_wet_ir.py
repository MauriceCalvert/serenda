"""Write a WET-ONLY copy of a room impulse response for a reverb bus (publisher.wet_ir).

The copy drops the source's direct pulse (the bus must add only the room; the dry track is the
direct sound) and applies the bus's calibration gain. It is written beside the source in
src/publisher/fx_sources/ir/ at the source's rate and bit depth; the source is untouched. A bus
.rpp is then pointed at the copy (publisher.reverb_ir.with_impulse_response). The committed copy
and the arguments that made it are recorded in src/publisher/fx_sources/ir/_readme.md.

    python tools/derive_wet_ir.py --source src/publisher/fx_sources/ir/lady_chapel_stalbans_a_w.wav --direct-ms 3.7 --gain-db -7.4 --out src/publisher/fx_sources/ir/lady_chapel_stalbans_a_w_wet.wav
    python tools/derive_wet_ir.py ... --write

Dry-run by default: prints the energy the cut removes. Deterministic, so re-running it on the
committed source reproduces the committed copy.
"""
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

from publisher.wet_ir import direct_cut_sample, wet_only

_DB_PER_DECADE: float = 10.0


def _energy_db(x: np.ndarray) -> float:
    return _DB_PER_DECADE * float(np.log10(float((x ** 2).sum())))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--source", type=Path, required=True, help="the measured room IR (.wav)")
    parser.add_argument("--direct-ms", type=float, required=True,
                        help="where the direct pulse ends, in ms after the IR's peak")
    parser.add_argument("--gain-db", type=float, required=True, help="the bus calibration gain")
    parser.add_argument("--out", type=Path, required=True, help="the wet-only copy to write")
    parser.add_argument("--write", action="store_true", help="write the copy (default: dry-run)")
    args = parser.parse_args()
    assert args.source.is_file(), f"--source {args.source} does not exist"
    assert args.out.resolve() != args.source.resolve(), "--out must not overwrite the source IR"
    info = sf.info(str(args.source))
    ir, sample_rate = sf.read(str(args.source))
    assert ir.ndim == 1, f"{args.source} has {info.channels} channels; a bus IR is the one W channel"
    cut: int = direct_cut_sample(ir, sample_rate, args.direct_ms)
    wet: np.ndarray = wet_only(ir, sample_rate, direct_ms=args.direct_ms, gain_db=args.gain_db)
    print(f"{args.source.name}: {len(ir) / sample_rate:.2f} s at {sample_rate} Hz, {info.subtype}")
    print(f"  direct pulse ends at sample {cut} ({cut / sample_rate * 1000:.2f} ms): it holds "
          f"{100 * float((ir[:cut] ** 2).sum() / (ir ** 2).sum()):.1f}% of the IR's energy")
    print(f"  energy {_energy_db(ir):+.2f} dB -> {_energy_db(wet):+.2f} dB "
          f"(the room kept, {args.gain_db:+.2f} dB)")
    if not args.write:
        print(f"dry run: would write {args.out} (pass --write)")
        return
    sf.write(str(args.out), wet, sample_rate, subtype=info.subtype)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
