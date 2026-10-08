"""Expert annotations as given facts and as Tier 2 (dcml_programme.md S2): parse, then transcribe.

Falsifiers first (E007): a DCML source with no annotations, a chord type the corpus cannot hold and a
cadence it cannot name must be REFUSED, never dropped; the transcriptions are checked against the
cases the inference gets wrong (a modulation mid-bar, a same-root inversion change, an evaded cadence).
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "corpus"))
from corpus.tools.canonical.interpret_score_labels import (Label, _label, cadence_rows,  # noqa: E402
                                                           harmony_rows, key_areas)
from corpus.tools.canonical.midi_load.source_reader import read_source  # noqa: E402
from corpus.tools.canonical.quantise_rebar import build_metre_map  # noqa: E402
from corpus.tools.canonical.score_annotation_load import score_facts  # noqa: E402
from dcml_midi_write import midi_file  # noqa: E402
from dcml_movement_read import DcmlEvent, DcmlLabel, DcmlMeasure, DcmlMovement  # noqa: E402
from dcml_place import lay_out  # noqa: E402

_BAR = Fraction(1)
_A_MAJOR, _E_MAJOR = (9, False), (4, False)


def _row(offset: str, bar: int, key: tuple[int, bool], root: int | None = None,
         bass: int | None = None, quality: str | None = None, cadence: str | None = None) -> Label:
    return Label(offset=Fraction(offset), bar=bar, key=key, root_pc=root, bass_pc=bass,
                 quality=quality, cadence=cadence)


class CheckGivenFacts:
    def check_annotations_round_trip_through_a_converted_file(self, tmp_path: Path) -> None:
        label = DcmlLabel(at=DcmlEvent(mc=1, onset=Fraction(1, 2), midi=-1), key=(1, True),
                          root_pc=8, bass_pc=8, chord_type="Mm7", cadence="HC", phrase="}",
                          label="V7|HC}")
        movement = DcmlMovement(
            name="m", measures={1: DcmlMeasure(mc=1, act_dur=_BAR, bar_len=_BAR, next=(1, -1),
                                               metre=(4, 4))},
            notes=(DcmlEvent(mc=1, onset=Fraction(0), midi=61, staff=1, duration=_BAR),),
            labels=(label,), global_key="c#")
        path = tmp_path / "dcml_bwv0999_01.mid"
        midi_file([movement], lay_out([movement]), program=6, title="t").save(path)
        measures, labels = score_facts(read_source(path=str(path)))
        assert [(m.mc, m.next) for m in measures] == [(1, "1,-1")]
        (got,) = labels
        assert (got.key_pc, got.key_minor, got.root_pc, got.chord_type, got.cadence, got.phrase,
                got.label) == (1, 1, 8, "Mm7", "HC", "}", "V7|HC}")
        assert got.at_tick == 2 * 1440

    def check_source_without_annotations_is_refused(self, tmp_path: Path) -> None:
        movement = DcmlMovement(
            name="m", measures={1: DcmlMeasure(mc=1, act_dur=_BAR, bar_len=_BAR, next=(-1,),
                                               metre=(4, 4))},
            notes=(DcmlEvent(mc=1, onset=Fraction(0), midi=61, staff=1, duration=_BAR),),
            labels=(), global_key="C")
        path = tmp_path / "dcml_bwv0999_01.mid"
        midi_file([movement], lay_out([movement]), program=6, title="t").save(path)
        with pytest.raises(AssertionError):
            score_facts(read_source(path=str(path)))


class CheckTranscription:
    def check_key_areas_follow_label_runs(self) -> None:
        rows = [_row("0", 1, _A_MAJOR), _row("1/2", 1, _A_MAJOR), _row("5/2", 3, _E_MAJOR),
                _row("4", 5, _A_MAJOR)]
        areas = key_areas(rows, last_bar=8)
        assert [(a.bar_lo, a.bar_hi, a.key, a.method) for a in areas] == [
            (1, 2, "A major", "dcml"), (3, 4, "E major", "dcml"), (5, 8, "A major", "dcml")]

    def check_two_keys_in_one_bar_the_later_wins_it(self) -> None:
        rows = [_row("0", 1, _A_MAJOR), _row("1", 2, _E_MAJOR), _row("3/2", 2, _A_MAJOR)]
        assert [(a.bar_lo, a.key) for a in key_areas(rows, last_bar=3)] == [(1, "A major")]

    def check_harmony_merges_identical_chords_and_keeps_an_inversion_change(self) -> None:
        rows = [_row("0", 1, _A_MAJOR, 9, 9, "major"), _row("1/4", 1, _A_MAJOR, 9, 9, "major"),
                _row("1/2", 1, _A_MAJOR, 9, 1, "major"), _row("3/4", 1, _A_MAJOR, 4, 4, "dom7"),
                _row("7/8", 1, _A_MAJOR)]                       # a bare phrase mark ends nothing
        spans = harmony_rows(rows, end=Fraction(1))
        assert [(s[0], s[1], s[3], s[4], s[5]) for s in spans] == [
            (0.0, 0.5, 9, "major", 0), (0.5, 0.25, 9, "major", 1), (0.75, 0.25, 4, "dom7", 0)]
        assert spans[2][7] == "dominant"

    def check_cadences_map_and_the_last_is_final(self) -> None:
        rows = [_row("1", 2, _A_MAJOR, cadence="EC"), _row("2", 3, _A_MAJOR, cadence="DC"),
                _row("3", 4, _A_MAJOR, cadence="PAC")]
        assert [(c[2], c[4]) for c in cadence_rows(rows)] == [("evaded", 0), ("deceptive", 0),
                                                              ("PAC", 1)]

    @pytest.mark.parametrize("chord_type, cadence", [("Ger", None), ("M", "XC")])
    def check_unknown_type_or_cadence_is_refused(self, chord_type: str, cadence: str | None) -> None:
        metre = build_metre_map(changes=((Fraction(0), 4, 4),))
        with pytest.raises(AssertionError):
            _label((0, 0, 0, 0, 0, 0, chord_type, cadence, 0, 1440), metre)
