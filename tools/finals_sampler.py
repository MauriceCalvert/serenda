"""Render a listenable SAMPLER of the retrieved-final vocabulary (data/cadences/bach_finals.json).

The operator curates the vocabulary by EAR: this stamps each quality final as a short two-voice
clip, transposed into one common key so endings compare like-for-like, and lays them end to end
into one multitrack .mid the harpsichord consort can render (tools/reaper_render.py). Per-clip
.mid files and an index (clip -> BWV / metre / start time) accompany it so a clip can be pulled
out or a timestamp scrubbed to.

The pool is the QUALITY filter only -- major, rooted+octave close, distinct, soprano ambit,
stampable, two-voice-clean (cadence_retrieval._appropriate minus the piece-fit metre/subdivision
gates, plus the draw-time gates that do not need the piece). Each clip sounds the two lines the
draw itself would stamp: the landing voices (#0394). It is NOT the piece-eligible set: for a given 2/4 prelude the
exact-metre gate leaves only a couple, so a sampler that respected it would be one clip long. This
shows the whole menu, ordered duple-first so the metres nearest a 2/4 prelude lead.

Not engine code: a curation aid, deterministic (no RNG), reading the frozen vocabulary read-only.
"""
# lawcheck: M008 a curation/rendering script (a reporting-tool opt-out), not engine on the compose path
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from mido import Message, MetaMessage, MidiFile, MidiTrack

from cadence import cadence_retrieval as R
from common.constants import (
    CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES as _MAX_AMBIT,
    CADENCE_RETRIEVAL_MIN_DISTINCTNESS as _MIN_DISTINCT,
)

# F major is the key the operator's prelude is in, so the sampler seats every final there: a
# common key makes the endings comparable, and matches the piece the curation feeds.
_TARGET_TONIC_PC: int = 5          # F
# The bass never sinks below this; the whole gesture is octave-shifted up to clear it (as
# cadence_gesture_render._octave_shift grounds a real close). F2 keeps a harpsichord left hand.
_BASS_FLOOR_MIDI: int = 41
# A moderate audition tempo (quarter-note), and the MIDI tick grid. 84 reads a cadence clearly.
_TEMPO_BPM: int = 84
_TICKS_PER_BEAT: int = 480
# A whole note is four quarter-beats: whole-note onset/duration units -> ticks.
_TICKS_PER_WHOLE: int = _TICKS_PER_BEAT * 4
# Silence between clips so the ear parts them, and a fixed on-velocity (harpsichord is plucked).
_GAP_WHOLE: Fraction = Fraction(1, 2)
_VELOCITY: int = 80
# Metre ordering: the nearer a 2/4 prelude, the earlier the clip. Duple simple first, then the rest.
_METRE_RANK: dict[tuple[int, int], int] = {(2, 4): 0, (2, 2): 1, (4, 4): 2, (4, 2): 3}


@dataclass(frozen=True)
class _Clip:
    bwv: str
    movement_id: int
    metre: tuple[int, int]
    subdivision: float
    hi: tuple[tuple[Fraction, Fraction, int], ...]
    lo: tuple[tuple[Fraction, Fraction, int], ...]


def _quality(entry: dict) -> bool:
    """The quality gates: a real, singable, stampable two-voice major final that closes on a
    rooted tonic octave -- `_appropriate` minus its piece-fit metre/subdivision gates, plus the
    draw-time gates on the lines the draw would stamp (a distinct landing pair, the grid, fit, no
    unwarranted chromatic). `_lands` is left out: it needs the piece's own running subdivision."""
    stored: bool = (
        entry["mode"] == "major"
        and entry["final_pc_lo"] == entry["tonic_pc"]
        and entry["final_pc_hi"] == entry["tonic_pc"]
        and entry["distinctness"] >= _MIN_DISTINCT
        and entry["hi_range"] <= _MAX_AMBIT
    )
    lines: tuple | None = R._two_voice_lines(entry)
    return (
        stored
        and lines is not None
        and R._pair_is_distinct(entry, lines)
        and R._composable_on_grid(lines)
        and R._lines_fit(lines)
        and R._no_unwarranted_chromatic(lines, mode=entry["mode"], tonic_pc=entry["tonic_pc"])
    )


def _seated(entry: dict) -> _Clip:
    """One entry transposed to F and octave-seated so its lowest note clears the bass floor,
    both voices shifted as one (Bach's spacing and internal intervals preserved)."""
    delta_pc: int = (_TARGET_TONIC_PC - entry["tonic_pc"]) % 12
    lines: tuple | None = R._two_voice_lines(entry)
    assert lines is not None, f"BWV {entry['bwv']} has no two-voice pair; _quality admits only pairs"
    hi, lo = lines
    lowest: int = min(m for _o, _d, m in (*hi, *lo)) + delta_pc
    # Smallest whole-octave lift that clears the floor (ceil((floor - lowest) / 12) octaves).
    shift: int = max(0, -(-(_BASS_FLOOR_MIDI - lowest) // 12)) * 12
    t: int = delta_pc + shift
    return _Clip(
        bwv=entry["bwv"], movement_id=entry["movement_id"],
        metre=(entry["metre"][0], entry["metre"][1]), subdivision=float(entry["subdivision"]),
        hi=tuple((o, d, m + t) for o, d, m in hi),
        lo=tuple((o, d, m + t) for o, d, m in lo),
    )


def _clip_whole_span(clip: _Clip) -> Fraction:
    """The clip's length in whole notes: the last note-end rounded up to a whole bar, so a clip
    fills complete bars and the gap sits on a bar line."""
    end: Fraction = max((o + d for o, d, _m in (*clip.hi, *clip.lo)), default=Fraction(0))
    bar_whole: Fraction = Fraction(clip.metre[0], clip.metre[1])  # bar length in whole notes
    bars: int = int(-(-end // bar_whole)) if bar_whole else 1  # ceil
    return bar_whole * max(bars, 1)


def _emit_voice(track: MidiTrack, line: tuple[tuple[Fraction, Fraction, int], ...],
                base_whole: Fraction, channel: int) -> None:
    """Append one voice's note on/off events to *track*, offset by *base_whole* whole notes.
    Events are written absolute-tick then the track is delta-encoded by the caller."""
    for onset, dur, midi in line:
        on: int = int((base_whole + onset) * _TICKS_PER_WHOLE)
        off: int = int((base_whole + onset + dur) * _TICKS_PER_WHOLE)
        track.append(Message("note_on", note=midi, velocity=_VELOCITY, time=on, channel=channel))
        track.append(Message("note_off", note=midi, velocity=0, time=off, channel=channel))


def _delta_encode(track: MidiTrack) -> MidiTrack:
    """Sort a track's absolute-time events and rewrite `.time` as deltas (mido's wire format).
    note_off sorts before note_on at the same tick so a zero-length rest never swallows a note."""
    head = [m for m in track if m.is_meta and m.time == 0]
    body = [m for m in track if not (m.is_meta and m.time == 0)]
    body.sort(key=lambda m: (m.time, 0 if m.type == "note_off" else 1))
    out = MidiTrack()
    out.extend(head)
    prev: int = 0
    for m in body:
        d: int = m.time - prev
        prev = m.time
        out.append(m.copy(time=max(d, 0)))
    return out


def build(pool: list[_Clip], out_mid: Path, out_dir: Path, index: Path) -> None:
    """Write the combined multitrack sampler .mid, per-clip .mid files, and the index."""
    mf = MidiFile(ticks_per_beat=_TICKS_PER_BEAT)
    hi_track = MidiTrack()
    lo_track = MidiTrack()
    tempo_us: int = int(60_000_000 / _TEMPO_BPM)
    hi_track.append(MetaMessage("set_tempo", tempo=tempo_us, time=0))
    hi_track.append(MetaMessage("track_name", name="hi", time=0))
    lo_track.append(MetaMessage("track_name", name="lo", time=0))
    mf.tracks.extend([hi_track, lo_track])

    per_clip_dir: Path = out_dir / "clips"
    per_clip_dir.mkdir(parents=True, exist_ok=True)

    lines: list[str] = ["# clip  start(mm:ss)  BWV  metre  subdiv  movement"]
    cursor: Fraction = Fraction(0)
    for i, clip in enumerate(pool, start=1):
        start_sec: float = float(cursor) * 4 * 60 / _TEMPO_BPM
        _emit_voice(hi_track, clip.hi, cursor, channel=0)
        _emit_voice(lo_track, clip.lo, cursor, channel=1)
        # per-clip file (its own tempo, seated at bar 0)
        cf = MidiFile(ticks_per_beat=_TICKS_PER_BEAT)
        h, l = MidiTrack(), MidiTrack()
        h.append(MetaMessage("set_tempo", tempo=tempo_us, time=0))
        _emit_voice(h, clip.hi, Fraction(0), channel=0)
        _emit_voice(l, clip.lo, Fraction(0), channel=1)
        cf.tracks.extend([_delta_encode(h), _delta_encode(l)])
        cf.save(str(per_clip_dir / f"final_{i:03d}_BWV{clip.bwv}_{clip.metre[0]}-{clip.metre[1]}.mid"))
        lines.append(
            f"{i:3d}  {int(start_sec)//60:02d}:{int(start_sec)%60:02d}  "
            f"BWV{clip.bwv}  {clip.metre[0]}/{clip.metre[1]}  {clip.subdivision:g}  mv{clip.movement_id}")
        cursor = cursor + _clip_whole_span(clip) + _GAP_WHOLE

    mf.tracks[0] = _delta_encode(hi_track)
    mf.tracks[1] = _delta_encode(lo_track)
    mf.save(str(out_mid))
    index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    total_sec: float = float(cursor) * 4 * 60 / _TEMPO_BPM
    print(f"clips: {len(pool)}   combined: {out_mid}   length ~{int(total_sec)//60}:{int(total_sec)%60:02d}")
    print(f"per-clip: {per_clip_dir}   index: {index}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Render a sampler of the Bach-finals vocabulary.")
    ap.add_argument("--out", type=Path, default=Path("d:/downloads/serenda/bach_finals_sampler"),
                    help="output directory")
    ap.add_argument("--limit", type=int, default=None, help="cap the number of clips (duple-first)")
    args = ap.parse_args()

    def _bwv_key(bwv: str) -> tuple[int, str]:
        """BWV numbers may carry a suffix ('819a'): sort by the leading integer then the string."""
        digits: str = "".join(c for c in bwv if c.isdigit())
        return (int(digits) if digits else 0, bwv)

    pool: list[_Clip] = [_seated(e) for e in R._library() if _quality(e)]
    pool.sort(key=lambda c: (_METRE_RANK.get(c.metre, 9), c.metre, _bwv_key(c.bwv), c.movement_id))
    if args.limit is not None:
        pool = pool[: args.limit]
    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    build(pool, out_dir / "bach_finals_sampler.mid", out_dir, out_dir / "index.txt")


if __name__ == "__main__":
    main()
