"""Falsifiable tests for the publisher's score video (publish --video): the beatmap that syncs the
cursor to the FLAC (publisher.video_beatmap), the letterbox's crop parsing and band
(publisher.video_letterbox), the CLI refusal of --video without --publish, and the vendored
midi-rubato port (run as a separate process, as the publisher runs ly2video: never imported).

Every validator ships fixtures it must REJECT: a performance with a note missing, a performance
playing another pitch, a performance missing the score's opening rest, a late-starting performance, an
engraving whose MIDI moves an onset, a cropdetect log with no report or a band off the frame.
Nothing here runs LilyPond, ffmpeg or REAPER.
"""

import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mido
import pytest

from common.constants import KEYSWITCH_VELOCITY, VIDEO_HEIGHT_PX
from publisher import video_beatmap, video_letterbox
from tests.genre_fixture import a_composable_genre

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose import _build_parser  # noqa: E402
from compose_flac import assert_video_request  # noqa: E402

_TPB: int = 480
_TEMPO_US: int = 500_000                 # 120 quarters a minute: one second = 2 quarters
_TICKS_PER_S: int = 2 * _TPB
_PLAYED: int = 80                        # an ordinary played velocity (above the reserved arm)

# (channel, pitch, start, end) in quarters: two voices, onsets at quarters 0, 1, 2, 3; ends at 4.
_SCORE: tuple[tuple[int, int, float, float], ...] = (
    (0, 72, 0, 1), (0, 74, 1, 2), (0, 76, 2, 3), (0, 77, 3, 4),
    (1, 48, 0, 2), (1, 43, 2, 4),
)
# The same notes performed: voice 0 at 100 quarters a minute (0.6 s each), voice 1 a hair late.
_PERFORMED: tuple[tuple[int, int, float, float], ...] = (
    (0, 72, 0.00, 0.6), (0, 74, 0.6, 1.2), (0, 76, 1.2, 1.8), (0, 77, 1.8, 2.4),
    (1, 48, 0.02, 1.2), (1, 43, 1.22, 2.4),
)


def _write_midi(path: Path, notes: tuple, *, scale: int, arms: tuple = ()) -> Path:
    """A one-track MIDI of ``notes`` (channel, pitch, start, end), times scaled to ticks by ``scale``;
    ``arms`` are keyswitch arms (channel, pitch, start) at the reserved velocity."""
    events: list[tuple[int, int, mido.Message]] = []
    for channel, pitch, start, end in notes:
        events.append((round(start * scale), 1, mido.Message("note_on", channel=channel, note=pitch,
                                                             velocity=_PLAYED)))
        events.append((round(end * scale), 0, mido.Message("note_off", channel=channel, note=pitch)))
    for channel, pitch, start in arms:
        events.append((round(start * scale), 1, mido.Message(
            "note_on", channel=channel, note=pitch, velocity=KEYSWITCH_VELOCITY)))
    track = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_TEMPO_US, time=0)])
    now: int = 0
    for tick, _order, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - now))
        now = tick
    midi = mido.MidiFile(ticks_per_beat=_TPB)
    midi.tracks.append(track)
    midi.save(path)
    return path


def _score(tmp_path: Path, notes: tuple = _SCORE, name: str = "x.mid") -> Path:
    return _write_midi(tmp_path / name, notes, scale=_TPB)


def _performance(tmp_path: Path, notes: tuple = _PERFORMED, arms: tuple = ()) -> Path:
    return _write_midi(tmp_path / "x.human.mid", notes, scale=_TICKS_PER_S, arms=arms)


def _anchors(tmp_path: Path, performed: tuple = _PERFORMED, score: tuple = _SCORE, arms: tuple = ()):
    onsets, _end = video_beatmap.score_onsets(_score(tmp_path, score))
    return video_beatmap.quarter_anchors(onsets, video_beatmap.performance_onsets(
        _performance(tmp_path, performed, arms)))


# --------------------------------------------------------------------------- #
# The beatmap
# --------------------------------------------------------------------------- #
def check_anchors_take_the_median_of_each_onset_and_pin_the_origin(tmp_path: Path) -> None:
    anchors = _anchors(tmp_path)
    assert [q for q, _s in anchors] == [0, 1, 2, 3]
    assert anchors[0] == (0, 0.0), "quarter 0 is the video's and the FLAC's common origin"
    assert anchors[1][1] == pytest.approx(0.6, abs=1e-3)
    assert anchors[2][1] == pytest.approx(1.21, abs=1e-3), "median of 1.2 and 1.22"


def check_beatmap_has_one_line_a_quarter_and_the_performed_tempo(tmp_path: Path) -> None:
    out = tmp_path / "x.beatmap"
    video_beatmap.write_beatmap(mid=_score(tmp_path), human_mid=_performance(tmp_path), out=out)
    lines = [line.split() for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 5, "quarters 0..4: four beats with a tempo, then the final beat"
    assert all(len(f) == 8 for f in lines[:-1]) and len(lines[-1]) == 7
    assert [f[5:7] for f in lines[:-1]] == [["1", "1"]] * 4, "every beat is one quarter"
    assert float(lines[0][7]) == pytest.approx(100.0, abs=0.1), "0.6 s a quarter = 100 a minute"
    assert lines[0][4] == "0:00:00.000" and lines[2][4] == "0:00:01.210"


def check_beatmap_extrapolates_past_the_last_onset(tmp_path: Path) -> None:
    anchors = _anchors(tmp_path)
    pace = anchors[3][1] - anchors[2][1]
    assert video_beatmap.performance_time(Fraction(4), anchors) == pytest.approx(anchors[3][1] + pace)


def check_keyswitch_arms_are_not_notes(tmp_path: Path) -> None:
    """A sustained consort's .human.mid carries switch arms the .mid does not: they must not count."""
    anchors = _anchors(tmp_path, arms=((0, 24, 0.0), (1, 25, 1.21)))
    assert len(anchors) == 4


def check_a_rolled_chord_pairs_by_pitch_not_by_order(tmp_path: Path) -> None:
    """Voice 1 plays its first note BEFORE voice 0's, and a same-channel chord reverses its order:
    the pairing reads (channel, pitch), so neither moves an anchor off its quarter."""
    score = _SCORE + ((0, 67, 0, 1),)
    performed = _PERFORMED + ((0, 67, 0.01, 0.6),)
    assert [q for q, _s in _anchors(tmp_path, performed=performed, score=score)] == [0, 1, 2, 3]


def check_rejects_a_performance_missing_a_note(tmp_path: Path) -> None:
    """MUST-REJECT: the note counts differ -- not one compose's score and performance."""
    with pytest.raises(AssertionError, match="plays 6 notes but the .human.mid 5"):
        _anchors(tmp_path, performed=_PERFORMED[:-1])


def check_rejects_a_performance_playing_another_pitch(tmp_path: Path) -> None:
    """MUST-REJECT: as many notes, but one of another pitch."""
    performed = _PERFORMED[:3] + ((0, 79, 1.8, 2.4),) + _PERFORMED[4:]
    with pytest.raises(AssertionError, match="channel 0 pitch 77 sounds 1 times"):
        _anchors(tmp_path, performed=performed)


def check_opening_rest_keeps_zero_and_the_performed_attack(tmp_path: Path) -> None:
    score = tuple((c, p, s + 1, e + 1) for c, p, s, e in _SCORE)
    performed = tuple((c, p, s + 0.7, e + 0.7) for c, p, s, e in _PERFORMED)
    anchors = _anchors(tmp_path, score=score, performed=performed)
    assert anchors[0] == (0, 0.0)
    assert anchors[1][0] == 1
    assert anchors[1][1] == pytest.approx(0.71, abs=1e-3)


def check_fractional_opening_rest_sets_the_tempo_at_the_first_attack(tmp_path: Path) -> None:
    score = ((0, 72, 0.5, 1), (0, 74, 1, 2))
    performed = ((0, 72, 0.2, 0.6), (0, 74, 0.6, 1.4))
    src = _score(tmp_path, score)
    midi = mido.MidiFile(src)
    midi.tracks.insert(0, mido.MidiTrack([midi.tracks[0].pop(0)]))
    midi.save(src)
    beatmap = tmp_path / "x.beatmap"
    video_beatmap.write_beatmap(mid=src, human_mid=_performance(tmp_path, performed), out=beatmap)
    dst = tmp_path / "adjusted.mid"
    proc = subprocess.run([sys.executable, "-m", "vendor.ly2video.midi_rubato", str(src), str(beatmap),
                           str(dst)], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    attacks = [s for _c, _p, s in video_beatmap.performance_onsets(dst)]
    assert attacks == pytest.approx([0.2, 0.6], abs=1e-3)


def check_rejects_a_performance_that_drops_the_opening_rest(tmp_path: Path) -> None:
    """MUST-REJECT: the scored rest has no duration in the performance."""
    late = tuple((c, p, s + 1, e + 1) for c, p, s, e in _SCORE)
    with pytest.raises(AssertionError, match="already sound at the performance's zero"):
        _anchors(tmp_path, score=late)


def check_rejects_a_performance_starting_late(tmp_path: Path) -> None:
    """MUST-REJECT: a performance that first sounds 0.5 s in would leave the cursor ahead."""
    late = tuple((c, p, s + 0.5, e + 0.5) for c, p, s, e in _PERFORMED)
    with pytest.raises(AssertionError, match="first sounds 0.5"):
        _anchors(tmp_path, performed=late)


def check_same_timeline_admits_the_engraving_and_rejects_a_moved_onset(tmp_path: Path) -> None:
    """MUST-REJECT: LilyPond's MIDI with one onset moved a quarter does not keep the score's time.
    Channels and pitches may differ (LilyPond's own MIDI); only the onset quarters must agree."""
    mid = _score(tmp_path)
    renamed = tuple((c + 3, p - 12, s, e) for c, p, s, e in _SCORE)
    video_beatmap.assert_same_timeline(mid=mid, lilypond_midi=_score(tmp_path, renamed, "ly.midi"))
    moved = _SCORE[:3] + ((0, 77, 3.5, 4),) + _SCORE[4:]
    with pytest.raises(AssertionError, match="disagree on onsets"):
        video_beatmap.assert_same_timeline(mid=mid, lilypond_midi=_score(tmp_path, moved, "moved.midi"))


def check_signed_ornament_attacks_do_not_change_the_written_timeline(tmp_path: Path) -> None:
    attack = Fraction(25, 8)
    performed = _SCORE + ((0, 79, float(attack), 3.25),)
    mid = _score(tmp_path, performed)
    engraved = _score(tmp_path, _SCORE, "ly.midi")
    video_beatmap.assert_same_timeline(mid=mid, lilypond_midi=engraved, ornament_attacks={attack})
    with pytest.raises(AssertionError, match="disagree on onsets"):
        video_beatmap.assert_same_timeline(mid=mid, lilypond_midi=engraved, ornament_attacks={Fraction(13, 4)})


# --------------------------------------------------------------------------- #
# The letterbox
# --------------------------------------------------------------------------- #
_LOG: str = (
    "[Parsed_cropdetect_1 @ 0x1] x1:48 x2:1875 y1:470 y2:645 w:1828 h:176 x:48 y:470 pts:1 "
    "t:0.03 limit:0.0039 crop=1828:176:48:470\n"
    "[Parsed_cropdetect_1 @ 0x1] x1:48 x2:1875 y1:464 y2:651 w:1828 h:188 x:48 y:464 pts:2 "
    "t:0.07 limit:0.0039 crop=1828:188:48:464\n"
)


def check_parse_crop_reads_the_last_report() -> None:
    assert video_letterbox.parse_crop(_LOG) == (1828, 188, 48, 464)


def check_parse_crop_rejects_a_log_with_no_report() -> None:
    """MUST-REJECT: no crop line -- the video showed no score."""
    with pytest.raises(AssertionError, match="no crop"):
        video_letterbox.parse_crop("Stream #0:0: Video: mpeg4\n")


def check_parse_crop_rejects_a_band_off_the_frame() -> None:
    """MUST-REJECT: a band reaching below the frame's bottom."""
    with pytest.raises(AssertionError, match="does not fit"):
        video_letterbox.parse_crop(f"crop=1828:200:48:{VIDEO_HEIGHT_PX - 100}\n")


def check_score_band_adds_margin_and_stays_even() -> None:
    top, height = video_letterbox.score_band((1828, 187, 48, 465))
    assert top % 2 == 0 and height % 2 == 0, "yuv420p needs an even top and height"
    assert top <= 465 - 40 and top + height >= 465 + 187 + 40, "a bare stem tip's room on both sides"


def check_score_band_is_clipped_to_the_frame() -> None:
    top, height = video_letterbox.score_band((1828, VIDEO_HEIGHT_PX - 4, 48, 2))
    assert top == 0 and height == VIDEO_HEIGHT_PX


# --------------------------------------------------------------------------- #
# The CLI
# --------------------------------------------------------------------------- #
def check_video_without_publish_is_refused() -> None:
    """MUST-REJECT: the video is a member of the published bundle, synced to its FLAC."""
    with pytest.raises(AssertionError, match="--video without --publish"):
        assert_video_request(video=True, publish=False)


def check_video_with_publish_and_no_video_are_admitted() -> None:
    assert_video_request(video=True, publish=True)
    assert_video_request(video=False, publish=False)


def check_video_parser_leaves_the_default_to_publish_workflow() -> None:
    genre = a_composable_genre()
    assert _build_parser().parse_args(["--genre", genre]).video is None
    assert _build_parser().parse_args(["--genre", genre, "--publish", "--video"]).video is True


# --------------------------------------------------------------------------- #
# The vendored midi-rubato port (a separate process, as the publisher runs ly2video)
# --------------------------------------------------------------------------- #
def check_midi_rubato_splices_one_tempo_a_beat_and_drops_the_old(tmp_path: Path) -> None:
    """The Python 3 port runs: three beats at 60, 120 and 30 a minute replace the file's 120, and
    the notes keep their ticks."""
    src = _score(tmp_path)
    beatmap = tmp_path / "x.beatmap"
    beatmap.write_text("Q1 1 1 1 0:00:00.000 1 1 60\nQ2 1 2 1 0:00:01.000 1 1 120\n"
                       "Q3 1 3 1 0:00:01.500 1 1 30\nQ4 1 4 1 0:00:03.500 1 1\n", encoding="utf-8")
    dst = tmp_path / "adjusted.mid"
    proc = subprocess.run([sys.executable, "-m", "vendor.ly2video.midi_rubato", str(src), str(beatmap),
                           str(dst)], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    tick, tempos, notes = 0, [], []
    for msg in mido.MidiFile(dst).tracks[0]:
        tick += msg.time
        if msg.type == "set_tempo":
            tempos.append((tick, msg.tempo))
        if msg.type == "note_on":
            notes.append((tick, msg.note))
    assert tempos == [(0, 1_000_000), (_TPB, 500_000), (2 * _TPB, 2_000_000)]
    assert notes == [(round(s * _TPB), p) for _c, p, s, _e in sorted(_SCORE, key=lambda n: (n[2], n[0]))]
