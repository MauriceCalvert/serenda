"""Emit gesture-first subjects (product A) as bare .mid + the Session-1 prediction summary.

Composes a batch via counterpoint.gesture_compose and renders each subject as a bare single-line
.mid for the ear gate (unhumanised WIP audition is enough, per the operator). Prints the Session-1
predictions so a run CONFIRMS what was designed (way_of_working.md): the head cell is restated,
long notes sit on the beat grid, and the subject ends broadened on a chord tone of the frame's final
slot (never mid-run) -- the slot the DCP sweep solves over, so a render here is what the complex
library holds.

Run with the worktree venv (never a bare .cmd):
    .venv\\Scripts\\python.exe tools\\gesture_subjects.py --count 20 --bars 2 --out <dir>
"""
import argparse
import random
import sys
from fractions import Fraction
from pathlib import Path

import mido

from counterpoint.gesture_compose import compose_batch
from counterpoint.gesture_rhythm import RhythmSource
from midi.subject_writer_shared import TICKS_PER_QUARTER, TICKS_PER_WHOLE
from subject_generator.subject_dcp_bridge import arrival_degrees_for
from subject_generator.subject_dcp_brief import build_search_brief, sweep_head_rhythm_policy
from subject_generator.subject_dcp_harmony import build_harmonic_skeleton
from theory.harmony_realise import realise_statement_voices
from theory.leading_tone import leading_tone_alterations

_ANCHOR_OCT: int = 3
_BEAT: Fraction = Fraction(1, 4)
_LONG: Fraction = Fraction(1, 8)


def _render(subject, path: Path) -> None:
    """A bare single-line .mid of the subject (spelled, leading-tone raise applied)."""
    alt = list(subject.alteration) if subject.alteration else leading_tone_alterations(
        list(subject.degrees), list(subject.pitch_levels), subject.home_key)
    notes = realise_statement_voices(
        voices=[(list(subject.degrees), list(subject.durations),
                 list(subject.pitch_levels), _ANCHOR_OCT, alt)],
        key=subject.home_key, metre=subject.metre)
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    prev = 0
    for note in notes:
        on = int(note.onset * TICKS_PER_WHOLE)
        off = int((note.onset + note.duration) * TICKS_PER_WHOLE)
        track.append(mido.Message("note_on", note=note.pitch, velocity=72, time=on - prev))
        prev = on
        track.append(mido.Message("note_off", note=note.pitch, velocity=0, time=off - prev))
        prev = off
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def _restates_head(pls: tuple[int, ...]) -> bool:
    """The head's first 3-note cell (its two intervals) recurs later, non-overlapping."""
    if len(pls) < 6:
        return False
    deltas = [pls[i + 1] - pls[i] for i in range(len(pls) - 1)]
    head = (deltas[0], deltas[1])
    return any((deltas[i], deltas[i + 1]) == head for i in range(3, len(deltas) - 1))


def _arrival_degrees(*, bars: int, key: str, seed: int) -> frozenset[int]:
    """The degrees the sweep's composer lets a subject of this frame arrive on: the final slot of the
    bar-rate skeleton the DCP sweep solves over (1 bar: the tonic triad; 2 bars: I then V, the
    dominant triad)."""
    brief = build_search_brief(mode="minor" if key.endswith("m") else "major", seed=seed,
                               length_bars=bars, metre=(4, 4), harmonic_rhythm="bar")
    skeleton = build_harmonic_skeleton(brief=brief, length_bars=bars, rng=random.Random(seed))
    return arrival_degrees_for(skeleton[-1])


def _summary(subjects: list, arrival: frozenset[int]) -> None:
    n = len(subjects)
    assert n, "no subjects composed"
    restated = sum(_restates_head(s.pitch_levels) for s in subjects) / n
    ambitus = sum(max(s.pitch_levels) - min(s.pitch_levels) for s in subjects) / n
    arrived = sum(1 for s in subjects
                  if s.degrees[-1] in arrival and s.durations[-1] >= Fraction(1, 8)) / n
    long_on, long_tot = 0, 0
    for s in subjects:
        at = Fraction(0)
        for dur in s.durations:
            if dur >= _LONG:
                long_tot += 1
                long_on += 1 if (at % _BEAT) == 0 else 0
            at += dur
    # L016 exemption: a CLI's deliberate stdout summary (as wt.py annotates).
    print(f"composed {n} subjects", file=sys.stdout)
    print(f"  head cell restated:        {restated:.2f}", file=sys.stdout)
    print(f"  ends broadened on {sorted(arrival)}: {arrived:.2f}", file=sys.stdout)
    print(f"  long notes on the beat:    {long_on / long_tot:.2f}" if long_tot else "  (no long notes)",
          file=sys.stdout)
    print(f"  mean ambitus (diatonic):   {ambitus:.1f}", file=sys.stdout)
    longest = [max(s.durations) for s in subjects]
    held = sum(1 for d in longest if d >= Fraction(1, 2)) / n
    rests = sum(1 for s in subjects if s.sounding is not None) / n
    print(f"  longest value >= a minim:  {held:.2f}", file=sys.stdout)
    print(f"  subjects that rest:        {rests:.2f}", file=sys.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description="Emit gesture-first product-A subjects as .mid.")
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--bars", type=int, default=2)
    parser.add_argument("--key", default="C", help="home key, e.g. C or Am")
    parser.add_argument("--archetype", default="mixed")
    parser.add_argument("--opening-degree", type=int, default=1)
    parser.add_argument("--seed", type=int, default=1000)
    parser.add_argument(
        "--rhythm", choices=["inventions", "canon"], default="inventions",
        help="which mined rhythm table the composer draws its duration window, seam breath and "
             "close arrival from; `canon` reads data/mined/_corpus/canon_rhythm.yaml, so a subject "
             "may hold a minim and rest at its seam (canon_breathing_solution.md Stage A)")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    arrival = _arrival_degrees(bars=args.bars, key=args.key, seed=args.seed)
    subjects = compose_batch(n=args.count, metre=(4, 4), n_bars=args.bars, home_key=args.key,
                             opening_degree=args.opening_degree, archetype=args.archetype,
                             seed=args.seed,
                             rhythm=RhythmSource(name=args.rhythm, metre=(4, 4)),
                             arrival_degrees=arrival,
                             head_rhythm_policy=sweep_head_rhythm_policy(length_bars=args.bars))
    out = Path(args.out)
    for i, subject in enumerate(subjects):
        _render(subject, out / f"gesture_{args.key}_{args.bars}bar_seed{args.seed}_{i:02d}.mid")
    _summary(subjects, arrival)
    print(f"rendered {len(subjects)} .mid -> {out}", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
