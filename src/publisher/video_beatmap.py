"""The beatmap that puts the score video's cursor on the bundle's FLAC (publish ``--video``).

ly2video times its cursor from LilyPond's MIDI of the engraving, which plays at the score's
metronome mark. The bundle's FLAC is the PERFORMANCE: it is rendered from the ``.human.mid``
(humanised timing, the cadential slow-down). A ly2video BEATMAP (upstream
``doc/beatmap-files.md``: one line per beat, each with its own tempo) re-times LilyPond's MIDI so
that every score quarter and the first attack fall where the performance plays them. It is built from the two MIDI
files the bundle already carries, never from the audio:

- the ``.mid`` gives each played note's SCORE position in quarters (tick / ticks per quarter);
- the ``.human.mid`` gives the same note's PERFORMANCE time in seconds (through its tempo map).

The two are paired by (channel, pitch, order of occurrence): within one channel two notes of one
pitch never trade places, while a rolled or jittered chord may reorder its notes in time -- so
the pairing never reads the order of a chord. Counts must match exactly, key by key: anything
else means the files are not one compose's score and performance, and the video is refused.
Each distinct score onset's performance time is the median of its notes'; a quarter with no
onset is interpolated between its neighbours. Quarter 0 is the common origin of the score,
video and FLAC. An opening rest is timed from that origin to the first performed attack.

Readers keep Serenda's played-note contract (``midi.midi_played``): a keyswitch arm in the
``.human.mid`` is not a note. LilyPond's MIDI is foreign, so its reader keeps ``velocity > 0``.
"""

import bisect
import math
import statistics
from collections import defaultdict
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import mido

from midi.midi_played import is_played_note_on

# A score that sounds at quarter zero tolerates a small delay in its opening attack
# (measured within 15 ms, 2026-10-05). A scored rest uses the performance's own timing.
_MAX_LEAD_S: float = 0.1
_SECONDS_PER_MINUTE: float = 60.0
_MINUTES_PER_HOUR: int = 60

Onset = tuple[int, int, Fraction]          # (channel, pitch, score quarter)
Played = tuple[int, int, float]            # (channel, pitch, performance seconds)
Anchor = tuple[Fraction, float]            # (score quarter, performance seconds)


def _foreign_note_on(msg: mido.Message) -> bool:
    """A sounding note_on in MIDI Serenda did not write (LilyPond's): any positive velocity."""
    return msg.type == "note_on" and msg.velocity > 0


def score_onsets(path: Path, *, serenda: bool = True) -> tuple[list[Onset], Fraction]:
    """Every played note of ``path`` as (channel, pitch, quarter), and the file's end in quarters.
    ``serenda`` False reads foreign MIDI (LilyPond's) by velocity alone."""
    played: Callable[[mido.Message], bool] = is_played_note_on if serenda else _foreign_note_on
    midi = mido.MidiFile(path)
    tick: int = 0
    onsets: list[Onset] = []
    for msg in mido.merge_tracks(midi.tracks):
        tick += msg.time
        if played(msg):
            onsets.append((msg.channel, msg.note, Fraction(tick, midi.ticks_per_beat)))
    assert onsets, f"{path} plays no note: nothing to put a score video on"
    return onsets, Fraction(tick, midi.ticks_per_beat)


def performance_onsets(path: Path) -> list[Played]:
    """Every played note of a Serenda ``.human.mid`` as (channel, pitch, seconds)."""
    seconds: float = 0.0
    played: list[Played] = []
    for msg in mido.MidiFile(path):          # playback order; msg.time is in seconds
        seconds += msg.time
        if is_played_note_on(msg):
            played.append((msg.channel, msg.note, seconds))
    return played


def _by_note(rows: list[Onset] | list[Played]) -> dict[tuple[int, int], list]:
    """Each (channel, pitch)'s times, in order."""
    grouped: dict[tuple[int, int], list] = defaultdict(list)
    for channel, pitch, when in rows:
        grouped[(channel, pitch)].append(when)
    return {key: sorted(times) for key, times in grouped.items()}


def quarter_anchors(score: list[Onset], performance: list[Played]) -> list[Anchor]:
    """(score quarter, performance seconds) for every distinct score onset, origin pinned to (0, 0)."""
    assert len(score) == len(performance), (
        f"the .mid plays {len(score)} notes but the .human.mid {len(performance)}: they are not one "
        f"compose's score and performance, so no beatmap can sync them -- publish both from one compose")
    by_score, by_played = _by_note(score), _by_note(performance)
    for key in sorted(set(by_score) | set(by_played)):
        assert len(by_score.get(key, [])) == len(by_played.get(key, [])), (
            f"channel {key[0]} pitch {key[1]} sounds {len(by_score.get(key, []))} times in the .mid but "
            f"{len(by_played.get(key, []))} in the .human.mid: the performance does not play the score's "
            f"notes -- publish both from one compose")
    seconds: dict[Fraction, list[float]] = defaultdict(list)
    for key, quarters in by_score.items():
        for quarter, when in zip(quarters, by_played[key]):
            seconds[quarter].append(when)
    anchors: list[Anchor] = [(q, statistics.median(seconds[q])) for q in sorted(seconds)]
    assert len(anchors) >= 2, f"the score has {len(anchors)} onsets: video sync needs at least two"
    first_quarter, first_seconds = anchors[0]
    origin: Anchor = (Fraction(0), 0.0)
    if first_quarter > 0:
        assert min(seconds[first_quarter]) > 0, (
            f"the score rests until quarter {first_quarter}, but its first notes already sound at "
            "the performance's zero")
        return [origin, *anchors]
    assert first_seconds <= _MAX_LEAD_S, (
        f"the performance first sounds {first_seconds:.3f} s after its zero (limit {_MAX_LEAD_S} s): the "
        "cursor would run ahead of the FLAC -- the .human.mid must start at its zero")
    return [origin, *anchors[1:]]


def performance_time(quarter: Fraction, anchors: list[Anchor]) -> float:
    """Seconds at which the performance reaches ``quarter``: linear between anchors, the last
    segment's pace past the final onset."""
    i: int = min(max(bisect.bisect_right([q for q, _s in anchors], quarter), 1), len(anchors) - 1)
    (q0, s0), (q1, s1) = anchors[i - 1], anchors[i]
    return s0 + (s1 - s0) * float((quarter - q0) / (q1 - q0))


def _timestamp(seconds: float) -> str:
    """H:MM:SS.mmm, the beatmap's timestamp field."""
    minutes, secs = divmod(seconds, _SECONDS_PER_MINUTE)
    hours, minutes = divmod(int(minutes), _MINUTES_PER_HOUR)
    return f"{hours}:{minutes:02d}:{secs:06.3f}"


def beatmap_lines(anchors: list[Anchor], end: Fraction, *, first_onset: Fraction) -> list[str]:
    """Tempo spans between score quarters, split at the first attack if it falls between quarters.
    The tempo is spans per minute. The last line marks the end without a tempo."""
    quarters: list[Fraction] = sorted({Fraction(k) for k in range(math.ceil(end) + 1)} | {first_onset})
    at: list[float] = [performance_time(q, anchors) for q in quarters]
    lines: list[str] = []
    for k, (quarter, next_quarter) in enumerate(zip(quarters, quarters[1:]), start=1):
        span: float = at[k] - at[k - 1]
        assert span > 0, f"span from quarter {quarter} lasts {span:.4f} s in the performance: no tempo can play it"
        length: Fraction = next_quarter - quarter
        lines.append(f"Q{k} 1 {k} 1 {_timestamp(at[k - 1])} "
                     f"{length.numerator} {length.denominator} {_SECONDS_PER_MINUTE / span:.6f}")
    last: int = len(quarters)
    return [*lines, f"Q{last} 1 {last} 1 {_timestamp(at[-1])} 1 1"]


def write_beatmap(*, mid: Path, human_mid: Path, out: Path) -> None:
    """Write ``out``, the beatmap syncing the engraving's MIDI to ``human_mid``'s performance."""
    score, end = score_onsets(mid)
    anchors: list[Anchor] = quarter_anchors(score, performance_onsets(human_mid))
    lines: list[str] = beatmap_lines(anchors, end, first_onset=score[0][2])
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def assert_same_timeline(*, mid: Path, lilypond_midi: Path,
                         ornament_attacks: frozenset[Fraction] | set[Fraction] = frozenset()) -> None:
    """Refuse a video whose engraving does not keep the score's time: LilyPond's MIDI of the ``.ly``
    must start notes at exactly the quarters the bundle's ``.mid`` does, or the beatmap (built on
    the ``.mid``) would re-time the wrong beats. Subtract only the extra attacks explicitly
    realised from written ornament signs. They still contribute to the performance beatmap."""
    ours: set[Fraction] = {q for _c, _p, q in score_onsets(mid)[0]}
    theirs: set[Fraction] = {q for _c, _p, q in score_onsets(lilypond_midi, serenda=False)[0]}
    ours -= ornament_attacks
    assert ours == theirs, (
        f"the engraving's MIDI and the .mid disagree on onsets: only in the .mid "
        f"{sorted(ours - theirs)[:5]}, only in LilyPond's {sorted(theirs - ours)[:5]} -- the .ly does not "
        f"keep the score's time, so the video cannot be synced")
