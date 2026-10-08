# lawcheck: M008 a demo/report CLI -- one flat sequence of independent renderings printed and written as one
# audition file; cutting it at a statement count would scatter them away from the file they build.

"""Compose toccata subjects + countersubjects and write them for the ear (src/paired_ideas).

    .venv\\Scripts\\python.exe tools\\paired_ideas_demo.py [--key Cm] [--metre 4/4] [--seeds 1 2 3]
                                                             [--variations 3] [--out output/paired_ideas]

Per seed, one `.mid` and one `.note` (the .note columns of `midi.subject_writer_midi`), holding in order, a bar of
silence apart: the LINE (head, head, countersubject); `--variations` variations of the HEAD; `--variations` of the
COUNTERSUBJECT. A text summary per seed goes to stdout: degrees and values of each part, and of each variation the
intervals it changed. `output/` is scratch (CLAUDE.md, Documentation). Exit code 0 always.
"""
from __future__ import annotations

import argparse
import random
from fractions import Fraction
from pathlib import Path

import mido

from analysis.io.corpus_reader import pitch_name
from counterpoint.gesture_legal import realise
from theory.metre import bar_length
from paired_ideas.paired_compose import PairedSubject, compose_paired_subject
from paired_ideas.paired_idea import Idea, degree_at
from paired_ideas.paired_rules import PairedRules, load_rules
from paired_ideas.paired_vary import vary

_TICKS_PER_QUARTER: int = 480
_TEMPO_BPM: int = 76
_VELOCITY: int = 80
_VARIATION_SALT: int = 7919      # the variations' stream is the seed's, offset so it never replays the compose's


def _notes(idea: Idea, first_degree: int, key: str, metre: tuple[int, int], at: Fraction) -> list[tuple]:
    """(onset, midi, value) for an idea realised from its own first note, starting at *at* (after its lead)."""
    rel: tuple[int, ...] = tuple(lv - idea.levels[0] for lv in idea.levels)
    degrees: tuple[int, ...] = tuple(degree_at(first_degree, lv) for lv in idea.levels)
    midi, _alt = realise(degrees, rel, idea.values, key, metre)
    onsets: list[Fraction] = [at + idea.lead + sum(idea.values[:i], Fraction(0)) for i in range(len(idea.values))]
    return [(o, m, v) for o, m, v in zip(onsets, midi, idea.values)]


def _audition(subject: PairedSubject, rules: PairedRules, n: int, rng: random.Random) -> tuple[list[tuple], list[str]]:
    """The audition sequence and its text: the line, then n head variations, then n countersubject variations."""
    key, metre, first = subject.key, subject.metre, subject.first_degree
    bar: Fraction = bar_length(metre=metre)
    at: Fraction = subject.start_in_bar
    notes: list[tuple] = _notes(subject.line, first, key, metre, at)
    text: list[str] = [f"line      {_describe(subject.line, first)}"]
    at = (at + subject.line.length) // bar * bar + 2 * bar
    for name, idea in (("head", subject.head), ("cs", subject.cs)):
        text.append(f"{name:<9} {_describe(idea, first)}")
        for i in range(n):
            varied: Idea | None = vary(idea, rules, first, key, metre, rng)
            text.append(f"  {name} v{i + 1}  " + ("REFUSED (no legal variation)" if varied is None else
                                                _changes(idea, varied)))
            if varied is None:
                continue
            notes += _notes(varied, first, key, metre, at + subject.start_in_bar)
            at = (at + subject.start_in_bar + varied.length) // bar * bar + bar
    return notes, text


def _describe(idea: Idea, first: int) -> str:
    degrees: str = " ".join(str(degree_at(first, lv)) for lv in idea.levels)
    return f"degrees {degrees} | values {' '.join(str(v) for v in idea.values)}"


def _changes(source: Idea, varied: Idea) -> str:
    marks: list[str] = [f"{b:+d}" if a == b else f"[{a:+d}>{b:+d}]" for a, b in zip(source.intervals, varied.intervals)]
    lead: str = f" (first value halved, lead {varied.lead})" if varied.lead != source.lead else ""
    return "intervals " + " ".join(marks) + lead


def _write_mid(notes: list[tuple], metre: tuple[int, int], key: str, path: Path) -> None:
    mid = mido.MidiFile(type=1, ticks_per_beat=_TICKS_PER_QUARTER)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(_TEMPO_BPM), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=metre[0], denominator=metre[1], time=0))
    meta.append(mido.MetaMessage("key_signature", key=key, time=0))
    mid.tracks.append(meta)
    events: list[tuple[int, int, mido.Message]] = []
    for onset, pitch, value in notes:
        on: int = int(onset * 4 * _TICKS_PER_QUARTER)
        off: int = int((onset + value) * 4 * _TICKS_PER_QUARTER)
        events.append((on, 1, mido.Message("note_on", note=pitch, velocity=_VELOCITY, time=0)))
        events.append((off, 0, mido.Message("note_off", note=pitch, velocity=0, time=0)))
    track = mido.MidiTrack()
    previous: int = 0
    for tick, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - previous))
        previous = tick
    mid.tracks.append(track)
    mid.save(str(path))


def _write_note(notes: list[tuple], metre: tuple[int, int], path: Path) -> None:
    bar: Fraction = bar_length(metre=metre)
    beat: Fraction = Fraction(1, metre[1])
    rows: list[str] = ["offset,midi,duration,track,bar,beat,pitch"]
    for onset, pitch, value in sorted(notes):
        rows.append(f"{float(onset):g},{pitch},{float(value):g},1,{int(onset // bar) + 1},"
                    f"{float(onset % bar / beat) + 1:.2f},{pitch_name(pitch)}")
    path.write_text("\n".join(rows), encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--key", default="Cm", help="a serenda key string: C, Cm, F#m ...")
    parser.add_argument("--metre", default="4/4")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--variations", type=int, default=3)
    parser.add_argument("--out", type=Path, default=Path("output/paired_ideas"))
    args = parser.parse_args()
    num, den = (int(x) for x in args.metre.split("/"))
    rules: PairedRules = load_rules()
    args.out.mkdir(parents=True, exist_ok=True)
    for seed in args.seeds:
        subject: PairedSubject = compose_paired_subject(rules, args.key, (num, den), seed)
        notes, text = _audition(subject, rules, args.variations, random.Random(seed + _VARIATION_SALT))
        stem: str = f"paired_ideas_{args.key}_{seed}"
        _write_mid(notes, (num, den), args.key, args.out / f"{stem}.mid")
        _write_note(notes, (num, den), args.out / f"{stem}.note")
        print(f"## {stem}: first degree {subject.first_degree}, starts at {subject.start_in_bar} of its bar, "
              f"countersubject at +{subject.cs_onset}")
        print("\n".join(text))


if __name__ == "__main__":
    main()
