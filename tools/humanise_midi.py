"""Humanise a standalone MIDI file with the src/humanisation layer.

Unlike driver.compose (which has a FormalPlan to derive phrasing from),
this works on any two-/few-voice .mid: it reads tempo, metre and key from
the file, treats each MIDI channel as a voice, groups the bars into fixed
phrases, and writes a humanised .mid through the project's own writer.

Usage:
    python tools/humanise_midi.py IN.mid OUT.mid
        [--profile INSTRUMENT/STYLE] [--bars-per-phrase 4] [--target vpo_ks]

`--profile` defaults to the default binding's (data/formations/_defaults.yaml: its rows' `profile:` under the
default style). A standalone .mid has no formation, so the style's `melody:` selector is resolved on the default
binding's formation (docs/Tier3_Design/nvoice_parts.md S8.1; `first_in_order` is part 0 by construction).

`--target` writes the render target's dialect exactly as a compose does (the dynamic CC
curve for a cc-mode target, the articulation labels a keyswitch target arms): a sustained
sampler such as VPO renders dead-flat without it, and `reaper_render` refuses that render.

Deterministic: same input + profile -> identical output (A005).
"""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

from common.constants import HUMANISATION_DEFAULT_INTENSITY, INSTRUMENTS_DIR
from common.formation_binding import default_humanise_profile, load_default_formation
from driver_sidecar import _build_render_curves
from exordium.exordium_writer import _Event, _write_mid
from humanisation import load_profile
from humanisation.engine import humanise_with_labels
from humanisation.target import load_target
from humanisation.analysis import phrases_by_bar
from midi_read import MidiRead, read_midi
from playability.playability_schema_loader import load_instrument_data


def _programs(*, read: MidiRead, instrument: str) -> dict[int, int]:
    """Each voice's General MIDI program: the input's own program_change where it declares one, else the
    program of the instrument `--profile` names (its data file's `gm_program`: who plays is the profile's
    instrument). No default program (docs/Tier3_Design/nvoice_parts.md S9.3)."""
    voices: set[int] = {n.voice for n in read.notes}
    if voices <= set(read.programs):
        return read.programs
    path = INSTRUMENTS_DIR / f"{instrument}.yaml"
    assert path.exists(), (
        f"the input programs no instrument on channel(s) {sorted(voices - set(read.programs))}, and --profile "
        f"instrument {instrument!r} has no data/instruments/ file to read one from; add program_change to the input")
    return {v: read.programs.get(v, int(load_instrument_data(path)["gm_program"])) for v in voices}


def main() -> int:
    parser = argparse.ArgumentParser(description="Humanise a standalone .mid")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", type=str, default=default_humanise_profile(),
                        metavar="INSTRUMENT/STYLE")
    parser.add_argument("--bars-per-phrase", type=int, default=4)
    parser.add_argument(
        "--intensity", type=float, default=HUMANISATION_DEFAULT_INTENSITY,
        help="expressive intensity in [0, 1]; lower is more restrained "
             f"(default {HUMANISATION_DEFAULT_INTENSITY})",
    )
    parser.add_argument(
        "--target", type=str, default=None, metavar="NAME",
        help="render-engine target (data/humanisation/targets/<name>.yaml), as compose's "
             "--target: writes its dynamic CC / keyswitch dialect")
    args = parser.parse_args()

    assert args.input.exists(), f"input not found: {args.input}"
    instrument, _, style = args.profile.partition("/")
    assert instrument and style, (
        f"--profile must be 'instrument/style', got {args.profile!r}")

    read = read_midi(args.input)
    profile = load_profile(instrument=instrument, style=style)
    bar_whole: Fraction = Fraction(read.metre[0], read.metre[1])
    total_whole: float = float(
        max(n.onset + n.duration for n in read.notes))
    phrases = phrases_by_bar(
        total_whole=total_whole,
        bar_whole=float(bar_whole),
        bars_per_phrase=args.bars_per_phrase,
    )
    performed, labels = humanise_with_labels(
        notes=read.notes,
        base_velocity=read.base_velocity,
        profile=profile,
        metre=read.metre,
        tempo_bpm=read.tempo_bpm,
        bar_length=bar_whole,
        phrases=phrases,
        intensity=args.intensity,
        melody=load_default_formation().select(profile.melody),
    )
    events: list[_Event] = [
        _Event(onset=p.onset, duration=p.duration, pitch=p.pitch,
               channel=p.voice, velocity=p.velocity)
        for p in performed
    ]
    target = load_target(args.target) if args.target else None
    curves = _build_render_curves(target=target, events=events, labels_by_voice=labels)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    _write_mid(
        events=events,
        metre=read.metre,
        home_key=read.home_key,
        path=args.output,
        tempo_bpm=read.tempo_bpm,
        programs=_programs(read=read, instrument=instrument),
        target=target,
        curves=curves,
    )
    print(
        f"humanised {len(read.notes)} notes "
        f"({read.tempo_bpm} bpm, {read.metre[0]}/{read.metre[1]}, "
        f"{args.profile}, intensity {args.intensity}) -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
