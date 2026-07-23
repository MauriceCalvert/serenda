"""Falsifiable tests for the arrival scan + section map (spec T4, E007)."""
from __future__ import annotations

from analysis.interpret.cadence_scan import (Note, bass_voice, final_arrival,
                                             interior_arrivals)
from analysis.interpret.section import sections


def _n(voice: str, midi: int, offset: float, dur: float, bar: int, home: int,
       local: int, bs: float) -> Note:
    return Note(voice, midi, offset, dur, bar, home, local, bs)


def check_bass_voice_is_lowest() -> None:
    assert bass_voice([_n("S", 72, 0.0, 1.0, 1, 1, 1, 1.0),
                       _n("B", 48, 0.0, 1.0, 1, 1, 1, 1.0)]) == "B"


def check_final_arrival_anchors_closing_tonic() -> None:
    # bass G(deg5) -> C(deg1) at the close, soprano on the tonic: the PAC inputs. Anchored
    # on offset order (the closing tonic among the last bass notes), never on tNote.bar.
    notes = [_n("B", 67, 0.0, 0.5, 2, 5, 5, 1.0), _n("B", 60, 0.5, 0.5, 2, 1, 1, 1.0),
             _n("S", 72, 0.5, 0.5, 2, 1, 1, 1.0)]
    a = final_arrival(notes, "B")
    assert (a.approach_deg, a.arrival_deg, a.soprano_deg) == (5, 1, 1)


def check_interior_needs_strong_beat_and_arrest() -> None:
    med = 0.25
    notes = [_n("B", 55, 0.0, 1.5, 1, 5, 5, 1.0), _n("B", 60, 1.0, 0.25, 1, 1, 1, 1.0),
             _n("B", 48, 4.0, 1.0, 4, 1, 1, 1.0)]              # final at offset 4.0
    ia = interior_arrivals(notes, "B", med, 4.0)              # 1.5 >= 5x med (0.25): arrest
    assert len(ia) == 1 and ia[0].arrival_deg == 5           # the long strong-beat note
    # reject: a short off-beat note is not an arrest, so nothing is emitted.
    weak = [_n("B", 55, 0.0, 0.1, 1, 5, 5, 0.25), _n("B", 48, 4.0, 1.0, 4, 1, 1, 1.0)]
    assert interior_arrivals(weak, "B", med, 4.0) == []


def check_sections_by_areas_and_thirds() -> None:
    two = sections([(1, 4, "C major"), (5, 8, "G major")], 8)
    assert two[0].phase == "exordium" and two[-1].phase == "conclusion"
    one = sections([(1, 9, "C major")], 9)
    assert [s.phase for s in one] == ["exordium", "body", "conclusion"]


def check_sections_coalesce_same_key_runs() -> None:
    # granular flicker G,G at the start coalesces so the exordium is not a 1-bar sliver.
    secs = sections([(1, 1, "G major"), (2, 2, "G major"), (3, 6, "D major"),
                     (7, 9, "G major")], 9)
    assert secs[0].phase == "exordium" and secs[0].bar_hi == 2
    assert secs[-1].phase == "conclusion" and secs[-1].bar_lo == 7
