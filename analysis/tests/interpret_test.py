"""Falsifiable tests for the Tier-2 key-area spine (spec S3 faithfulness, E007)."""
from __future__ import annotations

from analysis.decoration.rows import NoteRow
from analysis.interpret.keyarea import KeyArea, anchor_home, key_areas
from analysis.interpret.keyprofiles import best_key


def _n(nid: int, midi: int, bar: int, off: float) -> NoteRow:
    return NoteRow(nid, "S", midi, off, 1.0, bar, 1.0)


def check_best_key_finds_c_major() -> None:
    # a C-major diatonic weight vector correlates best with C major.
    w = [0.0] * 12
    for pc, wt in ((0, 5), (4, 4), (7, 4), (2, 2), (5, 2), (9, 2), (11, 1)):
        w[pc] = wt
    tonic, mode, conf = best_key(w)
    assert (tonic, mode) == (0, "major"), (tonic, mode)
    # falsifier: an atonal flat profile has no confident key (tiny margin).
    assert best_key([1.0] * 12)[2] < 1e-6


def check_anchor_forces_catalogue_home() -> None:
    detected = [KeyArea(1, 8, "A major", "major", 0.3, "detected")]
    out = anchor_home(detected, cat_tonic=0, cat_mode="major", cat_label="C major")
    # faithfulness gate: the bar-1 area now equals the catalogue key.
    assert out[0].bar_lo == 1 and out[0].key == "C major" and out[0].mode == "major"
    assert out[0].method == "anchored"
    # falsifier: when the detector agreed (by pitch-class), it keeps its confidence and
    # takes the catalogue's spelling (A# -> Bb) without being marked anchored.
    agree = anchor_home([KeyArea(1, 8, "A# major", "major", 0.4, "detected")],
                        cat_tonic=10, cat_mode="major", cat_label="Bb major")
    assert agree[0].method == "detected" and agree[0].confidence == 0.4
    assert agree[0].key == "Bb major"


def check_chromatic_passing_tone_opens_no_modulation() -> None:
    # six bars of C-major triad content with ONE chromatic passing F# in bar 3.
    notes: list[NoteRow] = []
    nid = 1
    for bar in range(1, 7):
        for pc in (60, 64, 67, 72):
            notes.append(_n(nid, pc, bar, (bar - 1) + nid * 0.001)); nid += 1
    notes.append(_n(nid, 66, 3, 2.5))          # a lone F# passing tone in bar 3
    areas = key_areas(notes)
    # reject fixture: the passing tone must not spawn a modulation -- one C-major area.
    assert all(a.key == "C major" for a in areas), [(a.bar_lo, a.key) for a in areas]
