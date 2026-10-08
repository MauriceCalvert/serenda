"""DCML scores as a canonical build source (dcml_programme.md S1): layout, transcription, identity, selection.

Falsifiers first (E007): a position that is not a whole tick, a DCML-root file outside the family, a
basename two roots share and a DCML name whose identity cannot be read must all be REFUSED; the layout
fixtures are the measured shapes that end-to-end concatenation gets wrong (a pickup, the five suite
movements whose section-closing part-bar is followed by a FULL bar, a movement written as two files).

Every fixture is synthetic: the DCML corpora are external data and never in the repository.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "corpus"))
from corpus.tools.canonical.midi_load.source_reader import read_source  # noqa: E402
from corpus.tools.canonical.selection_engine import _score_source  # noqa: E402
from corpus.tools.canonical.source_names import MovementRules, parse_source_name  # noqa: E402
from corpus.tools.canonical.source_roots import SourceRoots, offered_sources  # noqa: E402
from dcml_midi_write import PPQ, midi_file  # noqa: E402
from dcml_movement_read import (DcmlEvent, DcmlLabel, DcmlMeasure, DcmlMovement,  # noqa: E402
                                )
from dcml_note_read import onset_notes as _onset_notes  # noqa: E402
from dcml_place import lay_out  # noqa: E402

_68 = Fraction(6, 8)
_RULES = MovementRules(letter_series=frozenset(), word_ordinals=(), multi_movement_titles=(),
                       marker_junk=(), marker_terminator=(), confidence={"letter_series": 1.0,
                       "filename_suffix": 1.0}, label_kinds=(), max_label_windows=96)


def _measure(mc: int, act: Fraction, offset: Fraction = Fraction(0), bar: Fraction = _68,
             metre: tuple[int, int] = (6, 8)) -> DcmlMeasure:
    return DcmlMeasure(mc=mc, act_dur=act, bar_len=bar, next=(mc + 1,), offset=offset, metre=metre)


def _movement(measures: list[DcmlMeasure], notes: tuple[DcmlEvent, ...] = (),
              labels: tuple[DcmlLabel, ...] = ()) -> DcmlMovement:
    return DcmlMovement(name="synthetic", measures={m.mc: m for m in measures}, notes=notes,
                        labels=labels, global_key="c#")


class CheckLayout:
    def check_pickup_lands_at_its_offset_in_bar_one(self) -> None:
        layout = lay_out([_movement([_measure(1, Fraction(1, 8), Fraction(5, 8)), _measure(2, _68)])])
        assert layout.starts[(0, 1)] == Fraction(5, 8)
        assert layout.starts[(0, 2)] == _68                   # bar 2 starts on its bar line

    def check_part_bar_completing_its_neighbour_is_contiguous(self) -> None:
        layout = lay_out([_movement([_measure(1, Fraction(1, 2)),
                                     _measure(2, Fraction(1, 4), Fraction(1, 2)),
                                     _measure(3, _68)])])
        assert [layout.starts[(0, mc)] for mc in (1, 2, 3)] == [0, Fraction(1, 2), _68]

    def check_unpaired_part_bar_then_full_bar_pads_to_the_bar_line(self) -> None:
        layout = lay_out([_movement([_measure(1, Fraction(1, 2)), _measure(2, _68)])])
        assert layout.starts[(0, 2)] == _68                   # end-to-end would put it at 1/2

    def check_metre_change_starts_a_new_grid(self) -> None:
        layout = lay_out([_movement([_measure(1, _68),
                                     _measure(2, Fraction(1), bar=Fraction(1), metre=(4, 4))])])
        assert layout.metres == ((Fraction(0), 6, 8), (_68, 4, 4))

    def check_second_part_starts_on_a_bar_line(self) -> None:
        first = _movement([_measure(1, Fraction(1, 8), Fraction(5, 8)), _measure(2, Fraction(5, 8))])
        second = _movement([_measure(1, _68)])
        layout = lay_out([first, second])
        assert layout.starts[(1, 1)] == Fraction(3, 2) and layout.metres == ((Fraction(0), 6, 8),)


class CheckTranscription:
    def check_round_trip_through_the_build_reader(self, tmp_path: Path) -> None:
        notes = (DcmlEvent(mc=1, onset=Fraction(0), midi=61, staff=1, duration=Fraction(3, 8)),
                 DcmlEvent(mc=1, onset=Fraction(0), midi=37, staff=2, duration=_68))
        label = DcmlLabel(at=DcmlEvent(mc=1, onset=Fraction(0), midi=-1), key=(1, True), root_pc=1,
                          bass_pc=1, chord_type="m", cadence="", phrase="{", label="c#.i{")
        movement = _movement([_measure(1, _68)], notes=notes, labels=(label,))
        path = tmp_path / "dcml_bwv0999_01.mid"
        midi_file([movement], lay_out([movement]), program=6, title="t").save(path)
        parse = read_source(path=str(path))
        assert parse.ppq == PPQ
        got = sorted((n.midi_note, n.onset_tick, n.release_tick) for c in parse.chunks for n in c.notes)
        assert got == [(37, 0, 4 * PPQ * 3 // 4), (61, 0, 4 * PPQ * 3 // 8)]
        texts = [e.text for c in parse.chunks for e in c.events if e.kind == "text"]
        assert any(t.startswith("dcml:label key=1m root=1") for t in texts)

    def check_position_off_the_tick_grid_is_refused(self, tmp_path: Path) -> None:
        odd = (DcmlEvent(mc=1, onset=Fraction(1, 7 * 5760), midi=60, staff=1, duration=Fraction(1, 8)),)
        movement = _movement([_measure(1, _68)], notes=odd)
        with pytest.raises(AssertionError):
            midi_file([movement], lay_out([movement]), program=6, title="t")

    def check_tie_chain_is_one_note(self) -> None:
        rows = [{"staff": "1", "voice": "1", "midi": "60", "tied": "1", "mc": "1", "mc_onset": "0",
                 "duration": "1/2"},
                {"staff": "1", "voice": "1", "midi": "60", "tied": "0", "mc": "2", "mc_onset": "0",
                 "duration": "1"},
                {"staff": "1", "voice": "1", "midi": "60", "tied": "-1", "mc": "3", "mc_onset": "0",
                 "duration": "1/4"}]
        notes = _onset_notes(rows)
        assert len(notes) == 1 and notes[0].duration == Fraction(7, 4)


class CheckIdentityAndSelection:
    def check_dcml_name_parses_as_its_bwv_identity(self) -> None:
        name = parse_source_name("x/dcml_bwv0812_04.mid", rules=_RULES)
        assert (name.catalog, name.number, name.ordinal) == ("BWV", "812", 4)

    def check_dcml_name_without_identity_is_refused(self) -> None:
        with pytest.raises(AssertionError):
            parse_source_name("x/dcml_suite.mid", rules=_RULES)

    def check_score_source_wins_and_otherwise_leaves_the_pool(self) -> None:
        played = {"path": "E:/Bach/bwv0812_04.mid", "file": 1}
        score = {"path": "D:/dcml/dcml_bwv0812_04.mid", "file": 2}
        assert _score_source([played, score]) == [score]
        assert _score_source([played]) == []

    def check_dcml_root_refuses_a_foreign_file_and_a_shared_name(self, tmp_path: Path) -> None:
        played, committed, dcml = (tmp_path / d for d in ("played", "committed", "dcml"))
        for d in (played, committed, dcml):
            d.mkdir()
        (dcml / "dcml_bwv0812_04.mid").write_bytes(b"")
        roots = SourceRoots(sources_dir=str(played), committed_dir=str(committed), dcml_dir=str(dcml))
        assert len(offered_sources(roots, excluded=frozenset())) == 1
        (dcml / "bwv0812_04.mid").write_bytes(b"")
        with pytest.raises(AssertionError):
            offered_sources(roots, excluded=frozenset())
        (dcml / "bwv0812_04.mid").unlink()
        (played / "dcml_bwv0812_04.mid").write_bytes(b"")
        with pytest.raises(AssertionError):
            offered_sources(roots, excluded=frozenset())
