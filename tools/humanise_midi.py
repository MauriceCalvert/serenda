"""Humanise a standalone MIDI file with the src/humanisation layer, through a consort.

Unlike driver.compose (which has a FormalPlan to derive phrasing from),
this works on any two-/few-voice .mid: it reads tempo, metre and key from
the file, treats each MIDI channel as a voice, groups the bars into fixed
phrases, and writes a humanised .mid through the project's own writer.

Usage:
    python tools/humanise_midi.py IN.mid OUT.mid --consort NAME
        [--profile STYLE] [--bars-per-phrase 4] [--intensity 0.4]

`--consort` (required) names who plays: channel i is the consort's voice i, and the MIDI must use
exactly its channels 0..n-1. Each voice is humanised as its consort row's `profile:` -- who plays
determines how it is humanised (operator ruling 2026-08-24; per voice when the rows differ, ruling
2026-09-15) -- and `--profile` supplies only the STYLE (an "instrument/style" is accepted and its
instrument half not read, as compose's `--humanise`). The style's `melody:` selector is resolved on
the consort's formation (docs/Tier3_Design/nvoice_parts.md S8.1), and each voice's General MIDI
program is its part's instrument's `gm_program`.

The consort also gives each voice its MIDI DIALECT: the instrument mix's `target` (loudness by
velocity or on a CC) and its own switch keys, exactly as compose writes them -- the dynamic curve
for a cc voice, the arms for a keyswitch voice. It does NOT phrase: there is no plan, so no lead or
duck spans and no mix fills or string ring; the note lengths stay the humaniser's. That stays so after
the per-note records (label, shaping, written rest) reach the writer (2026-09-29, the Philharmonia
landing's phase A): the ear released the violin V1 performance through this route unphrased, and a
consort's lead and duck roles need the plan this route does not have.

`--target` was retired 2026-09-29 (the Philharmonia cello landing, phase B) and is refused: one
target for every voice armed a violin's switch keys (36/40) on the Philharmonia cello, whose keys are
24/25, where they sound as full-level C2/E2 notes.

Deterministic: same input + consort + profile -> identical output (A005).
"""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

from common.constants import HUMANISATION_DEFAULT_INTENSITY, HUMANISATION_DEFAULT_STYLE
from common.domain_formation_binding import FormationBinding
from driver_scoring import HumaniseSpec, _effective_humanise_profile, scoring_from_formation
from driver_sidecar import _build_render_curves, _sidecar_profile
from exordium.exordium_writer import _Event, _write_mid
from humanisation.engine import humanise_with_articulation
from humanisation.analysis import phrases_by_bar
from humanisation.voice_profiles import melody_selector
from midi_read import read_midi
from mix.consort import consort_voice_count, load_consort
from retired_target import add_retired_target


def _programs(binding: FormationBinding) -> dict[int, int]:
    """Each voice's General MIDI program: its part's instrument's `gm_program`, read through the scoring
    exactly as compose reads it. Who plays is the consort's; there is no default program (nvoice_parts.md S9.3)."""
    return {v: inst.gm_program for v, inst in scoring_from_formation(binding).assignments.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Humanise a standalone .mid through a consort")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--consort-layout", help="Layout in the canonical consort file.")
    parser.add_argument("--consort", type=str, required=True, metavar="NAME",
                        help="who plays (data/consorts/<name>.yaml): channel i is its voice i, humanised "
                             "as its row's profile and written in its instrument mix's MIDI dialect")
    parser.add_argument("--profile", type=str, default=HUMANISATION_DEFAULT_STYLE, metavar="STYLE",
                        help=f"the humanise style (default {HUMANISATION_DEFAULT_STYLE}); an INSTRUMENT/STYLE "
                             f"is accepted, and its instrument half is not read")
    parser.add_argument("--bars-per-phrase", type=int, default=4)
    parser.add_argument(
        "--intensity", type=float, default=HUMANISATION_DEFAULT_INTENSITY,
        help="expressive intensity in [0, 1]; lower is more restrained "
             f"(default {HUMANISATION_DEFAULT_INTENSITY})",
    )
    add_retired_target(parser)
    args = parser.parse_args()

    assert args.input.exists(), f"input not found: {args.input}"
    read = read_midi(args.input)
    binding, consort_mix = load_consort(args.consort, voice_count=consort_voice_count(args.consort, layout=args.consort_layout), layout=args.consort_layout)
    channels: list[int] = sorted({n.voice for n in read.notes})
    assert channels == list(range(len(consort_mix.mixes))), (
        f"{args.input} plays on channels {channels}, but consort {args.consort!r} binds voices "
        f"{list(range(len(consort_mix.mixes)))}: channel i is voice i -- pick the consort whose voices "
        f"the file's channels are, or re-channel the file")
    spec: HumaniseSpec | None = _effective_humanise_profile(profiles=consort_mix.profiles, profile=args.profile)
    assert spec is not None, "--profile names no style"
    profile = _sidecar_profile(spec if isinstance(spec, str) else list(spec))
    bar_whole: Fraction = Fraction(read.metre[0], read.metre[1])
    total_whole: float = float(
        max(n.onset + n.duration for n in read.notes))
    phrases = phrases_by_bar(
        total_whole=total_whole,
        bar_whole=float(bar_whole),
        bars_per_phrase=args.bars_per_phrase,
    )
    performed, articulation = humanise_with_articulation(
        notes=read.notes,
        base_velocity=read.base_velocity,
        profile=profile,
        metre=read.metre,
        tempo_bpm=read.tempo_bpm,
        bar_length=bar_whole,
        phrases=phrases,
        intensity=args.intensity,
        melody=binding.formation.select(melody_selector(profile)),
    )
    events: list[_Event] = [
        _Event(onset=p.onset, duration=p.duration, pitch=p.pitch,
               channel=p.voice, velocity=p.velocity)
        for p in performed
    ]
    curves = _build_render_curves(dialects=consort_mix.mixes, events=events, articulation_by_voice=articulation)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    _write_mid(
        events=events,
        metre=read.metre,
        home_key=read.home_key,
        path=args.output,
        tempo_bpm=read.tempo_bpm,
        programs=_programs(binding),
        curves=curves,
        dialects=consort_mix.mixes,
    )
    print(
        f"humanised {len(read.notes)} notes "
        f"({read.tempo_bpm} bpm, {read.metre[0]}/{read.metre[1]}, "
        f"{spec}, consort {args.consort}, intensity {args.intensity}) -> {args.output}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
