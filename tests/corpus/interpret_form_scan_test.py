"""Falsifiable tests for the T6 structural scans -- bass ostinato + medial bipartition (E007).

Finding 0191 ships these scans mainly FOR their rejects: the corpus holds no true ground
movement, so `bass_ostinato` firing on anything is more likely a false positive than a
discovery. The pedal and vamp rejects below are the ones that matter -- both are lines that
repeat perfectly and are still not grounds.
"""
from __future__ import annotations

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_form_scan import bass_ostinato, bipartite

_BASS = 1


def _note(*, offset: float, midi: int, bar: int | None = 1, duration: float = 0.25,
          doubt: int = 0, actuator: int = _BASS) -> DecoNote:
    return DecoNote(note_id=int(offset * 100) + midi, actuator=actuator, midi=midi,
                    offset=offset, duration=duration, duration_doubt=doubt, bar=bar,
                    beat=1.0, mel_interval=None, leap_or_step=None, contour=None, mel_doubt=0,
                    beat_strength=1.0, on_beat=1, degree=1, inflection=0, pitch_class=midi % 12)


def _line(pitches: list[int]) -> list[DecoNote]:
    """One note per bar, bars numbered from 1, offsets at unit spacing."""
    return [_note(offset=float(i), midi=p, bar=i + 1) for i, p in enumerate(pitches)]


def check_a_four_bar_ground_is_found() -> None:
    assert bass_ostinato(_line([48, 50, 52, 53] * 3), _BASS)


def check_a_pedal_is_not_a_ground() -> None:
    """REJECT: a held/repeated single pitch agrees at EVERY period, so a scan that only tested
    the 3..8 window would report it as a three-bar ground. Its true period is 1."""
    assert not bass_ostinato(_line([48] * 12), _BASS)


def check_a_two_bar_vamp_is_not_a_ground() -> None:
    """REJECT: a period-2 pattern also agrees at 4, 6 and 8. The declared window is a claim
    about the TRUE period, so the minimal period is what must be measured against it."""
    assert not bass_ostinato(_line([48, 55] * 6), _BASS)


def check_a_through_composed_bass_is_not_a_ground() -> None:
    """REJECT: a line that never restates itself."""
    assert not bass_ostinato(_line(list(range(48, 60))), _BASS)


def check_two_laps_are_a_repeat_not_a_ground() -> None:
    """REJECT: a five-bar pattern stated twice. Three statements are what make it a ground."""
    assert not bass_ostinato(_line([48, 50, 52, 53, 55] * 2), _BASS)


def check_a_ground_survives_one_varied_note_per_lap() -> None:
    """A ground is varied at its cadence and is still the same ground (MAX_DRIFT = 1)."""
    varied = _line([48, 50, 52, 53] + [48, 50, 52, 55] + [48, 50, 52, 53])
    assert bass_ostinato(varied, _BASS)


def check_two_varied_notes_per_lap_is_not_the_same_ground() -> None:
    """REJECT: the drift budget is one note, so a lap differing in two is a different bass."""
    varied = _line([48, 50, 52, 53] + [48, 50, 57, 55] + [48, 50, 52, 53])
    assert not bass_ostinato(varied, _BASS)


def check_a_metreless_movement_yields_no_ground() -> None:
    """REJECT: no bars, so no period can be stated. Withheld, never guessed from offsets."""
    barless = [_note(offset=float(i), midi=p, bar=None)
               for i, p in enumerate([48, 50, 52, 53] * 3)]
    assert not bass_ostinato(barless, _BASS)


def _halves(*, arrest: float = 1.0, doubt: int = 0) -> list[DecoNote]:
    """21 unit-spaced bass notes over offsets 0..20, the one at the midpoint held."""
    return [_note(offset=float(i), midi=48, bar=i + 1,
                  duration=arrest if i == 10 else 0.25, doubt=doubt if i == 10 else 0)
            for i in range(21)]


def check_a_medial_arrest_under_an_entry_is_bipartite() -> None:
    assert bipartite(_halves(), _BASS, [10.0])


def check_an_arrest_with_no_entry_across_it_is_not_bipartite() -> None:
    """REJECT: a long note alone is any long note. The binary seam is the arrest AND the
    subject restated over it -- without the entry this is just an interior repose."""
    assert not bipartite(_halves(), _BASS, [1.0])


def check_an_entry_with_no_arrest_is_not_bipartite() -> None:
    """REJECT: a restatement halfway through is any sequence. T4's gate is deaf to the elided
    medial cadence, which is why this scan reads it -- but it still requires the repose."""
    assert not bipartite(_halves(arrest=0.25), _BASS, [10.0])


def check_a_doubted_length_cannot_be_an_arrest() -> None:
    """REJECT: an inter-onset truncation is not an agogic repose. `durationDoubt = 1` names
    exactly the lengths that must not be read as evidence of one."""
    assert not bipartite(_halves(doubt=1), _BASS, [10.0])


def check_no_bass_is_not_bipartite() -> None:
    """REJECT: with no lowest stream there is nothing to arrest, so the scan withholds."""
    assert not bipartite(_halves(), None, [10.0])
