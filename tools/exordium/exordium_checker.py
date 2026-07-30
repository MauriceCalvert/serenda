"""Automated exordium quality checker -- Bob's ear as code.

Reads .note files and reports all counterpoint faults between voices
in the answer+CS span (bars 3+).

Usage:
    python tools/exordium/exordium_checker.py output/exordium/invention_C_*.note
"""
import csv
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Note:
    offset: float
    midi: int
    duration: float
    track: int
    bar: int
    beat: float
    pitch: str


# The consonant interval classes as pitch classes: unison, minor/major third,
# fourth, fifth, minor/major sixth. The test reduces mod 12, so the compounds
# (octave, tenth, ...) fall out of the same set.
CONSONANT_SEMITONES: frozenset[int] = frozenset({0, 3, 4, 5, 7, 8, 9})


def _is_consonant(semitones: int) -> bool:
    """True if the absolute semitone interval (mod 12) is consonant."""
    return (abs(semitones) % 12) in CONSONANT_SEMITONES


def _is_perfect(semitones: int) -> bool:
    """True if the interval is a perfect unison, fifth, or octave."""
    return (abs(semitones) % 12) in {0, 7}


def _is_strong_beat(beat: float) -> bool:
    """Beats 1 and 3 in 4/4."""
    return beat in (1.0, 3.0)


def load_notes(path: Path) -> list[Note]:
    text: str = path.read_text(encoding="ascii")
    reader = csv.DictReader(text.strip().splitlines())
    notes: list[Note] = []
    for row in reader:
        notes.append(Note(
            offset=float(row["offset"]),
            midi=int(row["midi"]),
            duration=float(row["duration"]),
            track=int(row["track"]),
            bar=int(row["bar"]),
            beat=float(row["beat"]),
            pitch=row["pitch"],
        ))
    return notes


def _note_sounding_at(notes: list[Note], track: int, offset: float) -> Note | None:
    """Return the note sounding at offset in the given track, or None."""
    for n in notes:
        if n.track == track and n.offset <= offset < n.offset + n.duration:
            return n
    return None


def check(path: Path) -> list[str]:
    """Return list of fault descriptions. Empty = clean."""
    notes: list[Note] = load_notes(path=path)
    faults: list[str] = []

    # Only check bars 3+ (answer+CS span)
    two_voice_notes: list[Note] = [n for n in notes if n.bar >= 3]
    if not two_voice_notes:
        return ["No notes in bars 3+"]

    tracks: set[int] = {n.track for n in two_voice_notes}
    if len(tracks) < 2:
        return ["Only one track in bars 3+"]

    # Collect all strong-beat offsets in bars 3+
    strong_offsets: list[float] = sorted({
        n.offset for n in two_voice_notes if _is_strong_beat(beat=n.beat)
    })

    prev_t0_midi: int | None = None
    prev_t1_midi: int | None = None

    for offset in strong_offsets:
        t0: Note | None = _note_sounding_at(notes=two_voice_notes, track=0, offset=offset)
        t1: Note | None = _note_sounding_at(notes=two_voice_notes, track=1, offset=offset)
        if t0 is None or t1 is None:
            continue

        interval_st: int = abs(t0.midi - t1.midi)
        bar_beat: str = f"bar {t0.bar} beat {t0.beat:.0f}"

        # 1. Strong-beat dissonance
        if not _is_consonant(semitones=interval_st):
            faults.append(
                f"DISSONANCE {bar_beat}: {t0.pitch}({t0.midi}) vs {t1.pitch}({t1.midi}) "
                f"= {interval_st} semitones"
            )

        # 2. Unison on strong beat
        if t0.midi == t1.midi:
            faults.append(
                f"UNISON {bar_beat}: both voices at {t0.pitch}({t0.midi})"
            )

        # 3. Voice crossing (track 0 should be above track 1)
        if t0.midi < t1.midi:
            faults.append(
                f"CROSSING {bar_beat}: track0 {t0.pitch}({t0.midi}) "
                f"below track1 {t1.pitch}({t1.midi})"
            )

        # 4. Parallel perfect intervals
        if prev_t0_midi is not None and prev_t1_midi is not None:
            prev_interval: int = abs(prev_t0_midi - prev_t1_midi)
            if (
                _is_perfect(semitones=prev_interval)
                and _is_perfect(semitones=interval_st)
                and (prev_interval % 12) == (interval_st % 12)
            ):
                both_up: bool = (
                    t0.midi > prev_t0_midi and t1.midi > prev_t1_midi
                )
                both_down: bool = (
                    t0.midi < prev_t0_midi and t1.midi < prev_t1_midi
                )
                if both_up or both_down:
                    kind: str = "5ths" if (interval_st % 12) == 7 else "8ves"
                    faults.append(
                        f"PARALLEL {kind} into {bar_beat}: "
                        f"{prev_t0_midi}->{t0.midi} vs {prev_t1_midi}->{t1.midi}"
                    )

        prev_t0_midi = t0.midi
        prev_t1_midi = t1.midi

    # 5. Register gap
    t0_notes: list[Note] = [n for n in two_voice_notes if n.track == 0]
    t1_notes: list[Note] = [n for n in two_voice_notes if n.track == 1]
    if t0_notes and t1_notes:
        t0_min: int = min(n.midi for n in t0_notes)
        t0_max: int = max(n.midi for n in t0_notes)
        t1_min: int = min(n.midi for n in t1_notes)
        t1_max: int = max(n.midi for n in t1_notes)
        t0_range: int = t0_max - t0_min
        t1_range: int = t1_max - t1_min
        if t0_range > 19:
            faults.append(f"RANGE track0: {t0_range} semitones ({t0_min}-{t0_max})")
        if t1_range > 19:
            faults.append(f"RANGE track1: {t1_range} semitones ({t1_min}-{t1_max})")
        # Check for excessive gap between voices
        gap: int = t0_min - t1_max
        if gap > 12:
            faults.append(f"GAP: {gap} semitones between lowest track0 and highest track1")

    # 6. Oscillation in each track
    for track_id in sorted(tracks):
        track_notes: list[Note] = sorted(
            [n for n in two_voice_notes if n.track == track_id],
            key=lambda n: n.offset,
        )
        midis: list[int] = [n.midi for n in track_notes]
        for k in range(len(midis) - 2):
            if midis[k] == midis[k + 2]:
                n0: Note = track_notes[k]
                n2: Note = track_notes[k + 2]
                faults.append(
                    f"OSCILLATION track{track_id} bar {n0.bar}: "
                    f"{n0.pitch}->{track_notes[k+1].pitch}->{n2.pitch}"
                )

    return faults


def main() -> None:
    """The CLI report. Its prints name their stream explicitly: this is a
    report tool whose output IS stdout, not library instrumentation that
    should have gone to logging (L016's `file=` exemption)."""
    paths: list[Path] = [Path(a) for a in sys.argv[1:]]
    if not paths:
        paths = sorted(Path("output/exordium").glob("*.note"))
    all_clean: bool = True
    for p in paths:
        faults: list[str] = check(path=p)
        if faults:
            all_clean = False
            print(f"\n{p.name}: {len(faults)} fault(s)", file=sys.stdout)
            for f in faults:
                print(f"  {f}", file=sys.stdout)
        else:
            print(f"{p.name}: CLEAN", file=sys.stdout)
    if all_clean:
        print("\nAll files clean.", file=sys.stdout)


if __name__ == "__main__":
    main()
