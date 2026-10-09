"""The section join (docs/Tier3_Design/toccata.md S6o.1): the capriccio, then its fugue, one piece. Each rule ships the
input it must refuse."""
from __future__ import annotations

from fractions import Fraction

import mido
import pytest

from assembly.section_join import NOTE_HEADER, join_midi, join_notes

_BAR = Fraction(1)
_TPB = 480


def _note(*rows: str) -> str:
    return "\n".join((NOTE_HEADER,) + rows)


def check_the_second_section_follows_the_first_bars_renumbered() -> None:
    first = _note("0,62,1,0,1,1.00,D4", "1,62,1,0,2,1.00,D4")
    second = _note("0,74,0.0625,0,1,1.00,D5", "1.5,69,0.5,3,2,3.00,A4")
    joined = join_notes(first, second, bars=2, bar_length=_BAR).splitlines()
    assert joined[0] == NOTE_HEADER and joined[1:3] == first.splitlines()[1:]
    assert joined[3] == "2,74,0.0625,0,3,1.00,D5" and joined[4] == "3.5,69,0.5,3,4,3.00,A4"


def check_a_wrong_bar_count_or_header_is_refused() -> None:
    first = _note("0,62,1,0,1,1.00,D4", "2,62,1,0,3,1.00,D4")
    with pytest.raises(AssertionError, match="past its 2 bars"):
        join_notes(first, _note("0,74,1,0,1,1.00,D5"), bars=2, bar_length=_BAR)
    with pytest.raises(AssertionError, match="header"):
        join_notes("offset,midi\n0,62", _note("0,74,1,0,1,1.00,D5"), bars=2, bar_length=_BAR)


def _midi(*, tempo: int, notes: tuple[tuple[int, int, int], ...], tpb: int = _TPB) -> mido.MidiFile:
    """A two-track file: track 0 the tempo, track 1 the *notes* (start tick, pitch, length)."""
    mid = mido.MidiFile(type=1, ticks_per_beat=tpb)
    meta = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=tempo, time=0)])
    events = sorted([(s, mido.Message("note_on", note=p, velocity=64)) for s, p, _l in notes]
                    + [(s + n, mido.Message("note_off", note=p, velocity=0)) for s, p, n in notes], key=lambda e: e[0])
    part, now = mido.MidiTrack(), 0
    for t, msg in events:
        part.append(msg.copy(time=t - now))
        now = t
    mid.tracks.extend([meta, part])
    return mid


def _absolute(track: mido.MidiTrack) -> list[tuple[int, str, int]]:
    now, out = 0, []
    for msg in track:
        now += msg.time
        out.append((now, msg.type, getattr(msg, "note", getattr(msg, "tempo", 0))))
    return out


def check_the_second_section_enters_at_the_seam_with_its_tempo() -> None:
    adagio = _midi(tempo=967741, notes=((0, 62, 1920),))
    fugue = _midi(tempo=645161, notes=((0, 74, 120), (120, 76, 120)))
    joined = join_midi(adagio, fugue, ticks=1920, one_tempo=False)
    assert (1920, "set_tempo", 645161) in _absolute(joined.tracks[0]), "the fugue's tempo enters at the seam"
    notes = [(t, n) for t, kind, n in _absolute(joined.tracks[1]) if kind == "note_on"]
    assert notes == [(0, 62), (1920, 74), (2040, 76)]


def check_a_mismatched_formation_or_a_note_past_the_seam_is_refused() -> None:
    fugue = _midi(tempo=645161, notes=((0, 74, 120),))
    with pytest.raises(AssertionError, match="ticks per beat"):
        join_midi(_midi(tempo=967741, notes=((0, 62, 1920),), tpb=960), fugue, ticks=1920, one_tempo=False)
    with pytest.raises(AssertionError, match="past the seam"):
        join_midi(_midi(tempo=967741, notes=((1920, 62, 480),)), fugue, ticks=1920, one_tempo=False)
    three = _midi(tempo=645161, notes=((0, 74, 120),))
    three.tracks.append(mido.MidiTrack())
    with pytest.raises(AssertionError, match="tracks"):
        join_midi(_midi(tempo=967741, notes=((0, 62, 1920),)), three, ticks=1920, one_tempo=False)


def check_the_rendered_join_carries_one_tempo_the_fugue_rescaled() -> None:
    """S6o.1's critique F1: REAPER reads one tempo, so the rendered join keeps the first's and rescales the second's
    ticks to sound at its own speed; it enters after the first's last (humanised) release, here past the bar line."""
    adagio = _midi(tempo=967741, notes=((0, 62, 2010),))
    fugue = _midi(tempo=645161, notes=((0, 74, 120), (120, 76, 120)))
    joined = join_midi(adagio, fugue, ticks=1920, one_tempo=True)
    assert [k for _t, k, _n in _absolute(joined.tracks[0])].count("set_tempo") == 1, "one tempo only"
    notes = [(t, n) for t, kind, n in _absolute(joined.tracks[1]) if kind == "note_on"]
    assert notes == [(0, 62), (2010, 74), (2090, 76)], f"the fugue's 120 ticks at 93 bpm are 80 at 62: {notes}"


def check_a_humanised_onset_past_the_bar_line_enters_before_the_fugue() -> None:
    """Humanisation may strike the toccata's last note a little past its bar line (C/1000: tick 51916 against 51840);
    the rendered join takes it and starts the fugue after it."""
    adagio = _midi(tempo=967741, notes=((1990, 62, 100),))
    fugue = _midi(tempo=967741, notes=((0, 74, 120),))
    joined = join_midi(adagio, fugue, ticks=1920, one_tempo=True)
    assert [(t, n) for t, kind, n in _absolute(joined.tracks[1]) if kind == "note_on"] == [(1990, 62), (2090, 74)]


def check_a_second_section_not_starting_at_zero_is_refused() -> None:
    with pytest.raises(AssertionError, match="offset 0"):
        join_notes(_note("0,62,1,0,1,1.00,D4"), _note("0.5,74,1,0,1,3.00,D5"), bars=1, bar_length=_BAR)
